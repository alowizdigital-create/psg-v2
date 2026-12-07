"""PS Studio Créative : vidéo d'ouverture, en reconnaissant l'entreprise par son nom.

La migration 0030 cherchait l'adresse « pscreative », qui peut avoir été changée dans l'admin.
"""
from pathlib import Path

from django.core.files import File
from django.db import migrations
from django.db.models import Q

DOSSIER = Path(__file__).resolve().parents[1] / "seed" / "images" / "videos"


def appliquer(apps, schema_editor):
    Entreprise = apps.get_model("catalog", "Entreprise")
    candidates = Entreprise.objects.filter(
        Q(slug="pscreative") | Q(slug__icontains="studio") | Q(nom__icontains="studio")).order_by("ordre", "id")
    e = candidates.first()
    if not e or e.hero_video:
        return
    with (DOSSIER / "pscreative-web.mp4").open("rb") as f:
        e.hero_video.save("pscreative-web.mp4", File(f), save=False)
    with (DOSSIER / "pscreative.jpg").open("rb") as f:
        e.hero_video_affiche.save("pscreative.jpg", File(f), save=False)
    e.save(update_fields=["hero_video", "hero_video_affiche"])


class Migration(migrations.Migration):
    dependencies = [("catalog", "0030_pscreative_video")]
    operations = [migrations.RunPython(appliquer, migrations.RunPython.noop)]
