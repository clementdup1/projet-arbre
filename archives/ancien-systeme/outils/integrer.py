"""Intègre le travail d'une tâche (travail/Txxxx/) dans l'état. Seul point d'écriture de etat/ (avec etat.py).

Usage : python3 outils/integrer.py --racine RACINE T0001
        python3 outils/integrer.py --racine RACINE --bloquer T0001 MOTIF [--debloquer-par TEXTE]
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
from pistes import annee as annee_de, normaliser  # noqa: E402

VERDICTS = ("confirme", "infirme", "incertain", "reference_a_corriger")
CONFIANCES = ("forte", "moyenne", "faible")
TYPES_ACTE = ("naissance", "bapteme", "mariage", "deces", "matricule", "recensement", "index", "presse")
EVENEMENTS = ("naissance", "bapteme", "deces")
SEXE_DU_ROLE = {"pere": "M", "mere": "F"}
DATE_PRECISE = re.compile(r"^\d{1,2} [A-Z]{3} \d{4}$")


class ErreurIntegration(Exception):
    pass


# --------------------------------------------------------------------------- validation des types

def _err(msg: str):
    raise ErreurIntegration(msg)


def _objet(v, ou: str, null_ok: bool = False) -> None:
    if v is None and null_ok:
        return
    if not isinstance(v, dict):
        _err(f"{ou} doit être un objet{' ou null' if null_ok else ''} (reçu : {type(v).__name__})")


def _chaine(v, ou: str, vide_ok: bool = False, null_ok: bool = False) -> None:
    if v is None and null_ok:
        return
    if not isinstance(v, str):
        _err(f"{ou} doit être une chaîne (reçu : {type(v).__name__})")
    if not vide_ok and not v.strip():
        _err(f"{ou} est vide")


def _liste(v, ou: str, de=str) -> None:
    if not isinstance(v, list):
        _err(f"{ou} doit être une liste (reçu : {type(v).__name__})")
    for i, x in enumerate(v):
        if not isinstance(x, de):
            _err(f"{ou}[{i}] doit être {'une chaîne' if de is str else 'un objet'} (reçu : {type(x).__name__})")


def _exiger(d: dict, champs, ou: str) -> None:
    manquants = [c for c in champs if c not in d]
    if manquants:
        _err(f"{ou} : champ(s) manquant(s) {', '.join(manquants)}")


def _lire(chemin: Path, quoi: str) -> dict:
    if not chemin.exists():
        _err(f"{quoi} absent : {chemin}")
    try:
        d = json.loads(chemin.read_text(encoding="utf-8"))
    except json.JSONDecodeError as e:
        raise ErreurIntegration(f"{quoi} n'est pas du JSON valide ({chemin}) : {e}") from e
    _objet(d, quoi)
    return d


def _valider_evenement(ev, ou: str, refs: set) -> None:
    _objet(ev, ou, null_ok=True)
    if ev is None:
        return
    _chaine(ev.get("date"), f"{ou}.date", null_ok=True, vide_ok=True)
    _chaine(ev.get("lieu"), f"{ou}.lieu", null_ok=True, vide_ok=True)
    _liste(ev.get("preuves", []), f"{ou}.preuves")
    for r in ev.get("preuves", []):
        if r not in refs:
            _err(f"{ou} cite la preuve inconnue « {r} »")


def _valider_commun(res: dict) -> None:
    _liste(res.get("essais", []), "essais")
    _liste(res.get("divergences", []), "divergences")
    _liste(res.get("apprentissages", []), "apprentissages", de=dict)
    for i, a in enumerate(res.get("apprentissages", [])):
        _chaine(a.get("source"), f"apprentissages[{i}].source")
        _chaine(a.get("texte"), f"apprentissages[{i}].texte")
    _chaine(res.get("debloquer_par"), "debloquer_par", null_ok=True, vide_ok=True)
    _chaine(res.get("besoin_outil"), "besoin_outil", null_ok=True, vide_ok=True)


def _ascendants(etat: el.Etat, pid: str) -> set:
    vus, pile = set(), [pid]
    while pile:
        p = etat.personnes.get(pile.pop())
        for role in ("pere", "mere"):
            q = p and p.get(role)
            if q and q not in vus:
                vus.add(q)
                pile.append(q)
    return vus


def _doublons(etat: el.Etat, parent: dict) -> list[str]:
    an = annee_de((parent.get("naissance") or {}).get("date"))
    trouves = []
    for p in etat.personnes.values():
        if normaliser(p.get("nom")) != normaliser(parent["nom"]) or \
                normaliser(p.get("prenoms")) != normaliser(parent["prenoms"]):
            continue
        ap = annee_de((p.get("naissance") or {}).get("date"))
        if an and ap and abs(an - ap) > 2:
            continue
        trouves.append(p["id"])
    return sorted(trouves)


def valider_resultat(res: dict, tache_id: str, tache: dict, etat: el.Etat) -> None:
    _exiger(res, ("tache", "statut", "personne"), "resultat.json")
    if res["tache"] != tache_id:
        _err(f"resultat.json concerne {res['tache']}, pas {tache_id}")
    if res["personne"] != tache["personne"]:
        _err(f"resultat.json vise {res['personne']} mais la tâche vise {tache['personne']}")
    if res["statut"] not in ("trouve", "bloque"):
        _err(f"statut de résultat inconnu : {res['statut']!r} (trouve|bloque)")
    _valider_commun(res)
    if res["statut"] == "bloque":
        return
    _exiger(res, ("parents", "preuves", "filiation_preuves", "identification", "confiance"), "resultat.json (trouve)")
    if res["confiance"] not in CONFIANCES:
        _err(f"confiance inconnue : {res['confiance']!r}")
    _chaine(res["identification"], "identification", vide_ok=True)
    _liste(res["preuves"], "preuves", de=dict)
    refs = set()
    for i, pr in enumerate(res["preuves"]):
        ou = f"preuves[{i}]"
        _exiger(pr, ("ref", "type_acte", "date", "lieu", "url", "extrait", "niveau"), ou)
        for c in ("ref", "type_acte", "niveau"):
            _chaine(pr[c], f"{ou}.{c}")
        for c in ("date", "lieu", "url", "extrait"):
            _chaine(pr[c], f"{ou}.{c}", vide_ok=True, null_ok=(c == "url"))
        for c in ("depot", "cote", "vue"):
            if pr.get(c) is not None and not isinstance(pr[c], (str, int)):
                _err(f"{ou}.{c} doit être une chaîne")
        if pr["niveau"] not in ("A", "B"):
            _err(f"{ou} : niveau {pr['niveau']!r} hors A/B (C n'est jamais une preuve)")
        if pr["type_acte"] not in TYPES_ACTE:
            _err(f"{ou} : type_acte inconnu {pr['type_acte']!r} ({'|'.join(TYPES_ACTE)})")
        if pr.get("confiance") is not None and pr["confiance"] not in ("forte", "moyenne"):
            _err(f"{ou}.confiance {pr['confiance']!r} : une preuve « faible » n'entre pas dans l'arbre")
        if "personnes_citees" in pr:
            _liste(pr["personnes_citees"], f"{ou}.personnes_citees", de=dict)
        if not pr["url"] and not pr.get("cote"):
            _err(f"{ou} : ni URL ni cote")
        if pr["ref"] in refs:
            _err(f"preuves : référence en double « {pr['ref']} »")
        refs.add(pr["ref"])
    _liste(res["filiation_preuves"], "filiation_preuves")
    if not res["filiation_preuves"]:
        _err("filiation_preuves est vide")
    for r in res["filiation_preuves"]:
        if r not in refs:
            _err(f"filiation_preuves cite la preuve inconnue « {r} »")

    parents = res["parents"]
    _objet(parents, "parents")
    for role in ("pere", "mere"):
        _objet(parents.get(role), f"parents.{role}", null_ok=True)
    if not (parents.get("pere") or parents.get("mere")):
        _err("parents : au moins un parent est requis pour un résultat « trouve »")
    enfant_id = res["personne"]
    enfant = etat.personnes[enfant_id]
    for role in ("pere", "mere"):
        p = parents.get(role)
        if p is None:
            continue
        ou = f"parents.{role}"
        if p.get("sexe") is not None and p["sexe"] != SEXE_DU_ROLE[role]:
            _err(f"{ou}.sexe vaut {p['sexe']!r} ; attendu {SEXE_DU_ROLE[role]!r}")
        for ev in EVENEMENTS:
            _valider_evenement(p.get(ev), f"{ou}.{ev}", refs)
        _liste(p.get("metiers") or [], f"{ou}.metiers")
        if p.get("existant"):
            ex = p["existant"]
            _chaine(ex, f"{ou}.existant")
            if ex not in etat.personnes:
                _err(f"{ou}.existant : {ex} n'existe pas dans l'état")
            if ex == enfant_id or enfant_id in _ascendants(etat, ex):
                _err(f"{ou}.existant : {ex} est {enfant_id} lui-même ou un de ses descendants (cycle)")
            sexe_ex = etat.personnes[ex].get("sexe")
            if sexe_ex and sexe_ex != SEXE_DU_ROLE[role]:
                _err(f"{ou}.existant : {ex} est de sexe {sexe_ex}, incompatible avec le rôle {role}")
        else:
            _exiger(p, ("nom", "prenoms"), ou)
            _chaine(p["nom"], f"{ou}.nom")
            _chaine(p["prenoms"], f"{ou}.prenoms")
            if not p.get("homonyme_ecarte"):
                dbl = _doublons(etat, p)
                if dbl:
                    _err(f"{ou} : {p['prenoms']} {p['nom']} ressemble à {', '.join(dbl)} déjà dans l'arbre. "
                         f"Renseigne « existant » si c'est la même personne (implexe), sinon mets "
                         f"« homonyme_ecarte »: true")
        if enfant.get(role) and p.get("existant") != enfant[role]:
            _err(f"{enfant_id} a déjà un {role} ({enfant[role]}) dans l'état")

    faits = res.get("faits_enfant") or {}
    _objet(faits, "faits_enfant")
    for cle, val in faits.items():
        if cle in EVENEMENTS:
            _valider_evenement(val, f"faits_enfant.{cle}", refs)
        elif cle == "metiers":
            _liste(val, "faits_enfant.metiers")


def valider_verification(v: dict, tache_id: str) -> None:
    _exiger(v, ("tache", "verdict"), "verification.json")
    if v["tache"] != tache_id:
        _err(f"verification.json concerne {v['tache']}, pas {tache_id}")
    if v["verdict"] not in VERDICTS:
        _err(f"verdict inconnu : {v['verdict']!r} ({'|'.join(VERDICTS)})")
    _chaine(v.get("notes", ""), "verification.notes", vide_ok=True, null_ok=True)


# --------------------------------------------------------------------------- fusion des faits (l'acte gagne)

def _approximative(date: str) -> bool:
    return not DATE_PRECISE.match(date.strip())


def _compatible(approx: str, precise: str) -> bool:
    ans = [int(a) for a in re.findall(r"\b(\d{4})\b", approx)]
    n = annee_de(precise)
    if not ans or not n:
        return False
    if approx.strip().startswith("BEF"):
        return n <= max(ans)
    if approx.strip().startswith("AFT"):
        return n >= min(ans)
    return min(ans) - 2 <= n <= max(ans) + 2


def _commune(lieu: str) -> str:
    return normaliser(lieu.split(",")[0])


def _fusionner_fait(enfant: dict, cle: str, nouveau: dict, tache_id: str) -> list[str]:
    """Fusionne un événement prouvé par un acte. Renvoie les divergences à signaler à Clément."""
    actuel = enfant.get(cle)
    if not actuel:
        enfant[cle] = nouveau
        return []
    sans_preuve = not actuel.get("preuves")
    remplacer, conflits, divergences = {}, [], []
    a, n = actuel.get("date"), nouveau.get("date")
    if n and a != n:
        if not a or (_approximative(a) and _compatible(a, n)):
            remplacer["date"] = n
        elif sans_preuve:
            remplacer["date"] = n
            divergences.append(f"{cle} : date {a!r} (MyHeritage / non prouvée) remplacée par {n!r} d'après l'acte")
        else:
            conflits.append(f"date {a!r} ≠ {n!r}")
    a, n = actuel.get("lieu"), nouveau.get("lieu")
    if n and a != n:
        if not a or (_commune(a) == _commune(n) and len(n) > len(a)):
            remplacer["lieu"] = n
        elif _commune(a) == _commune(n):
            pass  # même commune, forme existante au moins aussi complète
        elif sans_preuve:
            remplacer["lieu"] = n
            divergences.append(f"{cle} : lieu {a!r} (MyHeritage / non prouvé) remplacé par {n!r} d'après l'acte")
        else:
            conflits.append(f"lieu {a!r} ≠ {n!r}")
    if conflits:
        msg = (f"{tache_id} : {cle} — un acte donne {nouveau.get('date')} à {nouveau.get('lieu')} "
               f"({'; '.join(conflits)}), valeur déjà prouvée conservée")
        enfant.setdefault("notes", []).append(msg)
        return [f"{cle} : deux actes divergent ({'; '.join(conflits)}), valeur déjà prouvée conservée"]
    if remplacer:
        ancien = f"{actuel.get('date')} à {actuel.get('lieu')}"
        actuel.update(remplacer)
        enfant.setdefault("notes", []).append(f"{tache_id} : {cle} précisé(e) par l'acte (avant : {ancien})")
    actuel.setdefault("preuves", [])
    actuel["preuves"] += [p for p in nouveau["preuves"] if p not in actuel["preuves"]]
    return divergences


# --------------------------------------------------------------------------- application

def _nouvelle_tache(etat: el.Etat, personne: dict) -> str:
    tid = el.nouvel_id(etat.taches, "T")
    etat.taches[tid] = {"id": tid, "personne": personne["id"], "generation": personne["generation"],
                        "branche": personne["branche"], "statut": "a_faire", "tentatives": 0,
                        "conflits": 0, "corrections_reference": 0,
                        "pistes": [], "notes": [], "debloquer_par": None, "motif": None,
                        "cree_le": el.aujourdhui(), "maj_le": el.aujourdhui()}
    return tid


def _evenement(ev, carte: dict):
    if not ev:
        return None
    return {"date": ev.get("date"), "lieu": ev.get("lieu"),
            "preuves": [carte[r] for r in ev.get("preuves", [])]}


def _appliquer_confirme(etat: el.Etat, res: dict, verif: dict, tache_id: str) -> tuple[list[str], list[str]]:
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
            "verification": {"verdict": verif["verdict"], "notes": verif.get("notes") or "",
                             "modele": verif.get("modele"), "date": el.aujourdhui()},
        })
        for c in ("depot", "cote", "vue"):
            donnees[c] = "" if donnees.get(c) is None else str(donnees[c])
        donnees["url"] = donnees.get("url") or ""
        donnees.setdefault("personnes_citees", [])
        etat.preuves[pid] = donnees

    crees = []
    for role, decalage in (("pere", 0), ("mere", 1)):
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
            "id": pid, "nom": p["nom"].strip(), "prenoms": p["prenoms"].strip(), "sexe": SEXE_DU_ROLE[role],
            "sosa": sosa, "generation": gen,
            "branche": p["nom"].strip() if gen == 3 else enfant["branche"],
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
    divergences = []
    for cle, ev in (res.get("faits_enfant") or {}).items():
        if cle in EVENEMENTS and ev:
            divergences += _fusionner_fait(enfant, cle, _evenement(ev, carte), tache_id)
        elif cle == "metiers":
            enfant["metiers"] = enfant.get("metiers", []) + [m for m in ev if m not in enfant.get("metiers", [])]
    tache["statut"] = "prouve"
    tache["motif"] = None
    tache["notes"].append(f"Prouvé ({res['confiance']}) : {res['identification']}")
    return crees, divergences


def _archiver(dossier: Path, tentative: int) -> None:
    """Déplace tout le contenu du dossier de travail (sauf les essais précédents) dans essai-N/."""
    if not dossier.exists():
        return
    cible = dossier / f"essai-{tentative}"
    n = 1
    while cible.exists():
        n += 1
        cible = dossier / f"essai-{tentative}-{n}"
    elements = [e for e in dossier.iterdir() if not e.name.startswith("essai-")]
    if not elements:
        return
    cible.mkdir(parents=True)
    for e in elements:
        shutil.move(str(e), str(cible / e.name))


def _bloquer(tache: dict, motif: str, debloquer_par: str | None) -> None:
    tache["statut"] = "bloque"
    tache["motif"] = motif
    tache["debloquer_par"] = debloquer_par or tache.get("debloquer_par") or f"à examiner ({motif})"
    tache["tentatives"] = tache.get("tentatives", 0) + 1
    tache["maj_le"] = el.aujourdhui()


# --------------------------------------------------------------------------- rapports et fiches

def _nom_fiche(source: str) -> str:
    nom = re.sub(r"[^a-z0-9_-]+", "-", source.lower()).strip("-")
    return nom or "divers"


def ajouter_apprentissages(racine: Path, apprentissages: list, tache_id: str) -> None:
    dossier = racine / ".claude" / "skills" / "genealogie" / "sources"
    for a in apprentissages or []:
        if not a.get("texte"):
            continue
        fiche = dossier / f"{_nom_fiche(a.get('source') or 'divers')}.md"
        fiche.parent.mkdir(parents=True, exist_ok=True)
        texte = fiche.read_text(encoding="utf-8") if fiche.exists() else f"# {a.get('source', 'divers')}\n"
        if "## Retours terrain" not in texte:
            texte = texte.rstrip("\n") + "\n\n## Retours terrain\n"
        texte = texte.rstrip("\n") + f"\n- {el.aujourdhui()} ({tache_id}) : {a['texte'].strip()}\n"
        fiche.write_text(texte, encoding="utf-8")


def ajouter_divergences(racine: Path, etat: el.Etat, personne_id: str, divergences: list, tache_id: str) -> None:
    if not divergences:
        return
    chemin = racine / "rapports" / "divergences.md"
    chemin.parent.mkdir(parents=True, exist_ok=True)
    texte = chemin.read_text(encoding="utf-8") if chemin.exists() else \
        "# Divergences avec l'arbre MyHeritage\n\nL'acte gagne : ces écarts sont à revoir par Clément.\n"
    p = etat.personnes[personne_id]
    for d in divergences:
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


def _effets(racine: Path, etapes: list) -> list[str]:
    """Exécute les effets postérieurs à la sauvegarde ; une erreur devient un avertissement, pas un plantage."""
    avertissements = []
    for nom, fonction in etapes:
        try:
            fonction()
        except Exception as e:  # noqa: BLE001 - l'état est déjà sauvé : on signale sans interrompre
            avertissements.append(f"{nom} : {e}")
    return avertissements


def _avec_avertissements(resume: str, avertissements: list[str]) -> str:
    if not avertissements:
        return resume
    return resume + " — AVERTISSEMENT : " + " ; ".join(avertissements) + \
        " (relancer : python3 outils/export_gedcom.py)"


# --------------------------------------------------------------------------- points d'entrée

def integrer(racine: Path, tache_id: str) -> str:
    racine = Path(racine)
    with el.verrou(racine):
        return _integrer(racine, tache_id)


def _integrer(racine: Path, tache_id: str) -> str:
    etat = el.charger(racine)
    if tache_id not in etat.taches:
        _err(f"tâche inconnue : {tache_id}")
    if etat.taches[tache_id]["statut"] == "prouve":
        _err(f"{tache_id} est déjà prouvée : intégration refusée")
    dossier = racine / "travail" / tache_id
    res = _lire(dossier / "resultat.json", "resultat.json")
    valider_resultat(res, tache_id, etat.taches[tache_id], etat)
    verif = None
    if (dossier / "verification.json").exists():
        verif = _lire(dossier / "verification.json", "verification.json")
        valider_verification(verif, tache_id)

    nouveau = copy.deepcopy(etat)
    tache = nouveau.taches[tache_id]
    tache["maj_le"] = el.aujourdhui()
    archiver, consomme = False, True
    divergences: list[str] = []

    if res["statut"] == "bloque":
        tache["notes"] += [f"Essai : {e}" for e in res.get("essais", [])]
        if res.get("besoin_outil"):
            tache["notes"].append(f"Besoin d'outil : {res['besoin_outil']}")
        _bloquer(tache, "recherche_epuisee", res.get("debloquer_par"))
        archiver = True
        resume = f"{tache_id} bloquée (débloquer par : {tache['debloquer_par']})"
    elif res["confiance"] == "faible":
        tache["notes"] += [f"Essai : {e}" for e in res.get("essais", [])]
        tache["notes"].append(f"Trouvé mais confiance faible : {res['identification']}")
        _bloquer(tache, "confiance_faible", res.get("debloquer_par") or "recherche complémentaire")
        archiver = True
        resume = f"{tache_id} bloquée (confiance faible : le lien n'entre pas dans l'arbre)"
    elif verif is None:
        tache["statut"] = "a_verifier"
        consomme = False
        resume = f"{tache_id} en attente de vérification"
    elif verif["verdict"] == "confirme":
        crees, divergences = _appliquer_confirme(nouveau, res, verif, tache_id)
        divergences = list(res.get("divergences", [])) + divergences
        archiver = True  # une tâche rouverte (ex. mere_a_prouver) ne doit pas réappliquer cette vérification
        resume = f"{tache_id} prouvée ({res['confiance']}) : {len(crees)} personne(s) créée(s)"
    elif verif["verdict"] in ("infirme", "incertain"):
        tache["notes"].append(f"Vérification {verif['verdict']} : {verif.get('notes') or ''}")
        if tache.get("conflits", 0) >= 1:
            _bloquer(tache, "conflit_persistant", "arbitrage de Clément")
        else:
            tache["statut"], tache["motif"] = "conflit", "recherche_independante"
            tache["tentatives"] = tache.get("tentatives", 0) + 1
        tache["conflits"] = tache.get("conflits", 0) + 1
        archiver = True
        resume = f"{tache_id} -> {tache['statut']} (vérification {verif['verdict']})"
    else:  # reference_a_corriger
        tache["notes"].append(f"Référence à corriger : {verif.get('notes') or ''}")
        if tache.get("corrections_reference", 0) >= 1:
            _bloquer(tache, "reference_a_corriger", "référence inexploitable")
        else:
            tache["statut"], tache["motif"] = "a_faire", "reference_a_corriger"
            tache["tentatives"] = tache.get("tentatives", 0) + 1
        tache["corrections_reference"] = tache.get("corrections_reference", 0) + 1
        archiver = True
        resume = f"{tache_id} -> {tache['statut']} (référence à corriger)"

    el.sauver(racine, nouveau)
    etapes = []
    if archiver:
        etapes.append(("archivage", lambda: _archiver(dossier, tache["tentatives"])))
    if consomme:
        etapes.append(("apprentissages", lambda: ajouter_apprentissages(racine, res.get("apprentissages"), tache_id)))
    if divergences:
        etapes.append(("divergences", lambda: ajouter_divergences(racine, nouveau, res["personne"], divergences, tache_id)))
    etapes.append(("bloquees.md", lambda: regenerer_bloquees(racine, nouveau)))
    etapes.append(("GEDCOM", lambda: export_gedcom.ecrire(racine)))
    return _avec_avertissements(resume, _effets(racine, etapes))


def bloquer(racine: Path, tache_id: str, motif: str, debloquer_par: str | None = None) -> str:
    """Bloque une tâche à la main (résultat irrécupérable, refus répétés) : archive, rapports, GEDCOM."""
    racine = Path(racine)
    with el.verrou(racine):
        etat = el.charger(racine)
        if tache_id not in etat.taches:
            _err(f"tâche inconnue : {tache_id}")
        tache = etat.taches[tache_id]
        if tache["statut"] == "prouve":
            _err(f"{tache_id} est prouvée : on ne la bloque pas")
        tache["notes"].append(f"Bloquée à la main : {motif}")
        _bloquer(tache, motif, debloquer_par)
        el.sauver(racine, etat)
        avert = _effets(racine, [
            ("archivage", lambda: _archiver(racine / "travail" / tache_id, tache["tentatives"])),
            ("bloquees.md", lambda: regenerer_bloquees(racine, etat)),
            ("GEDCOM", lambda: export_gedcom.ecrire(racine)),
        ])
        return _avec_avertissements(f"{tache_id} bloquée ({motif})", avert)


def acquerir(racine: Path, tache_id: str, pere: tuple | None, mere: tuple | None, note: str) -> str:
    """Lien accepté par Clément sans preuve (connaissance familiale) : parents créés « acquis », leurs tâches ouvertes."""
    racine = Path(racine)
    if not pere and not mere:
        _err("au moins un parent (prénoms, nom) est requis")
    with el.verrou(racine):
        etat = el.charger(racine)
        if tache_id not in etat.taches:
            _err(f"tâche inconnue : {tache_id}")
        tache = etat.taches[tache_id]
        if tache["statut"] == "prouve":
            _err(f"{tache_id} est déjà prouvée : rien à acquérir")
        enfant = etat.personnes[tache["personne"]]
        crees = []
        for role, decalage, valeur in (("pere", 0, pere), ("mere", 1, mere)):
            if not valeur:
                continue
            prenoms, nom = (v.strip() for v in valeur)
            if not prenoms or not nom:
                _err(f"{role} : prénoms et nom requis")
            if enfant.get(role):
                _err(f"{enfant['id']} a déjà un {role} ({enfant[role]})")
            sosa = 2 * enfant["sosa"] + decalage
            gen = el.sosa_vers_generation(sosa)
            pid = el.nouvel_id(etat.personnes, "P")
            etat.personnes[pid] = {
                "id": pid, "nom": nom, "prenoms": prenoms, "sexe": SEXE_DU_ROLE[role],
                "sosa": sosa, "generation": gen, "branche": nom if gen == 3 else enfant["branche"],
                "statut": "acquis", "naissance": None, "bapteme": None, "deces": None, "metiers": [],
                "pere": None, "mere": None, "filiation_preuves": [],
                "notes": [f"ACQUIS : lien avec {enfant['prenoms']} {enfant['nom']} accepté par Clément sans preuve "
                          f"({note}), {el.aujourdhui()}"],
            }
            enfant[role] = pid
            crees.append(pid)
            _nouvelle_tache(etat, etat.personnes[pid])
        tache["statut"], tache["motif"], tache["debloquer_par"] = "prouve", "lien_acquis", None
        tache["notes"].append(f"Lien acquis sur décision de Clément : {note}")
        tache["maj_le"] = el.aujourdhui()
        el.sauver(racine, etat)
        avert = _effets(racine, [
            ("archivage", lambda: _archiver(racine / "travail" / tache_id, tache.get("tentatives", 0))),
            ("bloquees.md", lambda: regenerer_bloquees(racine, etat)),
            ("GEDCOM", lambda: export_gedcom.ecrire(racine)),
        ])
        return _avec_avertissements(f"{tache_id} lien acquis : {len(crees)} parent(s) créé(s) ({', '.join(crees)})", avert)


def _parent_cli(v: str | None) -> tuple | None:
    if not v:
        return None
    if "/" not in v:
        _err(f"parent attendu sous la forme « Prénoms/Nom » : {v!r}")
    prenoms, nom = v.split("/", 1)
    return prenoms, nom


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--racine", type=Path, default=Path(__file__).resolve().parents[1])
    ap.add_argument("--bloquer", action="store_true", help="bloquer la tâche avec le MOTIF donné")
    ap.add_argument("--debloquer-par", default=None)
    ap.add_argument("--acquerir", action="store_true", help="lien accepté par Clément sans preuve (--pere/--mere « Prénoms/Nom », --note)")
    ap.add_argument("--pere")
    ap.add_argument("--mere")
    ap.add_argument("--note", default="décision de Clément")
    ap.add_argument("tache")
    ap.add_argument("motif", nargs="?")
    args = ap.parse_args(argv)
    try:
        if args.acquerir:
            print(acquerir(args.racine, args.tache, _parent_cli(args.pere), _parent_cli(args.mere), args.note))
        elif args.bloquer:
            print(bloquer(args.racine, args.tache, args.motif or "bloque_a_la_main", args.debloquer_par))
        else:
            print(integrer(args.racine, args.tache))
    except ErreurIntegration as e:
        print(f"REFUS {args.tache} : {e}", file=sys.stderr)
        return 1
    except Exception as e:  # noqa: BLE001 - toute erreur avant sauvegarde laisse l'état intact
        print(f"REFUS {args.tache} (erreur inattendue, état intact) : {type(e).__name__}: {e}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
