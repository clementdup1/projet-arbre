"""AD59 (Archives départementales du Nord) : registres paroissiaux et d'état civil.

Usage : python3 outils/sources/ad59.py COMMUNE [ANNEE]    (ex. HAYNECOURT 1880)
Donne cote, nombre de vues et URL de visionneuse (ouverture des images via Chrome).
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _mnesys as m  # noqa: E402

BASE = "https://archivesdepartementales.lenord.fr"
FORM_ETAT_CIVIL = "dc4e871d-0b62-41fb-9921-5ded573781b8"


def registres(commune, annee=None):
    return m.chercher(BASE, FORM_ETAT_CIVIL, commune.upper(), annee, {"facet_media": "image"})


if __name__ == "__main__":
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    m.affiche(registres(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else None))
