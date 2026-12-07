"""PS Digital : couleurs bleu néon et couleurs des réseaux sociaux (comme dans la vidéo d'ouverture)."""
from django.db import migrations
from django.db.models import Q


def appliquer(apps, schema_editor):
    Entreprise = apps.get_model("catalog", "Entreprise")
    e = Entreprise.objects.filter(Q(slug="psdigital") | Q(nom__icontains="digital")).order_by("ordre", "id").first()
    if e and e.theme_couleurs == "groupe":
        e.theme_couleurs = "digital"
        e.save(update_fields=["theme_couleurs"])


class Migration(migrations.Migration):
    dependencies = [("catalog", "0040_theme_couleurs")]
    operations = [migrations.RunPython(appliquer, migrations.RunPython.noop)]
