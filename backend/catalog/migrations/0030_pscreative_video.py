"""PS Studio Créative : vidéo d'ouverture (déjà compressée pour le web) à la place de l'image."""
from pathlib import Path

from django.core.files import File
from django.db import migrations

DOSSIER = Path(__file__).resolve().parents[1] / "seed" / "images" / "videos"


def appliquer(apps, schema_editor):
    Entreprise = apps.get_model("catalog", "Entreprise")
    e = Entreprise.objects.filter(slug="pscreative").first()
    if not e or e.hero_video:
        return
    with (DOSSIER / "pscreative-web.mp4").open("rb") as f:
        e.hero_video.save("pscreative-web.mp4", File(f), save=False)
    with (DOSSIER / "pscreative.jpg").open("rb") as f:
        e.hero_video_affiche.save("pscreative.jpg", File(f), save=False)
    e.save(update_fields=["hero_video", "hero_video_affiche"])


class Migration(migrations.Migration):
    dependencies = [("catalog", "0029_video_ouverture")]
    operations = [migrations.RunPython(appliquer, migrations.RunPython.noop)]
