"""Peut-on lancer un agent de plus ? Lit l'utilisation hebdomadaire écrite par le mod « éventail » dans .salve/usage.json.

  python3 outils/salve/utilisation.py [--seuil 81]

Code de sortie : 0 = continuer, 1 = seuil atteint, 2 = chiffre absent ou trop vieux (30 min).
"""
import json
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from salve import TRAVAIL  # noqa: E402


def verdict(fichier: Path, seuil: float, maintenant: float) -> tuple[int, str]:
    try:
        d = json.loads(fichier.read_text(encoding="utf-8"))
        pct = next(l["percentUsed"] for l in d["rateLimits"] if l["kind"] == "seven_day")
        age = maintenant - d["lu"] / 1000
    except (OSError, ValueError, KeyError, StopIteration):
        return 2, "INCONNU : pas de chiffre d'utilisation (mod « éventail » non chargé ?)"
    if age > 1800:
        return 2, f"INCONNU : dernier chiffre {pct} %, vieux de {int(age // 60)} min"
    if pct >= seuil:
        return 1, f"STOP : {pct} % de la semaine (seuil {seuil:g} %), ne plus lancer d'agent"
    return 0, f"CONTINUER : {pct} % de la semaine (seuil {seuil:g} %)"


if __name__ == "__main__":
    a = sys.argv[1:]
    code, texte = verdict(TRAVAIL / "usage.json", float(a[a.index("--seuil") + 1]) if "--seuil" in a else 81, time.time())
    print(texte)
    sys.exit(code)
