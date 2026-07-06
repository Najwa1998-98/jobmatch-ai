from functools import wraps
from datetime import datetime, date
from django.db.models import Q
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from .models import Category, Offre, Candidat, Candidature
from .filters import OffreFilter
from ai_matching.matching import calculer_score, recommander_offres, extraire_texte_pdf


def role_required(role):
    def decorator(view_func):
        @wraps(view_func)
        def _wrapped(request, *args, **kwargs):
            if request.user.role != role:
                messages.error(request, 'Accès refusé : réservé aux utilisateurs %s.' % ('recruteurs' if role == 'recruteur' else 'candidats'))
                return redirect('liste_offres')
            return view_func(request, *args, **kwargs)
        return _wrapped
    return decorator


def home(request):
    return render(request, 'home.html')


@login_required
def liste_offres(request):
    """
    Affiche la liste des offres d'emploi avec filtrage avancé
    Utilise la classe OffreFilter pour une meilleure maintenabilité
    """
    # Récupérer les paramètres de filtrage depuis la requête
    query = request.GET.get('q', '').strip()
    category = request.GET.get('category', '')
    location = request.GET.get('location', '').strip()
    date_from = request.GET.get('date_from', '').strip()
    date_to = request.GET.get('date_to', '').strip()
    order_by = request.GET.get('order_by', 'recent')
    
    # Appliquer tous les filtres en utilisant la classe OffreFilter
    offre_filter = OffreFilter(Offre.objects.all())
    offres = offre_filter.apply_all(
        q=query,
        category=category,
        location=location,
        date_from=date_from,
        date_to=date_to,
        order_by=order_by
    ).get_queryset()
    
    # Récupérer les offres déjà postulées pour l'utilisateur
    candidat = Candidat.objects.filter(utilisateur=request.user).first()
    offres_postulees = set()
    if candidat:
        offres_postulees = set(
            Candidature.objects.filter(candidat=candidat).values_list('offre_id', flat=True)
        )
    
    # Récupérer les données pour les options de filtrage
    categories = Category.objects.all()
    locations = Offre.objects.exclude(location__exact='').values_list('location', flat=True).distinct()
    
    # Vérifier si des filtres sont actifs
    filters_applied = offre_filter.get_filters_applied()
    has_active_filters = offre_filter.has_active_filters()
    
    return render(request, 'jobs/liste_offres.html', {
        'offres': offres,
        'offres_postulees': offres_postulees,
        'q': query,
        'category': category,
        'location': location,
        'date_from': date_from,
        'date_to': date_to,
        'order_by': order_by,
        'categories': categories,
        'locations': locations,
        'filters_applied': filters_applied,
        'has_active_filters': has_active_filters,
    })

@login_required
@role_required('recruteur')
def creer_offre(request):
    categories = Category.objects.all()
    if request.method == 'POST':
        categorie_id = request.POST.get('category')
        category = Category.objects.filter(id=categorie_id).first() if categorie_id else None
        date_limite = request.POST.get('date_limite')
        Offre.objects.create(
            recruteur=request.user,
            titre=request.POST['titre'],
            category=category,
            location=request.POST.get('location', '').strip(),
            description=request.POST['description'],
            date_limite=date_limite or None,
        )
        messages.success(request, 'Offre créée avec succès.')
        return redirect('liste_offres')
    return render(request, 'jobs/creer_offre.html', {
        'categories': categories,
        'is_edit': False,
    })

@login_required
@role_required('recruteur')
def modifier_offre(request, offre_id):
    offre = get_object_or_404(Offre, id=offre_id, recruteur=request.user)
    categories = Category.objects.all()
    if request.method == 'POST':
        categorie_id = request.POST.get('category')
        category = Category.objects.filter(id=categorie_id).first() if categorie_id else None
        offre.titre = request.POST['titre']
        offre.category = category
        offre.location = request.POST.get('location', '').strip()
        offre.description = request.POST['description']
        offre.date_limite = request.POST.get('date_limite') or None
        offre.save()
        messages.success(request, 'Offre modifiée avec succès.')
        return redirect('dashboard')
    return render(request, 'jobs/creer_offre.html', {
        'categories': categories,
        'offre': offre,
        'is_edit': True,
    })

