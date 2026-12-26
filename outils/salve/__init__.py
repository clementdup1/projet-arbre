"""Outils de /salve (recherche en série). Fichiers de travail dans .salve/ : lots, images, utilisation. Rien d'important n'y reste."""
from pathlib import Path

RACINE = Path(__file__).resolve().parents[2]
TRAVAIL = RACINE / ".salve"


def dossier(nom: str) -> Path:
    d = TRAVAIL / nom
    d.mkdir(parents=True, exist_ok=True)
    return d
