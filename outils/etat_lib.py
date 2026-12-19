"""Lecture / écriture de l'état du projet (etat/*.json) et choix des vagues."""
from __future__ import annotations

import fcntl
import json
import os
import re
import tempfile
from contextlib import contextmanager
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
    """Écrit d'abord les trois fichiers temporaires, puis les met en place : la fenêtre d'état déchiré est minimale."""
    dossier = Path(racine) / "etat"
    dossier.mkdir(parents=True, exist_ok=True)
    temporaires = []
    try:
        for attr, nom in FICHIERS.items():
            fd, tmp = tempfile.mkstemp(dir=dossier, prefix=f".{nom}.", suffix=".tmp")
            temporaires.append((tmp, dossier / nom))
            with os.fdopen(fd, "w", encoding="utf-8") as f:
                json.dump(getattr(etat, attr), f, ensure_ascii=False, indent=2)
                f.write("\n")
        for tmp, cible in temporaires:
            os.replace(tmp, cible)
    finally:
        for tmp, _ in temporaires:
            if os.path.exists(tmp):
                os.unlink(tmp)


@contextmanager
def verrou(racine: Path):
    """Verrou exclusif sur l'état : toute séquence charger → modifier → sauver doit le tenir. Non réentrant."""
    chemin = Path(racine) / "etat" / ".verrou"
    chemin.parent.mkdir(parents=True, exist_ok=True)
    with open(chemin, "a") as f:
        fcntl.flock(f, fcntl.LOCK_EX)
        try:
            yield
        finally:
            fcntl.flock(f, fcntl.LOCK_UN)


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
    with verrou(racine):
        return _reinitialiser(racine)


def _reinitialiser(racine: Path) -> list[str]:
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


def marquer(racine: Path, tache_id: str, statut: str, motif: str | None = None) -> None:
    """Change le statut d'une tâche ; avec un motif, le pose et efface debloquer_par (réouverture)."""
    if statut not in STATUTS_TACHE:
        raise ValueError(f"statut inconnu : {statut}")
    with verrou(racine):
        etat = charger(racine)
        if tache_id not in etat.taches:
            raise KeyError(f"tâche inconnue : {tache_id}")
        etat.taches[tache_id]["statut"] = statut
        if motif:
            etat.taches[tache_id]["motif"] = motif
            etat.taches[tache_id]["debloquer_par"] = None
        etat.taches[tache_id]["maj_le"] = aujourdhui()
        sauver(racine, etat)


def chercher_personnes(etat: Etat, nom: str, prenoms: str, annee: int | None = None) -> list[dict]:
    """Personnes de l'état dont le nom correspond et dont les prénoms contiennent ceux demandés (±2 ans)."""
    from pistes import annee as annee_de, normaliser
    voulus = set(normaliser(prenoms).split())
    trouves = []
    for p in sorted(etat.personnes.values(), key=lambda p: p["id"]):
        if normaliser(p.get("nom")) != normaliser(nom) or not voulus <= set(normaliser(p.get("prenoms")).split()):
            continue
        a = annee_de((p.get("naissance") or {}).get("date"))
        if annee and a and abs(a - annee) > 2:
            continue
        trouves.append(p)
    return trouves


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
