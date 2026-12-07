import pytest
from rest_framework.test import APIClient


@pytest.mark.django_db
def test_offre_publique_cache_options_indisponibles_et_brouillons(mariage, studio):
    from catalog.models import Offre
    Offre.objects.create(entreprise=studio, titre="Brouillon", publiee=False)
    c = APIClient()
    liste = c.get("/api/offres/").json()
    assert [o["titre"] for o in liste] == ["Couverture de mariage"]
    detail = c.get(f"/api/offres/{mariage.slug}/").json()
    libelles = [o["libelle"] for g in detail["groupes"] for o in g["options"]]
    assert "Grue" not in libelles and "Drone" in libelles
    assert c.get("/api/offres/brouillon/").status_code == 404


@pytest.mark.django_db
def test_site_et_pages(studio):
    c = APIClient()
    site = c.get("/api/site/").json()
    assert site["reglages"]["nom"] == "PS GROUP SARL"
    assert [e["slug"] for e in site["entreprises"]] == ["ps-studio-creative"]
    assert c.get("/api/pages/accueil/").status_code == 200
    assert c.get("/api/pages/entreprise/").status_code == 404
    assert c.get(f"/api/entreprises/{studio.slug}/").json()["nom"] == "PS Studio Créative"


@pytest.mark.django_db
def test_diaporama_propre_a_chaque_entreprise(studio):
    import io
    from django.core.files.base import ContentFile
    from PIL import Image
    from catalog.models import HeroSlide

    def img():
        b = io.BytesIO(); Image.new("RGB", (40, 20), "teal").save(b, "PNG")
        return ContentFile(b.getvalue(), name="s.png")

    HeroSlide.objects.create(image=img(), legende="Accueil")
    HeroSlide.objects.create(entreprise=studio, image=img(), legende="Studio")
    HeroSlide.objects.create(entreprise=studio, image=img(), legende="Caché", visible=False)
    c = APIClient()
    assert [s["legende"] for s in c.get("/api/site/").json()["slides"]] == ["Accueil"]
    assert [s["legende"] for s in c.get(f"/api/entreprises/{studio.slug}/").json()["slides"]] == ["Studio"]


@pytest.mark.django_db
def test_seed_page_ps_digital_avec_blocs_animes(settings, tmp_path):
    from django.core.management import call_command
    settings.MEDIA_ROOT = tmp_path
    call_command("seed_contenu", "--sans-offres", verbosity=0)
    page = APIClient().get("/api/entreprises/psdigital/").json()
    types = [s["type"] for s in page["sections"]]
    assert types == ["panneaux", "losanges", "ouverture", "defilant", "survol", "texte_geant"]
    ouverture = page["sections"][2]
    assert ouverture["titre"] == "Êtes-vous prêt ?" and [e["titre"] for e in ouverture["elements"]][0] == "Digital"


@pytest.mark.django_db
def test_lecteur_musique_audio_et_lecture_partielle(settings, tmp_path, client):
    from django.core.files.base import ContentFile
    from catalog.models import Entreprise, ElementSection, Section
    settings.MEDIA_ROOT = tmp_path
    e = Entreprise.objects.create(nom="PS ZIK", slug="zik")
    s = Section.objects.create(page="entreprise", entreprise=e, type="musique", titre="Écoutez")
    el = ElementSection(section=s, titre="Chanson", sous_titre="Artiste")
    el.audio.save("son.mp3", ContentFile(b"0123456789" * 10), save=True)
    page = APIClient().get("/api/entreprises/zik/").json()
    audio = page["sections"][0]["elements"][0]["audio"]
    assert audio.endswith(".mp3")
    r = client.get(audio, HTTP_RANGE="bytes=10-19")
    assert r.status_code == 206 and r["Content-Range"] == "bytes 10-19/100"
    assert b"".join(r.streaming_content) == b"0123456789"
    assert client.get(audio).status_code == 200


@pytest.mark.django_db
def test_lecteur_musique_trois_chansons_maximum(admin_client):
    from catalog.models import Entreprise, Section
    e = Entreprise.objects.create(nom="PS ZIK", slug="zik")
    s = Section.objects.create(page="entreprise", entreprise=e, type="musique", titre="Écoutez")
    from catalog.admin import ElementFormSet  # noqa: F401  (le formset existe)
    from django.forms.models import inlineformset_factory
    from catalog.models import ElementSection
    from django.core.files.uploadedfile import SimpleUploadedFile
    FS = inlineformset_factory(Section, ElementSection, formset=ElementFormSet, fields=["titre", "audio", "lien"], extra=0)
    data = {"elements-TOTAL_FORMS": "4", "elements-INITIAL_FORMS": "0"}
    fichiers = {}
    for i in range(4):
        data[f"elements-{i}-titre"] = f"Chanson {i}"
        fichiers[f"elements-{i}-audio"] = SimpleUploadedFile(f"s{i}.mp3", b"abc", content_type="audio/mpeg")
    fs = FS(data, fichiers, instance=s, prefix="elements")
    assert not fs.is_valid()
    assert "3 chansons au maximum" in str(fs.non_form_errors())


