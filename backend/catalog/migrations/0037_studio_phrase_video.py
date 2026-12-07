"""PS Studio Créative : courte phrase centrée sur la vidéo d'ouverture."""
from django.db import migrations
from django.db.models import Q


def appliquer(apps, schema_editor):
    Entreprise = apps.get_model("catalog", "Entreprise")
    Entreprise.objects.filter(Q(slug="pscreative") | Q(slug__icontains="studio") | Q(nom__icontains="studio"),
                              hero_titre="").update(hero_titre="Immortalisez un moment important de votre vie")


class Migration(migrations.Migration):
    dependencies = [("catalog", "0036_aide_phrase")]
    operations = [migrations.RunPython(appliquer, migrations.RunPython.noop)]
