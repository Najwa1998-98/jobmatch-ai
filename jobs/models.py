from django.db import models
from django.conf import settings


class Category(models.Model):
    name = models.CharField(max_length=80, unique=True)

    class Meta:
        verbose_name = 'Catégorie'
        verbose_name_plural = 'Catégories'

    def __str__(self):
        return self.name


class Offre(models.Model):
    recruteur = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    titre = models.CharField(max_length=150)
    category = models.ForeignKey(Category, on_delete=models.SET_NULL, null=True, blank=True, related_name='offres')
    location = models.CharField(max_length=120, blank=True)
    description = models.TextField()
    date_publication = models.DateTimeField(auto_now_add=True)
    date_limite = models.DateField(null=True, blank=True)

    def __str__(self):
        return self.titre

class Candidat(models.Model):
    utilisateur = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    cv_texte = models.TextField(blank=True)
    cv_fichier = models.FileField(upload_to='cvs/', blank=True, null=True)

    def __str__(self):
        return self.utilisateur.username

class Candidature(models.Model):
    offre = models.ForeignKey(Offre, on_delete=models.CASCADE)
    candidat = models.ForeignKey(Candidat, on_delete=models.CASCADE)
    score_matching = models.FloatField(default=0)
    date_candidature = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.candidat} -> {self.offre} ({self.score_matching}%)"