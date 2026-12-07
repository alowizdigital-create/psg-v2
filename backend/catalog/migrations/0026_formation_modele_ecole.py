"""Formation — Class of Week : ouverture « formation » (photo détourée), bandeau d'atouts,
présentation avec photos, et cartes de formations. Appliqué une seule fois sur un site installé."""
from pathlib import Path

from django.core.files import File
from django.db import migrations
from django.db.models import F

IMAGES = Path(__file__).resolve().parents[1] / "seed" / "images"


def image(obj, champ, chemin):
    if chemin and (IMAGES / chemin).exists():
        with (IMAGES / chemin).open("rb") as f:
            getattr(obj, champ).save(Path(chemin).name, File(f), save=False)


def creer(Section, Element, e, data, ordre):
    data = dict(data)
    elements = data.pop("elements")
    section = Section.objects.create(page="entreprise", entreprise=e, ordre=ordre, **data)
    for j, el in enumerate(elements):
        el = dict(el)
        chemin = el.pop("image")
        element = Element(section=section, ordre=j, **el)
        image(element, "image", chemin)
        element.save()


def appliquer(apps, schema_editor):
    from catalog.seed import contenu

    Entreprise = apps.get_model("catalog", "Entreprise")
    Section = apps.get_model("catalog", "Section")
    Element = apps.get_model("catalog", "ElementSection")
    e = Entreprise.objects.filter(slug="formation").first()
    if not e:
        return
    if e.hero_style == "photos" and not e.hero_titre:
        hero = dict(contenu.FORMATION_HERO)
        chemin = hero.pop("hero_image")
        for champ, valeur in hero.items():
            setattr(e, champ, valeur)
        image(e, "hero_image", chemin)
        e.save()
    if Section.objects.filter(entreprise=e, type__in=["atouts", "presentation", "parcours"]).exists():
        return
    # Les cartes « Se former aux métiers… » deviennent les cartes de formations.
    Section.objects.filter(entreprise=e, type="cartes", titre__icontains="Se former").update(
        type="parcours", sur_titre="Nos formations",
        bouton_label="Voir toutes nos formations", bouton_lien="/catalogue?entreprise=formation")
    Section.objects.filter(entreprise=e).update(ordre=F("ordre") + 2)
    creer(Section, Element, e, contenu.FORMATION_ATOUTS, 0)
    creer(Section, Element, e, contenu.FORMATION_PRESENTATION, 1)


class Migration(migrations.Migration):
    dependencies = [("catalog", "0025_hero_formation")]
    operations = [migrations.RunPython(appliquer, migrations.RunPython.noop)]
