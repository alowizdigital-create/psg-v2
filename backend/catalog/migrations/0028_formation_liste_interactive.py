"""Formation — Class of Week : les cartes de formations deviennent une liste interactive."""
from django.db import migrations


def appliquer(apps, schema_editor):
    Section = apps.get_model("catalog", "Section")
    Section.objects.filter(entreprise__slug="formation", type="parcours").update(type="survol")


class Migration(migrations.Migration):
    dependencies = [("catalog", "0027_formation_photo_etudiante")]
    operations = [migrations.RunPython(appliquer, migrations.RunPython.noop)]
