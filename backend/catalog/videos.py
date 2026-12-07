"""Vidéos d'ouverture : compression automatique pour le web.

Une vidéo envoyée dans l'admin (jusqu'à 50 Mo) est réencodée en 720p (son conservé en qualité
web, pour le style « vidéo plein écran »), avec démarrage rapide ; une image d'attente est extraite. Une vidéo
de 30 Mo descend ainsi autour de 2 Mo, ce qui compte sur une connexion mobile. Sans ffmpeg sur
la machine, la vidéo est gardée telle quelle.
"""
import os
import shutil
import subprocess
import tempfile
from pathlib import Path

from django.core.files.base import ContentFile

SUFFIXE = "-web.mp4"


def a_optimiser(fichier) -> bool:
    return bool(fichier) and not getattr(fichier, "_committed", True) and not fichier.name.endswith(SUFFIXE)


def optimiser_video(fichier):
    """Retourne (vidéo, image d'attente) en ContentFile, ou (None, None) si impossible."""
    if not shutil.which("ffmpeg"):
        return None, None
    base = Path(fichier.name).stem[:80] or "video"
    with tempfile.TemporaryDirectory() as dossier:
        source = os.path.join(dossier, "source")
        with open(source, "wb") as f:
            for morceau in fichier.chunks():
                f.write(morceau)
        sortie = os.path.join(dossier, "web.mp4")
        affiche = os.path.join(dossier, "affiche.jpg")
        try:
            subprocess.run(
                ["ffmpeg", "-v", "error", "-y", "-i", source,
                 "-vf", "scale=-2:'min(720,ih)':flags=lanczos,fps=30",
                 "-c:v", "libx264", "-preset", "veryfast", "-crf", "27", "-profile:v", "high",
                 "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "96k", "-movflags", "+faststart", sortie],
                check=True, timeout=240, capture_output=True)
            subprocess.run(
                ["ffmpeg", "-v", "error", "-y", "-ss", "1", "-i", sortie, "-frames:v", "1",
                 "-vf", "scale='min(1280,iw)':-2", "-q:v", "3", affiche],
                check=True, timeout=60, capture_output=True)
        except (subprocess.SubprocessError, OSError):
            return None, None
        video = ContentFile(Path(sortie).read_bytes(), name=f"{base}{SUFFIXE}")
        image = ContentFile(Path(affiche).read_bytes(), name=f"{base}.jpg") if os.path.exists(affiche) else None
    return video, image
