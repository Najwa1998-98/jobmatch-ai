from datetime import datetime
from django.db.models import Q, Count
from .models import Offre


class OffreFilter:
    """
    Classe centralisée pour filtrer les offres d'emploi
    Facilite la réutilisation et la maintenabilité du filtrage
    """

    def __init__(self, queryset=None):
        """Initialiser avec un queryset ou utiliser le queryset par défaut"""
        self.queryset = queryset or Offre.objects.all()
        self.filters_applied = {}

    def search(self, query):
        """
        Filtre par mot-clé dans le titre et la description
        
        Args:
            query: Chaîne de recherche
        
        Returns:
            self pour le chaînage
        """
        if query and query.strip():
            query = query.strip()
            self.queryset = self.queryset.filter(
                Q(titre__icontains=query) | Q(description__icontains=query)
            )
            self.filters_applied['q'] = query
        return self

    def by_category(self, category_id):
        """
        Filtre par catégorie
        
        Args:
            category_id: ID de la catégorie
        
        Returns:
            self pour le chaînage
        """
        if category_id:
            self.queryset = self.queryset.filter(category__id=category_id)
            self.filters_applied['category'] = category_id
        return self

    def by_location(self, location):
        """
        Filtre par localisation
        
        Args:
            location: Localisation (lieu de travail)
        
        Returns:
            self pour le chaînage
        """
        if location and location.strip():
            location = location.strip()
            self.queryset = self.queryset.filter(location__icontains=location)
            self.filters_applied['location'] = location
        return self

    def by_date_range(self, date_from=None, date_to=None):
        """
        Filtre par plage de date de publication
        
        Args:
            date_from: Date de début (format: YYYY-MM-DD)
            date_to: Date de fin (format: YYYY-MM-DD)
        
        Returns:
            self pour le chaînage
        """
        if date_from and date_from.strip():
            try:
                date_from_parsed = datetime.strptime(date_from, '%Y-%m-%d').date()
                self.queryset = self.queryset.filter(date_publication__date__gte=date_from_parsed)
                self.filters_applied['date_from'] = date_from
            except ValueError:
                pass

        if date_to and date_to.strip():
            try:
                date_to_parsed = datetime.strptime(date_to, '%Y-%m-%d').date()
                self.queryset = self.queryset.filter(date_publication__date__lte=date_to_parsed)
                self.filters_applied['date_to'] = date_to
            except ValueError:
                pass

        return self

    def by_open_positions(self):
        """
        Filtre pour afficher uniquement les offres dont la date limite n'est pas passée
        
        Returns:
            self pour le chaînage
        """
        from datetime import date
        self.queryset = self.queryset.filter(
            Q(date_limite__isnull=True) | Q(date_limite__gte=date.today())
        )
        self.filters_applied['open_only'] = True
        return self

    def order_by_relevance(self, query):
        """
        Trie les résultats par pertinence (nombre de candidatures)
        
        Args:
            query: Chaîne de recherche pour la pertinence
        
        Returns:
            self pour le chaînage
        """
        # Ajouter un count de candidatures pour le tri
        self.queryset = self.queryset.annotate(
            candidature_count=Count('candidature')
        ).order_by('-candidature_count', '-date_publication')
        return self

    def order_by(self, order_field):
        """
        Trie les résultats selon le champ spécifié

        Args:
            order_field: Champ pour le tri ('recent', 'popular', 'old')

        Returns:
            self pour le chaînage
        """
        if order_field == 'recent':
            self.queryset = self.queryset.order_by('-date_publication')
        elif order_field == 'popular':
            self.queryset = self.queryset.annotate(
                candidature_count=Count('candidature')
            ).order_by('-candidature_count')
        elif order_field == 'old':
            self.queryset = self.queryset.order_by('date_publication')
        else:
            self.queryset = self.queryset.order_by('-date_publication')

        if order_field and order_field != 'recent':
            self.filters_applied['order_by'] = order_field
        return self

    def apply_all(self, **kwargs):
        """
        Applique tous les filtres en une seule appelle
        
        Args:
            **kwargs: Paramètres de filtrage (q, category, location, date_from, date_to, order_by)
        
        Returns:
            self pour le chaînage
        """
        self.search(kwargs.get('q'))
        self.by_category(kwargs.get('category'))
        self.by_location(kwargs.get('location'))
        self.by_date_range(kwargs.get('date_from'), kwargs.get('date_to'))
        
        order_field = kwargs.get('order_by', 'recent')
        self.order_by(order_field)
        
        return self

    def get_queryset(self):
        """Retourne le queryset filtré"""
        return self.queryset

    def get_filters_applied(self):
        """Retourne un dictionnaire des filtres appliqués"""
        return self.filters_applied

    def has_active_filters(self):
        """Retourne True si au moins un filtre est actif"""
        return bool(self.filters_applied)