@login_required
@role_required('recruteur')
def supprimer_offre(request, offre_id):
    offre = get_object_or_404(Offre, id=offre_id, recruteur=request.user)
    if request.method == 'POST':
        offre.delete()
        messages.success(request, 'Offre supprimée avec succès.')
        return redirect('dashboard')
    return redirect('dashboard')


@login_required
@role_required('candidat')
def uploader_cv(request):
    candidat, _ = Candidat.objects.get_or_create(utilisateur=request.user)
    if request.method == 'POST' and request.FILES.get('cv'):
        fichier = request.FILES['cv']
        candidat.cv_fichier = fichier
        candidat.save()
        candidat.cv_texte = extraire_texte_pdf(candidat.cv_fichier)
        candidat.save()
        messages.success(request, 'CV téléchargé avec succès. Voici vos recommandations.')
        return redirect('offres_recommandees')
    return render(request, 'jobs/uploader_cv.html')


@login_required
@role_required('candidat')
def offres_recommandees(request):
    candidat = Candidat.objects.filter(utilisateur=request.user).first()
    if not candidat or not candidat.cv_texte:
        messages.info(request, 'Téléchargez d’abord votre CV pour obtenir des recommandations personnalisées.')
        return redirect('uploader_cv')
    offres = Offre.objects.all()
    resultats = recommander_offres(candidat, offres)
    return render(request, 'jobs/recommandations.html', {'resultats': resultats})

@login_required
@role_required('candidat')
def postuler(request, offre_id):
    offre = get_object_or_404(Offre, id=offre_id)
    candidat = Candidat.objects.filter(utilisateur=request.user).first()
    if not candidat:
        messages.error(request, 'Vous devez télécharger un CV avant de postuler.')
        return redirect('uploader_cv')
    if offre.date_limite and date.today() > offre.date_limite:
        messages.error(request, 'La date limite de candidature pour cette offre est dépassée.')
        return redirect('liste_offres')

    score = calculer_score(candidat.cv_texte, offre.description)
    candidature, created = Candidature.objects.get_or_create(
        offre=offre,
        candidat=candidat,
        defaults={'score_matching': score}
    )
    if created:
        messages.success(request, f"Votre candidature pour '{offre.titre}' a bien été enregistrée.")
    else:
        messages.info(request, f"Vous avez déjà postulé à '{offre.titre}'.")
    return redirect('liste_offres')


@login_required
@role_required('recruteur')
def candidats_pour_offre(request, offre_id):
    offre = get_object_or_404(Offre, id=offre_id)
    candidatures = Candidature.objects.filter(offre=offre).order_by('-score_matching')
    return render(request, 'jobs/candidats_offre.html', {'offre': offre, 'candidatures': candidatures})


@login_required
def dashboard(request):
    if request.user.role == 'candidat':
        candidat = Candidat.objects.filter(utilisateur=request.user).first()
        candidatures = []
        if candidat:
            candidatures = Candidature.objects.filter(candidat=candidat).select_related('offre')
        num_candidatures = candidatures.count() if candidat else 0
        return render(request, 'jobs/dashboard_candidat.html', {
            'candidat': candidat,
            'candidatures': candidatures,
            'num_candidatures': num_candidatures,
        })

    if request.user.role == 'recruteur':
        offres = Offre.objects.filter(recruteur=request.user).prefetch_related('candidature_set')
        total_offres = offres.count()
        total_applications = Candidature.objects.filter(offre__recruteur=request.user).count()
        return render(request, 'jobs/dashboard_recruteur.html', {
            'offres': offres,
            'total_offres': total_offres,
            'total_applications': total_applications,
        })

    messages.error(request, 'Rôle utilisateur inconnu.')
    return redirect('liste_offres')