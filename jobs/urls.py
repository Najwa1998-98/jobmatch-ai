from django.urls import path
from . import views

urlpatterns = [
    path('', views.liste_offres, name='liste_offres'),
    path('dashboard/', views.dashboard, name='dashboard'),
    path('creer/', views.creer_offre, name='creer_offre'),
    path('modifier/<int:offre_id>/', views.modifier_offre, name='modifier_offre'),
    path('supprimer/<int:offre_id>/', views.supprimer_offre, name='supprimer_offre'),
    path('cv/upload/', views.uploader_cv, name='uploader_cv'),
    path('recommandations/', views.offres_recommandees, name='offres_recommandees'),
    path('postuler/<int:offre_id>/', views.postuler, name='postuler'),
    path('candidats/<int:offre_id>/', views.candidats_pour_offre, name='candidats_offre'),
]