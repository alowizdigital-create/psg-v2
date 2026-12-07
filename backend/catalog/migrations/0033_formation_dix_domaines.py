"""Formation — Class of Week : 1 mois de formation intensive et 10 domaines (IA, bureautique,
e-commerce, site web ajoutés) ; les textes modifiés dans l'admin sont conservés."""
from django.db import migrations
from django.db.models import Max, Q


def appliquer(apps, schema_editor):
    from catalog.seed import contenu

    Entreprise = apps.get_model("catalog", "Entreprise")
    Section = apps.get_model("catalog", "Section")
    Element = apps.get_model("catalog", "ElementSection")
    Offre = apps.get_model("catalog", "Offre")
    Option = apps.get_model("catalog", "Option")
    e = Entreprise.objects.filter(Q(slug="formation") | Q(nom__icontains="class of week")).first()
    if not e:
        return

    # Chiffres de l'ouverture
    chiffres = e.hero_chiffres or ""
    nouveau = chiffres.replace("6 | Domaines", "10 | Domaines").replace("1 semaine | ", "1 mois | ")
    if nouveau != chiffres:
        e.hero_chiffres = nouveau
        e.save(update_fields=["hero_chiffres"])

    # Bandeau d'atouts
    Element.objects.filter(section__entreprise=e, section__type="atouts",
                           titre="6 domaines de formation").update(titre="10 domaines de formation")

    # Domaines : la liste interactive (ou les cartes) « Se former… »
    bloc = Section.objects.filter(entreprise=e, type__in=["survol", "parcours", "cartes"],
                                  titre__icontains="Se former").first()
    if bloc:
        ordre = (bloc.elements.aggregate(m=Max("ordre"))["m"] or 0) + 1
        for nom, icone, texte in contenu.FORMATION_NOUVEAUX_DOMAINES:
            if not bloc.elements.filter(titre__iexact=nom).exists():
                Element.objects.create(section=bloc, titre=nom, icone=icone, texte=texte, ordre=ordre)
                ordre += 1

    # Offre « Session Class of Week » : durée et filières
    for offre in Offre.objects.filter(entreprise=e):
        if "semaine intensive" in (offre.resume or ""):
            offre.resume = "Un mois de formation intensive pour apprendre un métier avec nos experts."
            offre.save(update_fields=["resume"])
        groupe = offre.groupes.filter(libelle__icontains="filière").first()
        if groupe:
            ordre = (groupe.options.aggregate(m=Max("ordre"))["m"] or 0) + 1
            for nom, _, _ in contenu.FORMATION_NOUVEAUX_DOMAINES:
                if not groupe.options.filter(libelle__iexact=nom).exists():
                    Option.objects.create(groupe=groupe, libelle=nom, ordre=ordre)
                    ordre += 1


class Migration(migrations.Migration):
    dependencies = [("catalog", "0032_icones_formation")]
    operations = [migrations.RunPython(appliquer, migrations.RunPython.noop)]
