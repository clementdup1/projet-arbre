"""Intègre le travail d'une tâche (travail/Txxxx/) dans l'état. Seul point d'écriture de etat/.

Usage : python3 outils/integrer.py --racine RACINE T0001
Refuse (code 1, état intact) tout résultat ou vérification mal formé.
"""
from __future__ import annotations

import argparse
import copy
import json
import re
import shutil
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import etat_lib as el  # noqa: E402
import export_gedcom  # noqa: E402

VERDICTS = ("confirme", "infirme", "incertain", "reference_a_corriger")
CONFIANCES = ("forte", "moyenne", "faible")
TYPES_ACTE = ("naissance", "bapteme", "mariage", "deces", "matricule", "recensement", "index")
EVENEMENTS = ("naissance", "bapteme", "deces")
CHAMPS_RESULTAT = ("tache", "statut", "personne")
CHAMPS_TROUVE = ("parents", "preuves", "filiation_preuves", "identification", "confiance")
CHAMPS_PREUVE = ("ref", "type_acte", "date", "lieu", "url", "extrait", "niveau")
CHAMPS_PARENT = ("nom", "prenoms", "sexe")


class ErreurIntegration(Exception):
    pass


# --------------------------------------------------------------------------- validation

def _lire(chemin: Path, quoi: str) -> dict:
    if not chemin.exists():
        raise ErreurIntegration(f"{quoi} absent : {chemin}")
    try:
        d = json.loads(chemin.read_text(encoding="utf-8"))
    except json.JSONDecodeError as e:
        raise ErreurIntegration(f"{quoi} n'est pas du JSON valide ({chemin}) : {e}") from e
    if not isinstance(d, dict):
        raise ErreurIntegration(f"{quoi} doit être un objet JSON : {chemin}")
    return d


def _exiger(d: dict, champs, ou: str) -> None:
    manquants = [c for c in champs if c not in d]
    if manquants:
        raise ErreurIntegration(f"{ou} : champ(s) manquant(s) {', '.join(manquants)}")


def _refs_evenement(ev, ou: str, refs: set) -> None:
    if ev is None:
        return
    if not isinstance(ev, dict):
        raise ErreurIntegration(f"{ou} doit être un objet ou null")
    for r in ev.get("preuves", []):
        if r not in refs:
            raise ErreurIntegration(f"{ou} cite la preuve inconnue « {r} »")


def valider_resultat(res: dict, tache_id: str, tache: dict, etat: el.Etat) -> None:
    _exiger(res, CHAMPS_RESULTAT, "resultat.json")
    if res["tache"] != tache_id:
        raise ErreurIntegration(f"resultat.json concerne {res['tache']}, pas {tache_id}")
    if res["personne"] != tache["personne"]:
        raise ErreurIntegration(f"resultat.json vise {res['personne']} mais la tâche vise {tache['personne']}")
    if res["statut"] not in ("trouve", "bloque"):
        raise ErreurIntegration(f"statut de résultat inconnu : {res['statut']!r} (trouve|bloque)")
    if res["statut"] == "bloque":
        return
    _exiger(res, CHAMPS_TROUVE, "resultat.json (trouve)")
    if res["confiance"] not in CONFIANCES:
        raise ErreurIntegration(f"confiance inconnue : {res['confiance']!r}")
    refs = set()
    for i, pr in enumerate(res["preuves"]):
        _exiger(pr, CHAMPS_PREUVE, f"preuves[{i}]")
        if pr["niveau"] not in ("A", "B"):
            raise ErreurIntegration(f"preuves[{i}] : niveau {pr['niveau']!r} hors A/B (C n'est jamais une preuve)")
        if pr["type_acte"] not in TYPES_ACTE:
            raise ErreurIntegration(f"preuves[{i}] : type_acte inconnu {pr['type_acte']!r}")
        if not pr["url"] and not pr.get("cote"):
            raise ErreurIntegration(f"preuves[{i}] : ni URL ni cote")
        if pr["ref"] in refs:
            raise ErreurIntegration(f"preuves : référence en double « {pr['ref']} »")
        refs.add(pr["ref"])
    if not res["filiation_preuves"]:
        raise ErreurIntegration("filiation_preuves est vide")
    for r in res["filiation_preuves"]:
        if r not in refs:
            raise ErreurIntegration(f"filiation_preuves cite la preuve inconnue « {r} »")
    parents = res["parents"]
    if not isinstance(parents, dict) or not (parents.get("pere") or parents.get("mere")):
        raise ErreurIntegration("parents : au moins un parent est requis pour un résultat « trouve »")
    for role in ("pere", "mere"):
        p = parents.get(role)
        if p is None:
            continue
        if p.get("existant"):
            if p["existant"] not in etat.personnes:
                raise ErreurIntegration(f"parents.{role}.existant : {p['existant']} n'existe pas dans l'état")
        else:
            _exiger(p, CHAMPS_PARENT, f"parents.{role}")
        for ev in ("naissance", "bapteme", "deces"):
            _refs_evenement(p.get(ev), f"parents.{role}.{ev}", refs)
    for ev, val in (res.get("faits_enfant") or {}).items():
        if ev in EVENEMENTS:
            _refs_evenement(val, f"faits_enfant.{ev}", refs)
    enfant = etat.personnes[res["personne"]]
    for role in ("pere", "mere"):
        p = parents.get(role)
        if p and enfant.get(role) and p.get("existant") != enfant[role]:
            raise ErreurIntegration(f"{res['personne']} a déjà un {role} ({enfant[role]}) dans l'état")


