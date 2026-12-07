"""AFRIJEUNE TV : ouverture en vidéo plein écran, sans texte (teaser fourni, compressé pour le web)."""
from pathlib import Path

from django.core.files import File
from django.db import migrations
from django.db.models import Q

DOSSIER = Path(__file__).resolve().parents[1] / "seed" / "images" / "videos"


def appliquer(apps, schema_editor):
    Entreprise = apps.get_model("catalog", "Entreprise")
    e = Entreprise.objects.filter(Q(slug="afrijeune-plus") | Q(nom__icontains="afrijeune tv")).first()
    if not e:
        return
    if not e.hero_video:
        with (DOSSIER / "afrijeune-tv-web.mp4").open("rb") as f:
            e.hero_video.save("afrijeune-tv-web.mp4", File(f), save=False)
        with (DOSSIER / "afrijeune-tv.jpg").open("rb") as f:
            e.hero_video_affiche.save("afrijeune-tv.jpg", File(f), save=False)
    if e.hero_style == "photos":
        e.hero_style = "video"
    e.save(update_fields=["hero_video", "hero_video_affiche", "hero_style"])


class Migration(migrations.Migration):
    dependencies = [("catalog", "0034_hero_video_style")]
    operations = [migrations.RunPython(appliquer, migrations.RunPython.noop)]