@pytest.mark.django_db
def test_lecteur_musique_lien_spotify_accepte_sans_fichier():
    from django.forms.models import inlineformset_factory
    from catalog.admin import ElementFormSet
    from catalog.models import ElementSection, Entreprise, Section
    e = Entreprise.objects.create(nom="PS ZIK", slug="zik")
    s = Section.objects.create(page="entreprise", entreprise=e, type="musique", titre="Écoutez")
    FS = inlineformset_factory(Section, ElementSection, formset=ElementFormSet, fields=["titre", "audio", "lien"], extra=0)
    base = {"elements-TOTAL_FORMS": "1", "elements-INITIAL_FORMS": "0", "elements-0-titre": "Chanson"}
    assert FS({**base, "elements-0-lien": "https://open.spotify.com/track/abc"}, instance=s, prefix="elements").is_valid()
    assert not FS({**base, "elements-0-lien": ""}, instance=s, prefix="elements").is_valid()


@pytest.mark.django_db
def test_seed_page_formation_modele_ecole(settings, tmp_path):
    from django.core.management import call_command
    settings.MEDIA_ROOT = tmp_path
    call_command("seed_contenu", "--sans-offres", verbosity=0)
    page = APIClient().get("/api/entreprises/formation/").json()
    assert page["hero_style"] == "formation" and page["hero_image"].endswith(".webp")
    assert page["hero_chiffres"][0] == {"valeur": "10", "libelle": "Domaines de formation"}
    assert len(page["hero_points"]) == 3
    assert [s["type"] for s in page["sections"]] == ["atouts", "presentation", "survol", "personnes"]


@pytest.mark.django_db
def test_video_ouverture_compressee_et_affiche(settings, tmp_path):
    import shutil
    import subprocess
    from django.core.files.uploadedfile import SimpleUploadedFile
    from catalog.models import Entreprise
    if not shutil.which("ffmpeg"):
        pytest.skip("ffmpeg absent")
    settings.MEDIA_ROOT = tmp_path
    source = tmp_path / "brute.mp4"
    subprocess.run(["ffmpeg", "-v", "error", "-f", "lavfi", "-i", "testsrc=size=1920x1080:rate=30:duration=2",
                    "-c:v", "libx264", "-pix_fmt", "yuv420p", str(source)], check=True)
    e = Entreprise.objects.create(nom="Studio", slug="studio-video")
    e.hero_video = SimpleUploadedFile("Ma vidéo.mp4", source.read_bytes(), content_type="video/mp4")
    e.save()
    e.refresh_from_db()
    assert e.hero_video.name.endswith("-web.mp4") and e.hero_video_affiche.name.endswith(".jpg")
    hauteur = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v", "-show_entries", "stream=height",
                              "-of", "csv=p=0", e.hero_video.path], capture_output=True, text=True).stdout.strip()
    assert hauteur == "720"
    page = APIClient().get("/api/entreprises/studio-video/").json()
    assert page["hero_video"].endswith("-web.mp4") and page["hero_video_affiche"].endswith(".jpg")
    # Retirer la vidéo retire aussi l'image d'attente.
    e.hero_video = ""
    e.save()
    e.refresh_from_db()
    assert not e.hero_video_affiche


@pytest.mark.django_db
def test_audio_refuse_hors_du_lecteur():
    from django.core.files.uploadedfile import SimpleUploadedFile
    from django.forms.models import inlineformset_factory
    from catalog.admin import ElementFormSet
    from catalog.models import ElementSection, Entreprise, Section
    e = Entreprise.objects.create(nom="PS ZIK", slug="zik")
    s = Section.objects.create(page="entreprise", entreprise=e, type="personnes", titre="Icônes")
    FS = inlineformset_factory(Section, ElementSection, formset=ElementFormSet, fields=["titre", "audio", "lien"], extra=0)
    data = {"elements-TOTAL_FORMS": "1", "elements-INITIAL_FORMS": "0", "elements-0-titre": "Chanson"}
    fichiers = {"elements-0-audio": SimpleUploadedFile("s.mp3", b"abc", content_type="audio/mpeg")}
    fs = FS(data, fichiers, instance=s, prefix="elements")
    assert not fs.is_valid()
    assert "Lecteur de chansons" in str(fs.errors)
