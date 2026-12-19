"""AD25 (Archives départementales du Doubs) : état civil et registres paroissiaux numérisés.

Usage : python3 outils/sources/ad25.py COMMUNE     (ex. Charquemont ; casse « Titre »)
Le formulaire n'a que le champ commune : filtrer les dates soi-même.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _mnesys as m  # noqa: E402

BASE = "https://archives.doubs.fr"
FORM_ETAT_CIVIL = "4d44dde5-4523-4384-a2da-c1169870f1b2"


def registres(commune):
    return m.chercher(BASE, FORM_ETAT_CIVIL, commune)


if __name__ == "__main__":
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    m.affiche(registres(sys.argv[1]))
