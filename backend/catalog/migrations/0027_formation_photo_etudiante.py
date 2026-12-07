"""Formation — Class of Week : nouvelle photo détourée de l'ouverture (étudiante au pull jaune)."""
from pathlib import Path

from django.core.files import File
from django.db import migrations

IMAGE = Path(__file__).resolve().parents[1] / "seed" / "images" / "formation" / "etudiante.webp"


def appliquer(apps, schema_editor):
    Entreprise = apps.get_model("catalog", "Entreprise")
    e = Entreprise.objects.filter(slug="formation", hero_style="formation").first()
    # Remplace seulement la photo d'origine (ou l'absence de photo), pas une photo choisie dans l'admin.
    if not e or (e.hero_image and "formateur" not in e.hero_image.name):
        return
    with IMAGE.open("rb") as f:
        e.hero_image.save(IMAGE.name, File(f), save=True)


class Migration(migrations.Migration):
    dependencies = [("catalog", "0026_formation_modele_ecole")]
    operations = [migrations.RunPython(appliquer, migrations.RunPython.noop)]
