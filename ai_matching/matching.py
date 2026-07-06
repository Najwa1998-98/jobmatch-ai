from sentence_transformers import SentenceTransformer, util
import PyPDF2

# Modèle multilingue léger, chargé une seule fois au démarrage
modele = SentenceTransformer('paraphrase-multilingual-MiniLM-L12-v2')


def extraire_texte_pdf(fichier_pdf):
    lecteur = PyPDF2.PdfReader(fichier_pdf)
    texte = ""
    for page in lecteur.pages:
        texte += page.extract_text() or ""
    return texte


def calculer_score(cv_texte, offre_description):
    """
    Calcule le score de compatibilité entre un CV et UNE offre.
    Reste utile pour un calcul ponctuel (ex: bouton "Postuler"),
    mais évitez de l'appeler en boucle sur plusieurs offres :
    utilisez recommander_offres() dans ce cas, qui batch les calculs.
    """
    if not cv_texte.strip() or not offre_description.strip():
        return 0
    embeddings = modele.encode([cv_texte, offre_description], convert_to_tensor=True)
    score = util.cos_sim(embeddings[0], embeddings[1]).item()
    return round(score * 100, 2)


def recommander_offres(candidat, offres):
    """
    Calcule le score de compatibilité entre le CV du candidat et chaque offre,
    puis retourne les 5 meilleures correspondances.

    Version optimisée : le CV est encodé une seule fois (au lieu d'une fois
    par offre), et toutes les descriptions d'offres sont encodées en un seul
    batch plutôt qu'une par une. Sur un modèle sentence-transformers, encoder
    en batch est nettement plus rapide qu'encoder en boucle, car le modèle
    traite plusieurs textes en parallèle au lieu de faire un aller-retour
    CPU/GPU par texte.
    """
    offres = list(offres)

    cv_texte = (candidat.cv_texte or "").strip()
    if not cv_texte or not offres:
        return []

    # Sépare les offres qui ont une description exploitable de celles qui n'en ont pas,
    # pour ne pas fausser le batch d'encodage avec des chaînes vides.
    offres_valides = []
    descriptions = []
    for offre in offres:
        description = (offre.description or "").strip()
        if description:
            offres_valides.append(offre)
            descriptions.append(description)

    if not descriptions:
        return [(offre, 0) for offre in offres[:5]]

    # Un seul encodage pour le CV, un seul encodage batché pour toutes les offres
    cv_embedding = modele.encode(cv_texte, convert_to_tensor=True)
    offres_embeddings = modele.encode(descriptions, convert_to_tensor=True)

    # cos_sim(cv, toutes_les_offres) renvoie directement un vecteur de similarités,
    # évitant une boucle Python de calcul cosinus offre par offre.
    scores = util.cos_sim(cv_embedding, offres_embeddings)[0]

    resultats = [
        (offre, round(score.item() * 100, 2))
        for offre, score in zip(offres_valides, scores)
    ]

    # Les offres sans description exploitable sont ajoutées en fin de liste avec un score de 0
    offres_sans_description = [o for o in offres if o not in offres_valides]
    resultats.extend((offre, 0) for offre in offres_sans_description)

    resultats.sort(key=lambda x: x[1], reverse=True)
    return resultats[:5]