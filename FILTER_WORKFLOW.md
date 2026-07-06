# 🔄 Flux complet: Création → Filtrage → Affichage des offres

## 📊 Diagramme du flux

```
┌─────────────────────────────────────────────────────────────┐
│  1️⃣  RECRUTEUR CRÉE UNE OFFRE                              │
├─────────────────────────────────────────────────────────────┤
│  URL: /jobs/creer_offre/                                    │
│  POST avec:                                                 │
│  ├─ titre: "Développeur Python"                            │
│  ├─ description: "Nous cherchons..."                        │
│  ├─ category: 1 (Informatique)                             │
│  ├─ location: "Paris"                                       │
│  ├─ date_limite: "2024-12-31" (optionnel)                  │
│  └─ Système: date_publication = MAINTENANT (auto)          │
└────────────────────┬────────────────────────────────────────┘
                     │
                     ▼
┌─────────────────────────────────────────────────────────────┐
│  2️⃣  OFFRE SAUVEGARDÉE EN BASE DE DONNÉES                   │
├─────────────────────────────────────────────────────────────┤
│  Table: jobs_offre                                          │
│  ├─ id: 42                                                  │
│  ├─ titre: "Développeur Python"                            │
│  ├─ description: "Nous cherchons..."                        │
│  ├─ category_id: 1                                          │
│  ├─ location: "Paris"                                       │
│  ├─ date_publication: 2024-07-05 14:30:00                  │
│  ├─ date_limite: 2024-12-31                                │
│  └─ recruteur_id: 5 (ID du recruteur)                      │
└────────────────────┬────────────────────────────────────────┘
                     │
                     ▼
┌─────────────────────────────────────────────────────────────┐
│  3️⃣  CANDIDAT VISITE LA PAGE DES OFFRES                     │
├─────────────────────────────────────────────────────────────┤
│  URL: /jobs/liste_offres/?q=Python&category=1&order_by=recent
│                                                             │
│  La vue appelle:                                            │
│  offre_filter = OffreFilter(Offre.objects.all())           │
└────────────────────┬────────────────────────────────────────┘
                     │
                     ▼
┌─────────────────────────────────────────────────────────────┐
│  4️⃣  FILTRAGE APPLIQUÉ PAR OffreFilter                     │
├─────────────────────────────────────────────────────────────┤
│  Step 1: offre_filter.search("Python")                     │
│         → Filtre: titre ILIKE "%Python%" OR               │
│                   description ILIKE "%Python%"             │
│         → Résultat: 42 offres matchent                      │
│                                                             │
│  Step 2: offre_filter.by_category(1)                      │
│         → Filtre: category_id = 1                          │
│         → Résultat: 35 offres matchent                      │
│                                                             │
│  Step 3: offre_filter.order_by('recent')                  │
│         → Trie par: date_publication DESC                  │
│         → Résultat: Offre #42 en premier (la plus récente) │
└────────────────────┬────────────────────────────────────────┘
                     │
                     ▼
┌─────────────────────────────────────────────────────────────┐
│  5️⃣  AFFICHAGE AU CANDIDAT                                  │
├─────────────────────────────────────────────────────────────┤
│  Template: liste_offres.html                               │
│                                                             │
│  ┌────────────────────────────────────────┐               │
│  │ 📋 Offres disponibles                   │               │
│  │ 35 résultats                            │               │
│  │                                         │               │
│  │ Filtres actifs:                         │               │
│  │ • Recherche: "Python"                   │               │
│  │ • Catégorie: Informatique               │               │
│  │                                         │               │
│  │ ┌─────────────────────────────┐        │               │
│  │ │ 💼 Développeur Python       │        │               │
│  │ │ 📍 Paris                    │        │               │
│  │ │ 📅 Publié: 05/07/2024       │        │               │
│  │ │ ⏰ Date limite: 31/12/2024   │        │               │
│  │ │                             │        │               │
│  │ │ [Postuler]  [Voir candidats]│        │               │
│  │ └─────────────────────────────┘        │               │
│  │                                         │               │
│  │ (35 autres offres affichées...)         │               │
│  └────────────────────────────────────────┘               │
└─────────────────────────────────────────────────────────────┘
```

---

## 🔗 Connexion des éléments