def valider_verification(v: dict, tache_id: str) -> None:
    _exiger(v, ("tache", "verdict"), "verification.json")
    if v["tache"] != tache_id:
        raise ErreurIntegration(f"verification.json concerne {v['tache']}, pas {tache_id}")
    if v["verdict"] not in VERDICTS:
        raise ErreurIntegration(f"verdict inconnu : {v['verdict']!r} ({'|'.join(VERDICTS)})")


# --------------------------------------------------------------------------- application

def _nouvelle_tache(etat: el.Etat, personne: dict) -> str:
    tid = el.nouvel_id(etat.taches, "T")
    etat.taches[tid] = {"id": tid, "personne": personne["id"], "generation": personne["generation"],
                        "branche": personne["branche"], "statut": "a_faire", "tentatives": 0,
                        "pistes": [], "notes": [], "debloquer_par": None, "motif": None,
                        "cree_le": el.aujourdhui(), "maj_le": el.aujourdhui()}
    return tid


def _evenement(ev, carte: dict):
    if not ev:
        return None
    return {"date": ev.get("date"), "lieu": ev.get("lieu"),
            "preuves": [carte[r] for r in ev.get("preuves", [])]}


def _fusionner_fait(enfant: dict, cle: str, nouveau: dict, tache_id: str) -> None:
    actuel = enfant.get(cle)
    if not actuel:
        enfant[cle] = nouveau
        return
    differences = [f"{c} {actuel.get(c)!r} ≠ {nouveau.get(c)!r}" for c in ("date", "lieu")
                   if actuel.get(c) and nouveau.get(c) and actuel.get(c) != nouveau.get(c)]
    if differences:
        enfant.setdefault("notes", []).append(
            f"{tache_id} : {cle} — l'acte donne {nouveau.get('date')} à {nouveau.get('lieu')} "
            f"({'; '.join(differences)}), valeur existante conservée")
        return
    for c in ("date", "lieu"):
        if not actuel.get(c) and nouveau.get(c):
            actuel[c] = nouveau[c]
    actuel.setdefault("preuves", [])
    actuel["preuves"] += [p for p in nouveau["preuves"] if p not in actuel["preuves"]]


