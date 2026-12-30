"""Applique un lot d'actes au registre : essai complet sur une copie, puis `arbre.py maj` seulement si tout passe.

  python3 outils/salve/appliquer.py .salve/lots/b1.py [--essai]

Le lot est un fichier Python qui définit L = [ … ] avec :
  A(sosa, evt, date, lieu, depot, cote, vue, url, texte)   acte vu en image (niveau A)
  R(sosa, evt, date, lieu, depot, url, texte)              relevé ou index (niveau B)
  D(sosa, evt, date, commune, ark, vue, cote, texte)       acte du Doubs lu avec planches_ad25.py (URL retrouvée toute seule)
  P(sosa, nom, prenoms, sexe, note)                        nouvel ancêtre (le placer AVANT ses actes)
  N(sosa, note)                                            note
  X(sosa, evt, raison, detail, action, toi=False, url="")   acte bloqué, avec la raison (vue Blocages ; raisons : registre/REGLES.md)
Tout argument nommé en plus (metiers=[…], note="…") est ajouté à la modification.
"""
import json
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from salve import RACINE, dossier  # noqa: E402


def A(sosa, evt, date, lieu, depot, cote, vue, url, texte, **x):
    return {"sosa": sosa, "evenement": evt, "date": date, "lieu": lieu,
            "source": {"type": "acte", "niveau": "A", "depot": depot, "cote": cote, "vue": str(vue), "url": url, "transcription": texte}, **x}


def R(sosa, evt, date, lieu, depot, url, texte, **x):
    return {"sosa": sosa, "evenement": evt, "date": date, "lieu": lieu,
            "source": {"type": "releve", "niveau": "B", "depot": depot, "url": url, "transcription": texte}, **x}


def D(sosa, evt, date, commune, ark, vue, cote, texte, **x):
    url = (dossier("images") / f"{ark}_{str(vue).split('-')[0]}.jpg.url").read_text()
    return A(sosa, evt, date, f"{commune}, Doubs, France", "AD Doubs", cote, vue, url, texte, **x)


def P(sosa, nom, prenoms, sexe, note, **x):
    return {"sosa": sosa, "personne": {"nom": nom, "prenoms": prenoms, "sexe": sexe}, "note": note, **x}


def N(sosa, note, **x):
    return {"sosa": sosa, "note": note, **x}


def X(sosa, evt, raison, detail, action="", toi=False, url="", **x):
    return {"sosa": sosa, "evenement": evt, "blocage": {"raison": raison, "detail": detail, "action": action, "toi": toi, "url": url}, **x}


def lire(lot: Path) -> list[dict]:
    if lot.suffix == ".json":
        d = json.loads(lot.read_text(encoding="utf-8"))
        return d if isinstance(d, list) else [d]
    g = {"A": A, "R": R, "D": D, "P": P, "N": N, "X": X}
    exec(compile(lot.read_text(encoding="utf-8"), str(lot), "exec"), g)
    return g["L"]


def essayer(modifs: list[dict], racine: Path = RACINE) -> str | None:
    """Joue tout le lot sur une copie du registre. Renvoie l'erreur, ou None. `maj` écrit au fur et à mesure :
    sans cet essai, un lot refusé au milieu resterait à moitié appliqué."""
    import arbre
    from registre import base as B
    with tempfile.TemporaryDirectory() as tmp:
        shutil.copytree(racine / "registre", Path(tmp) / "registre")
        reg = B.Registre(Path(tmp))
        for i, m in enumerate(modifs, 1):
            try:
                arbre.appliquer(reg, m)
            except Exception as e:  # noqa: BLE001 : toute erreur doit bloquer le lot
                return f"élément {i} (sosa {m.get('sosa')}) : {e}"
    return None


def main(argv: list[str]) -> int:
    fichiers = [a for a in argv if not a.startswith("--")]
    if len(fichiers) != 1:
        print(__doc__)
        return 2
    lot = Path(fichiers[0]).resolve()
    modifs = lire(lot)
    erreur = essayer(modifs)
    if erreur:
        print(f"REFUS, rien n'a été écrit : {erreur}")
        return 1
    if "--essai" in argv:
        print(f"essai réussi : {len(modifs)} modifications, rien n'a été écrit")
        return 0
    sortie = dossier("lots") / f"{lot.stem}.maj.json"
    sortie.write_text(json.dumps(modifs, ensure_ascii=False, indent=1), encoding="utf-8")
    return subprocess.run([sys.executable, "outils/arbre.py", "maj", str(sortie)], cwd=RACINE).returncode


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