### 1️⃣ Création d'offre → Base de données
**Code:** [jobs/views.py](jobs/views.py#L88-L100)
```python
# Quand le recruteur crée une offre
Offre.objects.create(
    recruteur=request.user,
    titre=request.POST['titre'],           # ← Champ filtrable
    category=category,                     # ← Champ filtrable
    location=request.POST.get('location'), # ← Champ filtrable
    description=request.POST['description'], # ← Champ filtrable
    date_limite=date_limite,
)
```

### 2️⃣ Filtrage des offres
**Code:** [jobs/filters.py](jobs/filters.py)
```python
# OffreFilter lit les offres et les filtre
class OffreFilter:
    def __init__(self, queryset=None):
        self.queryset = queryset or Offre.objects.all()  # ← Récupère TOUTES les offres
    
    def search(self, query):
        # Filtre par titre ET description
        return self.queryset.filter(
            Q(titre__icontains=query) | 
            Q(description__icontains=query)
        )
    
    def by_category(self, category_id):
        # Filtre par catégorie
        return self.queryset.filter(category__id=category_id)
    
    def by_location(self, location):
        # Filtre par localisation
        return self.queryset.filter(location__icontains=location)
```

### 3️⃣ Affichage au candidat
**Code:** [templates/jobs/liste_offres.html](templates/jobs/liste_offres.html)
```django
{# Affiche les offres filtrées #}
{% for offre in offres %}
  <div class="card">
    <h5>{{ offre.titre }}</h5>
    <p class="badge">{{ offre.category.name }}</p>
    <p class="badge">{{ offre.location }}</p>
    <p>{{ offre.description }}</p>
    ...
  </div>
{% endfor %}
```

---

## ✅ Exemple concret: Flux complet

### Étape 1: Recruteur crée une offre
```
URL: /jobs/creer_offre/
POST:
  titre = "Senior Développeur Python"
  category = 1 (Informatique)
  location = "Paris"
  description = "Nous recherchons un développeur Python expérimenté..."
  date_limite = "2024-12-31"
```

**Résultat en BD:**
```sql
INSERT INTO jobs_offre (
  recruteur_id, titre, category_id, location, 
  description, date_publication, date_limite
) VALUES (
  5, 'Senior Développeur Python', 1, 'Paris',
  'Nous recherchons...', '2024-07-05 14:30:00', '2024-12-31'
);
```

### Étape 2: Candidat cherche "Python à Paris"
```
URL: /jobs/liste_offres/?q=Python&location=Paris&order_by=recent
```

**Filtrage appliqué:**
```python
offres = OffreFilter() \
    .search("Python")           # ✓ Match titre "Senior Développeur Python"
    .by_location("Paris")       # ✓ Match location "Paris"
    .order_by('recent')         # ✓ Trie par date récente
    .get_queryset()
```

### Étape 3: Candidat voit l'offre
```
✓ OFFRE AFFICHÉE:
  Titre: Senior Développeur Python
  Catégorie: Informatique
  Localisation: Paris
  Date: 05/07/2024
  Limite: 31/12/2024
  
  [Postuler] [Voir candidats]
```

---

## 🎯 Points clés

✅ **Les offres créées par les recruteurs sont AUTOMATIQUEMENT filtrables** car:
- Elles sont créées dans la table `Offre`
- Elles ont tous les champs nécessaires (titre, category, location, description)
- Le système `OffreFilter` interroge `Offre.objects.all()` sans restriction

✅ **Aucune configuration supplémentaire n'est nécessaire**
- Une nouvelle offre créée = Immédiatement visible dans les filtres
- Les filtres s'appliquent automatiquement
- Les candidats voient les dernières offres en premier (par défaut)

✅ **Les filtres s'appliquent en temps réel**
- Pas de délai de synchronisation
- Pas de cache à nettoyer
- Les modifications d'offre affectent immédiatement les résultats

---

## 🔧 Cas d'utilisation réels

### Cas 1: Recruteur crée une offre → Elle s'affiche immédiatement
```
T=0:00   Recruteur crée "Développeur Python à Tunis"
T=0:01   Candidat voit l'offre en filtrant "Python" + "Tunis"
```

### Cas 2: Candidat change les filtres → Les résultats se mettent à jour
```
Avant: /jobs/liste_offres/?q=Python
  - Affiche 15 offres Python (toutes localisations)

Après: /jobs/liste_offres/?q=Python&location=Paris
  - Affiche 5 offres Python à Paris
```

### Cas 3: Recruteur supprime une offre → Elle disparaît du filtrage
```
Offre supprimée via supprimer_offre()
→ Django ORM: offre.delete()
→ Offre disparaît de Offre.objects.all()
→ Plus visible dans les filtres
```

---

## 📈 Architecture scalable

Le système est conçu pour grandir:
- 10 offres ✓
- 100 offres ✓
- 1000 offres ✓ (peut nécessiter de l'indexing SQL)
- 10000+ offres ✓ (pagination recommandée)

---

## 🚀 Prochaines améliorations possibles

Pour optimiser si vous avez beaucoup d'offres:

```python
# Ajouter de l'indexing en BD
class Offre(models.Model):
    ...
    class Meta:
        indexes = [
            models.Index(fields=['titre']),
            models.Index(fields=['location']),
            models.Index(fields=['category']),
            models.Index(fields=['-date_publication']),
        ]

# Ajouter la pagination
from django.core.paginator import Paginator

offres = OffreFilter().apply_all(**params).get_queryset()
paginator = Paginator(offres, 10)  # 10 offres par page
page = paginator.get_page(request.GET.get('page'))
```

---

## Résumé

```
RECRUTEUR AJOUTE OFFRE
        ↓
    BD: Offre créée
        ↓
CANDIDAT FILTRAGE
        ↓
OffreFilter.apply_all()
        ↓
RÉSULTATS AFFICHÉS
```

**C'est automatique et instantané!** ✨