def _appliquer_confirme(etat: el.Etat, res: dict, verif: dict, tache_id: str) -> list[str]:
    tache = etat.taches[tache_id]
    enfant = etat.personnes[res["personne"]]
    carte = {}
    for pr in res["preuves"]:
        pid = el.nouvel_id(etat.preuves, "PR")
        carte[pr["ref"]] = pid
        donnees = {k: v for k, v in pr.items() if k != "ref"}
        donnees.update({
            "id": pid, "tache": tache_id,
            "confiance": pr.get("confiance") or res["confiance"],
            "consulte_le": pr.get("consulte_le") or el.aujourdhui(),
            "verification": {"verdict": verif["verdict"], "notes": verif.get("notes", ""),
                             "modele": verif.get("modele"), "date": el.aujourdhui()},
        })
        for c in ("depot", "cote", "vue"):
            donnees.setdefault(c, "")
        donnees.setdefault("personnes_citees", [])
        etat.preuves[pid] = donnees

    crees = []
    for role, decalage, sexe in (("pere", 0, "M"), ("mere", 1, "F")):
        p = res["parents"].get(role)
        if not p:
            continue
        sosa = 2 * enfant["sosa"] + decalage
        if p.get("existant"):
            existant = etat.personnes[p["existant"]]
            if existant.get("sosa") != sosa:
                existant.setdefault("notes", []).append(f"Implexe : aussi sosa {sosa} (via {enfant['id']}, {tache_id})")
            enfant[role] = existant["id"]
            continue
        gen = el.sosa_vers_generation(sosa)
        pid = el.nouvel_id(etat.personnes, "P")
        etat.personnes[pid] = {
            "id": pid, "nom": p["nom"], "prenoms": p["prenoms"], "sexe": p.get("sexe") or sexe,
            "sosa": sosa, "generation": gen,
            "branche": p["nom"] if gen == 3 else enfant["branche"],
            "statut": "prouve",
            "naissance": _evenement(p.get("naissance"), carte),
            "bapteme": _evenement(p.get("bapteme"), carte),
            "deces": _evenement(p.get("deces"), carte),
            "metiers": list(p.get("metiers") or []),
            "pere": None, "mere": None, "filiation_preuves": [], "notes": [],
        }
        enfant[role] = pid
        crees.append(pid)
        _nouvelle_tache(etat, etat.personnes[pid])

    enfant["filiation_preuves"] = enfant.get("filiation_preuves", []) + [
        carte[r] for r in res["filiation_preuves"] if carte[r] not in enfant.get("filiation_preuves", [])]
    for cle, ev in (res.get("faits_enfant") or {}).items():
        if cle in EVENEMENTS and ev:
            _fusionner_fait(enfant, cle, _evenement(ev, carte), tache_id)
        elif cle == "metiers":
            enfant["metiers"] = enfant.get("metiers", []) + [m for m in ev if m not in enfant.get("metiers", [])]
    tache["statut"] = "prouve"
    tache["motif"] = None
    tache["notes"].append(f"Prouvé ({res['confiance']}) : {res['identification']}")
    return crees


def _archiver(dossier: Path, tentative: int) -> None:
    cible = dossier / f"essai-{tentative}"
    n = tentative
    while cible.exists():
        n += 1
        cible = dossier / f"essai-{tentative}-{n}"
    cible.mkdir(parents=True)
    for nom in ("resultat.json", "verification.json"):
        if (dossier / nom).exists():
            shutil.move(str(dossier / nom), str(cible / nom))


# --------------------------------------------------------------------------- rapports et fiches

def _nom_fiche(source: str) -> str:
    nom = re.sub(r"[^a-z0-9_-]+", "-", source.lower()).strip("-")
    return nom or "divers"


def ajouter_apprentissages(racine: Path, apprentissages: list, tache_id: str) -> None:
    dossier = racine / ".claude" / "skills" / "genealogie" / "sources"
    for a in apprentissages or []:
        if not a.get("texte"):
            continue
        fiche = dossier / f"{_nom_fiche(a.get('source', 'divers'))}.md"
        fiche.parent.mkdir(parents=True, exist_ok=True)
        texte = fiche.read_text(encoding="utf-8") if fiche.exists() else f"# {a.get('source', 'divers')}\n"
        if "## Retours terrain" not in texte:
            texte = texte.rstrip("\n") + "\n\n## Retours terrain\n"
        texte = texte.rstrip("\n") + f"\n- {el.aujourdhui()} ({tache_id}) : {a['texte'].strip()}\n"
        fiche.write_text(texte, encoding="utf-8")


def ajouter_divergences(racine: Path, etat: el.Etat, res: dict, tache_id: str) -> None:
    if not res.get("divergences"):
        return
    chemin = racine / "rapports" / "divergences.md"
    chemin.parent.mkdir(parents=True, exist_ok=True)
    texte = chemin.read_text(encoding="utf-8") if chemin.exists() else \
        "# Divergences avec l'arbre MyHeritage\n\nL'acte gagne : ces écarts sont à revoir par Clément.\n"
    p = etat.personnes[res["personne"]]
    for d in res["divergences"]:
        texte = texte.rstrip("\n") + f"\n- {el.aujourdhui()} {tache_id} ({p['id']} {p['prenoms']} {p['nom']}) : {d}\n"
    chemin.write_text(texte, encoding="utf-8")


