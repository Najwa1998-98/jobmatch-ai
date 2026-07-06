from django.contrib import admin
from .models import Category, Offre, Candidat, Candidature

admin.site.register(Category)
admin.site.register(Offre)
admin.site.register(Candidat)
admin.site.register(Candidature)