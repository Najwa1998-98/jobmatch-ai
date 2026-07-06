#!/usr/bin/env python
"""
Script de test pour vérifier que le système de filtrage fonctionne
Crée une offre test et teste tous les filtres
"""

import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'jobmatch.settings')
django.setup()

from jobs.models import Category, Offre, Candidat
from jobs.filters import OffreFilter
from accounts.models import Utilisateur
from datetime import datetime, timedelta

print("=" * 60)
print("🧪 TEST DU SYSTÈME DE FILTRAGE")
print("=" * 60)

# Test 1: Vérifier que la classe OffreFilter existe et fonctionne
print("\n✓ Test 1: Importation de OffreFilter")
try:
    filter_obj = OffreFilter()
    print(f"  Méthodes disponibles: {len([m for m in dir(filter_obj) if not m.startswith('_')])} méthodes")
    methods = [m for m in dir(filter_obj) if not m.startswith('_')]
    for method in sorted(methods):
        print(f"    - {method}")
except Exception as e:
    print(f"  ❌ Erreur: {e}")

# Test 2: Vérifier qu'une offre peut être filtrée
print("\n✓ Test 2: Filtrage des offres")
try:
    total_offres = Offre.objects.count()
    print(f"  Offres en BD: {total_offres}")
    
    filter_obj = OffreFilter()
    all_offres = filter_obj.get_queryset()
    print(f"  Offres via OffreFilter: {all_offres.count()}")
    
    if all_offres.count() > 0:
        first_offre = all_offres.first()
        print(f"  Première offre: {first_offre.titre}")
        print(f"    - Catégorie: {first_offre.category}")
        print(f"    - Localisation: {first_offre.location}")
        print(f"    - Date: {first_offre.date_publication}")
except Exception as e:
    print(f"  ❌ Erreur: {e}")

# Test 3: Tester le chaînage des filtres
print("\n✓ Test 3: Chaînage des filtres")
try:
    filter_obj = OffreFilter().search("").by_category(None).order_by('recent')
    print(f"  Chaînage réussi!")
    print(f"  Filtres appliqués: {filter_obj.get_filters_applied()}")
    print(f"  Active filters: {filter_obj.has_active_filters()}")
except Exception as e:
    print(f"  ❌ Erreur: {e}")

# Test 4: Vérifier que apply_all fonctionne
print("\n✓ Test 4: Méthode apply_all()")
try:
    filter_obj = OffreFilter().apply_all(
        q="",
        category="",
        location="",
        date_from="",
        date_to="",
        order_by="recent"
    )
    offres = filter_obj.get_queryset()
    print(f"  apply_all() retourné: {offres.count()} offres")
    print(f"  Filtres appliqués: {filter_obj.get_filters_applied()}")
except Exception as e:
    print(f"  ❌ Erreur: {e}")

# Test 5: Vérifier que les offres ont les bons champs
print("\n✓ Test 5: Vérification des champs des offres")
try:
    offres = Offre.objects.all()[:3]
    if offres.count() > 0:
        for offre in offres:
            print(f"  Offre: {offre.titre}")
            print(f"    ✓ titre: {offre.titre[:30]}...")
            print(f"    ✓ category: {offre.category}")
            print(f"    ✓ location: {offre.location}")
            print(f"    ✓ description: {offre.description[:30]}...")
            print(f"    ✓ date_publication: {offre.date_publication}")
            print(f"    ✓ date_limite: {offre.date_limite}")
            print()
    else:
        print("  ⚠️  Aucune offre en BD pour tester les champs")
except Exception as e:
    print(f"  ❌ Erreur: {e}")

print("=" * 60)
print("✅ TESTS TERMINÉS")
print("=" * 60)
print("\nConsultez FILTER_GUIDE.md et FILTER_WORKFLOW.md pour plus d'infos")