def regenerer_bloquees(racine: Path, etat: el.Etat) -> None:
    lignes = ["# Tâches bloquées", "", "Régénéré par integrer.py. Elles seront retentées quand le déblocage arrivera.", ""]
    bloquees = [t for t in sorted(etat.taches.values(), key=lambda t: t["id"]) if t["statut"] == "bloque"]
    if not bloquees:
        lignes.append("Aucune.")
    for t in bloquees:
        p = etat.personnes.get(t["personne"], {})
        lignes.append(f"## {t['id']} — {p.get('prenoms', '')} {p.get('nom', '')} ({t['personne']}, sosa {p.get('sosa')})")
        lignes.append(f"- débloquer par : {t.get('debloquer_par') or '?'}")
        if t.get("motif"):
            lignes.append(f"- motif : {t['motif']}")
        for n in t.get("notes", [])[-8:]:
            lignes.append(f"- {n}")
        lignes.append("")
    chemin = racine / "rapports" / "bloquees.md"
    chemin.parent.mkdir(parents=True, exist_ok=True)
    chemin.write_text("\n".join(lignes).rstrip() + "\n", encoding="utf-8")


# --------------------------------------------------------------------------- point d'entrée

def integrer(racine: Path, tache_id: str) -> str:
    racine = Path(racine)
    etat = el.charger(racine)
    if tache_id not in etat.taches:
        raise ErreurIntegration(f"tâche inconnue : {tache_id}")
    if etat.taches[tache_id]["statut"] == "prouve":
        raise ErreurIntegration(f"{tache_id} est déjà prouvée : intégration refusée")
    dossier = racine / "travail" / tache_id
    res = _lire(dossier / "resultat.json", "resultat.json")
    valider_resultat(res, tache_id, etat.taches[tache_id], etat)
    verif = None
    if (dossier / "verification.json").exists():
        verif = _lire(dossier / "verification.json", "verification.json")
        valider_verification(verif, tache_id)
    if res["statut"] == "trouve" and verif and verif["verdict"] == "confirme" and res["confiance"] == "faible":
        raise ErreurIntegration("confiance « faible » : le lien n'entre pas dans l'arbre")

    nouveau = copy.deepcopy(etat)
    tache = nouveau.taches[tache_id]
    tache["maj_le"] = el.aujourdhui()
    archiver = False
    consomme = True  # les apprentissages sont versés quand le résultat est consommé

    if res["statut"] == "bloque":
        tache["statut"] = "bloque"
        tache["debloquer_par"] = res.get("debloquer_par")
        tache["notes"] += [f"Essai : {e}" for e in res.get("essais", [])]
        if res.get("besoin_outil"):
            tache["notes"].append(f"Besoin d'outil : {res['besoin_outil']}")
        tache["tentatives"] += 1
        archiver = True
        resume = f"{tache_id} bloquée (débloquer par : {tache['debloquer_par']})"
    elif verif is None:
        tache["statut"] = "a_verifier"
        consomme = False
        resume = f"{tache_id} en attente de vérification"
    elif verif["verdict"] == "confirme":
        crees = _appliquer_confirme(nouveau, res, verif, tache_id)
        resume = f"{tache_id} prouvée ({res['confiance']}) : {len(crees)} personne(s) créée(s)"
    elif verif["verdict"] in ("infirme", "incertain"):
        tache["notes"].append(f"Vérification {verif['verdict']} : {verif.get('notes', '')}")
        if tache["tentatives"] >= 1:
            tache["statut"], tache["motif"] = "bloque", "conflit_persistant"
            tache["debloquer_par"] = tache.get("debloquer_par") or "arbitrage de Clément"
        else:
            tache["statut"] = "conflit"
        tache["tentatives"] += 1
        archiver = True
        resume = f"{tache_id} -> {tache['statut']} (vérification {verif['verdict']})"
    else:  # reference_a_corriger
        tache["notes"].append(f"Référence à corriger : {verif.get('notes', '')}")
        if tache.get("motif") == "reference_a_corriger":
            tache["statut"] = "bloque"
            tache["debloquer_par"] = tache.get("debloquer_par") or "référence inexploitable"
        else:
            tache["statut"], tache["motif"] = "a_faire", "reference_a_corriger"
        tache["tentatives"] += 1
        archiver = True
        resume = f"{tache_id} -> {tache['statut']} (référence à corriger)"

    el.sauver(racine, nouveau)
    if archiver:
        _archiver(dossier, tache["tentatives"])
    if consomme:
        ajouter_apprentissages(racine, res.get("apprentissages"), tache_id)
    if verif and verif["verdict"] == "confirme":
        ajouter_divergences(racine, nouveau, res, tache_id)
    regenerer_bloquees(racine, nouveau)
    export_gedcom.ecrire(racine)
    return resume


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--racine", type=Path, default=Path(__file__).resolve().parents[1])
    ap.add_argument("tache")
    args = ap.parse_args(argv)
    try:
        print(integrer(args.racine, args.tache))
    except ErreurIntegration as e:
        print(f"REFUS {args.tache} : {e}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
