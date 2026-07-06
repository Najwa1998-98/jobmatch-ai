from django.db import migrations


def create_default_categories(apps, schema_editor):
    Category = apps.get_model('jobs', 'Category')
    categories = [
        'Développement',
        'Marketing',
        'Design',
        'Ressources humaines',
        'Finance',
        'Autre',
    ]
    for name in categories:
        Category.objects.get_or_create(name=name)


class Migration(migrations.Migration):

    dependencies = [
        ('jobs', '0002_category_offre_location_alter_candidat_id_and_more'),
    ]

    operations = [
        migrations.RunPython(create_default_categories),
    ]
