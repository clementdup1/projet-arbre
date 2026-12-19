"""Lecture / écriture de l'état du projet (etat/*.json) et choix des vagues."""
from __future__ import annotations

import json
import os
import re
import tempfile
from dataclasses import dataclass, field
from datetime import date
from pathlib import Path

FICHIERS = {"personnes": "personnes.json", "preuves": "preuves.json", "taches": "file_attente.json"}
STATUTS_TACHE = ("a_faire", "en_cours", "a_verifier", "prouve", "bloque", "conflit")


@dataclass
class Etat:
    personnes: dict = field(default_factory=dict)
    preuves: dict = field(default_factory=dict)
    taches: dict = field(default_factory=dict)


def aujourdhui() -> str:
    return date.today().isoformat()


def lire_json(chemin: Path):
    return json.loads(Path(chemin).read_text(encoding="utf-8"))


def ecrire_json_atomique(chemin: Path, donnees) -> None:
    chemin = Path(chemin)
    chemin.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp = tempfile.mkstemp(dir=chemin.parent, prefix=f".{chemin.name}.", suffix=".tmp")
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            json.dump(donnees, f, ensure_ascii=False, indent=2)
            f.write("\n")
        os.replace(tmp, chemin)
    except BaseException:
        if os.path.exists(tmp):
            os.unlink(tmp)
        raise


def charger(racine: Path) -> Etat:
    dossier = Path(racine) / "etat"
    valeurs = {}
    for attr, nom in FICHIERS.items():
        chemin = dossier / nom
        valeurs[attr] = lire_json(chemin) if chemin.exists() else {}
    return Etat(**valeurs)


def sauver(racine: Path, etat: Etat) -> None:
    dossier = Path(racine) / "etat"
    for attr, nom in FICHIERS.items():
        ecrire_json_atomique(dossier / nom, getattr(etat, attr))


def nouvel_id(d: dict, prefixe: str) -> str:
    motif = re.compile(rf"^{re.escape(prefixe)}(\d+)$")
    nums = [int(m.group(1)) for k in d if (m := motif.match(k))]
    return f"{prefixe}{(max(nums) if nums else 0) + 1:04d}"


def sosa_vers_generation(sosa: int) -> int:
    return sosa.bit_length() - 1


def prochaine_vague(etat: Etat, n: int) -> list[str]:
    """Tâches a_faire : génération la plus basse d'abord, branches alternées (tourniquet), puis id."""
    a_faire = sorted((t for t in etat.taches.values() if t["statut"] == "a_faire"),
                     key=lambda t: (t["generation"], t["id"]))
    choix: list[str] = []
    generations = sorted({t["generation"] for t in a_faire})
    for g in generations:
        par_branche: dict[str, list[str]] = {}
        for t in a_faire:
            if t["generation"] == g:
                par_branche.setdefault(t.get("branche") or "", []).append(t["id"])
        files = list(par_branche.values())
        while any(files):
            for f in files:
                if f:
                    choix.append(f.pop(0))
                    if len(choix) == n:
                        return choix
    return choix


def reinitialiser_en_cours(racine: Path) -> list[str]:
    racine = Path(racine)
    etat = charger(racine)
    remis = []
    for tid, t in sorted(etat.taches.items()):
        if t["statut"] == "en_cours" and not (racine / "travail" / tid / "resultat.json").exists():
            t["statut"] = "a_faire"
            t["maj_le"] = aujourdhui()
            remis.append(tid)
    if remis:
        sauver(racine, etat)
    return remis


def marquer(racine: Path, tache_id: str, statut: str) -> None:
    if statut not in STATUTS_TACHE:
        raise ValueError(f"statut inconnu : {statut}")
    etat = charger(racine)
    if tache_id not in etat.taches:
        raise KeyError(f"tâche inconnue : {tache_id}")
    etat.taches[tache_id]["statut"] = statut
    etat.taches[tache_id]["maj_le"] = aujourdhui()
    sauver(racine, etat)


def resume(etat: Etat) -> list[str]:
    lignes = []
    par_gen: dict[int, int] = {}
    for p in etat.personnes.values():
        par_gen[p.get("generation", 0)] = par_gen.get(p.get("generation", 0), 0) + 1
    gmax = max(par_gen) if par_gen else 0
    lignes.append(f"Personnes : {len(etat.personnes)} (génération max {gmax})")
    lignes.append("  par génération : " + ", ".join(f"G{g}={n}" for g, n in sorted(par_gen.items())))
    par_statut: dict[str, int] = {}
    for t in etat.taches.values():
        par_statut[t["statut"]] = par_statut.get(t["statut"], 0) + 1
    lignes.append(f"Tâches : {len(etat.taches)}")
    lignes.append("  " + ", ".join(f"{s}={par_statut.get(s, 0)}" for s in STATUTS_TACHE))
    liens = {"A": 0, "B": 0}
    for p in etat.personnes.values():
        for pr_id in p.get("filiation_preuves", []):
            niv = etat.preuves.get(pr_id, {}).get("niveau")
            if niv in liens:
                liens[niv] += 1
    lignes.append(f"Preuves de filiation : A (image vue)={liens['A']}, B (relevé)={liens['B']}")
    lignes.append(f"Preuves enregistrées : {len(etat.preuves)}")
    return lignes[:15]
