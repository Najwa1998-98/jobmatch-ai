# 📋 Guide du Système de Filtrage JobMatch

## 📚 Vue d'ensemble

Le système de filtrage a été amélioré pour offrir une meilleure expérience de recherche d'offres d'emploi. Il utilise une architecture centralisée via la classe `OffreFilter` pour une meilleure maintenabilité et extensibilité.

---

## 🎯 Fonctionnalités disponibles

### 1. **Recherche par mot-clé** 🔍
   - **Paramètre**: `q`
   - **Champs recherchés**: Titre et description de l'offre
   - **Utilisation**: Saisissez n'importe quel terme pour trouver les offres correspondantes
   - **Exemple**: "Python", "Data Science", "Développeur"

### 2. **Filtre par catégorie** 📂
   - **Paramètre**: `category`
   - **Description**: Filtrez les offres par domaine d'activité
   - **Options**: Sélectionnez parmi la liste de catégories disponibles
   - **Exemple**: Informatique, Marketing, RH

### 3. **Filtre par localisation** 📍
   - **Paramètre**: `location`
   - **Description**: Filtrez les offres par lieu de travail
   - **Utilisation**: Tapez une ville ou une région
   - **Autocomplete**: Une liste de suggestions s'affiche automatiquement
   - **Exemple**: "Tunis", "Paris", "Remote"

### 4. **Filtre par date** 📅
   - **Paramètres**: `date_from`, `date_to`
   - **Description**: Filtrez les offres publiées dans une plage de dates
   - **Utilisation**: Sélectionnez une date de début et/ou de fin
   - **Cas d'usage**: Voir uniquement les offres récentes ou les plus anciennes

### 5. **Tri des résultats** ↕️
   - **Paramètre**: `order_by`
   - **Options disponibles**:
     - `recent`: Les offres les plus récemment publiées (par défaut)
     - `popular`: Les offres ayant le plus de candidatures
     - `old`: Les offres les plus anciennes
   - **Impact**: Réorganise les résultats selon votre préférence

---

## 🛠️ Utilisation techniques

### Utilisation en Python (dans une vue personnalisée)

```python
from jobs.filters import OffreFilter

# Méthode 1: Chaînage (recommandé)
offres = OffreFilter() \
    .search("Python") \
    .by_category(1) \
    .by_location("Tunis") \
    .order_by('popular') \
    .get_queryset()

# Méthode 2: Avec apply_all
offres = OffreFilter().apply_all(
    q="Python",
    category=1,
    location="Tunis",
    order_by='popular'
).get_queryset()
```

### Récupérer les filtres appliqués

```python
filter_obj = OffreFilter().apply_all(q="Python")
filters_applied = filter_obj.get_filters_applied()
# {'q': 'Python'}

has_filters = filter_obj.has_active_filters()
# True
```

---

## 🎨 Interface utilisateur

### Panneau de filtres
L'interface offre:
- **Champs de saisie** pour la recherche et la localisation
- **Sélecteurs** pour catégorie et tri
- **Sélecteurs de date** pour la plage temporelle
- **Bouton "Réinitialiser"** pour effacer tous les filtres
- **Bouton "Filtrer"** pour appliquer les filtres

### Affichage des filtres actifs
Quand au moins un filtre est appliqué:
- Une **barre d'alerte bleue** affiche les filtres actifs
- Chaque filtre est montré sous forme de **badge**
- Un **bouton de réinitialisation** permet d'effacer les filtres en un clic

### Message "Aucun résultat"
Si aucune offre ne correspond aux filtres:
- Un message explicite s'affiche
- Une suggestion pour réinitialiser les filtres est proposée

---

## 🔧 Architecture technique

### Classe `OffreFilter` ([jobs/filters.py](jobs/filters.py))

#### Méthodes principales

| Méthode | Paramètre | Description |
|---------|-----------|-------------|
| `search(query)` | `str` | Recherche dans titre/description |
| `by_category(category_id)` | `int` | Filtre par catégorie |
| `by_location(location)` | `str` | Filtre par localisation |
| `by_date_range(date_from, date_to)` | `str` (YYYY-MM-DD) | Filtre par plage de dates |
| `order_by(field)` | `str` | Trie les résultats |
| `apply_all(**kwargs)` | `dict` | Applique tous les filtres |
| `get_queryset()` | - | Retourne le queryset filtré |
| `get_filters_applied()` | - | Retourne les filtres appliqués |
| `has_active_filters()` | - | Vérifie s'il y a des filtres actifs |

#### Exemple d'extension

```python
class OffreFilter:
    def by_salary_range(self, min_salary=None, max_salary=None):
        """Nouveau filtre par plage salariale"""
        if min_salary:
            self.queryset = self.queryset.filter(salary__gte=min_salary)
        if max_salary:
            self.queryset = self.queryset.filter(salary__lte=max_salary)
        self.filters_applied['salary_range'] = (min_salary, max_salary)
        return self
```

---

## 📱 Utilisation en URL

Les filtres peuvent être appliqués via l'URL:

```
/jobs/liste_offres/?q=Python&category=1&location=Tunis&order_by=popular
```

### Paramètres d'URL disponibles
- `q`: Mot-clé de recherche
- `category`: ID de la catégorie
- `location`: Localisation
- `date_from`: Date de début (YYYY-MM-DD)
- `date_to`: Date de fin (YYYY-MM-DD)
- `order_by`: Type de tri (recent, popular, old)

---

## 💡 Conseils d'utilisation

### Pour les candidats
1. **Utilisez la recherche** pour trouver des domaines spécifiques
2. **Filtrez par localisation** si vous avez une préférence géographique
3. **Triez par populaire** pour voir les offres les plus demandées
4. **Utilisez les dates** pour trouver les offres les plus récentes

### Pour les développeurs
1. **Utilisez `OffreFilter`** pour tout filtrage d'offres
2. **Chaînez les méthodes** pour un code lisible
3. **Vérifiez `has_active_filters()`** avant d'afficher les messages de réinitialisation
4. **Extendez la classe** plutôt que de modifier la logique dans les vues

---

## 🚀 Améliorations futures possibles

- [ ] Filtre par salaire minimum/maximum
- [ ] Filtre par type de contrat (CDI, CDD, Stage)
- [ ] Filtre par niveau d'expérience
- [ ] Sauvegarde des recherches favoris
- [ ] Alertes par email pour nouvelles offres
- [ ] Pagination des résultats
- [ ] Recherche facettée avancée
- [ ] Support de la recherche avec filtres AJAX (sans recharger la page)

---

## ❓ FAQ

**Q: Comment ajouter un nouveau filtre?**
A: Ajoutez une méthode à la classe `OffreFilter` et appelez-la dans `apply_all()`.

**Q: Comment réinitialiser les filtres?**
A: Cliquez sur le bouton "Réinitialiser" ou accédez à `/jobs/liste_offres/` sans paramètres.

**Q: Puis-je combiner plusieurs filtres?**
A: Oui! Tous les filtres peuvent être combinés. L'interface les applique tous ensemble.

**Q: Le tri affecte-t-il les autres filtres?**
A: Non, le tri ne fait que réorganiser les résultats déjà filtrés.

---

## 📞 Support

Pour des questions ou des suggestions d'amélioration, consultez le code source:
- **Filtrage**: [jobs/filters.py](jobs/filters.py)
- **Vue**: [jobs/views.py](jobs/views.py)
- **Template**: [templates/jobs/liste_offres.html](templates/jobs/liste_offres.html)
