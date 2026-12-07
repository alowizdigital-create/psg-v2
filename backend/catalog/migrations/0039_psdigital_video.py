"""PS Digital : vidéo d'ouverture avec la phrase « Prenez de l'avance… » en haut à gauche."""
from pathlib import Path

from django.core.files import File
from django.db import migrations
from django.db.models import Q

DOSSIER = Path(__file__).resolve().parents[1] / "seed" / "images" / "videos"


def appliquer(apps, schema_editor):
    Entreprise = apps.get_model("catalog", "Entreprise")
    e = Entreprise.objects.filter(Q(slug="psdigital") | Q(nom__icontains="digital")).order_by("ordre", "id").first()
    if not e or e.hero_video:
        return
    with (DOSSIER / "psdigital-web.mp4").open("rb") as f:
        e.hero_video.save("psdigital-web.mp4", File(f), save=False)
    with (DOSSIER / "psdigital.jpg").open("rb") as f:
        e.hero_video_affiche.save("psdigital.jpg", File(f), save=False)
    if not e.hero_titre:
        e.hero_titre = "Prenez de l'avance sur la concurrence avec"
        e.hero_sous_titre = "nos solutions DIGITALES"
    e.hero_alignement = "haut-gauche"
    e.save()


class Migration(migrations.Migration):
    dependencies = [("catalog", "0038_alignement_phrase")]
    operations = [migrations.RunPython(appliquer, migrations.RunPython.noop)]
