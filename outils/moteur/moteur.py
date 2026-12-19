"""Moteur de recherche par index : profil → index → rapprochement → intégration → file suivante."""
from __future__ import annotations

import json
import sys
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import etat_lib as el  # noqa: E402
from moteur import claude_cli as cc  # noqa: E402
from moteur.index import SOURCES_SCRIPT, SourceIndisponible  # noqa: E402
from moteur.noms import (annee, meme_personne_nommee, mots_lieu, norm, pays_de, score_prenoms,  # noqa: E402
                         sim_nom)

BRANCHES_SANS_PISTES = {"De Groote", "Filz", "Bisoffi"}
PAYS_BRANCHE = {"De Groote": "BE", "Filz": "IT", "Bisoffi": "IT"}  # pays d'origine de ces branches  # consigne de Clément : ni MyHeritage ni Excel
SEUIL = 7          # score minimal pour retenir un acte d'index
ECART = 3          # avance minimale du meilleur candidat sur un candidat contradictoire
STATUTS_ACTIFS = ("a_chercher", "a_reessayer")
ROLES_PARENTS = {"enfant": ("pere", "mere"), "defunt": ("pere", "mere"),
                 "epoux": ("pere_epoux", "mere_epoux"), "epouse": ("pere_epouse", "mere_epouse")}


def aujourdhui() -> str:
    return date.today().isoformat()


# ================================================================= état

class Depot:
    """Accès à l'état : personnes/preuves (etat_lib) + recherches.json + cache d'index + journal des coûts."""

    def __init__(self, racine: Path):
        self.racine = Path(racine)
        self.etat = el.charger(self.racine)
        self.chemin_recherches = self.racine / "etat" / "recherches.json"
        self.recherches = el.lire_json(self.chemin_recherches) if self.chemin_recherches.exists() else {}
        self.couts = self.racine / "etat" / "couts.jsonl"
        self.cache_dir = self.racine / "travail" / "index"

    def sauver(self):
        with el.verrou(self.racine):
            el.sauver(self.racine, self.etat)
            el.ecrire_json_atomique(self.chemin_recherches, self.recherches)

    def cache(self, pid: str) -> dict:
        c = self.cache_dir / f"{pid}.json"
        return el.lire_json(c) if c.exists() else {}

    def ecrire_cache(self, pid: str, donnees: dict):
        el.ecrire_json_atomique(self.cache_dir / f"{pid}.json", donnees)

    def recherche(self, pid: str) -> dict:
        return self.recherches.setdefault(pid, {"personne": pid, "statut": "a_chercher", "sources": {},
                                                "essais": 0, "notes": [], "maj_le": aujourdhui()})


def enfants_de(personnes: dict, pid: str) -> list[dict]:
    return [p for p in personnes.values() if pid in (p.get("pere"), p.get("mere"))]


def a_chercher(personnes: dict) -> list[str]:
    return [pid for pid, p in personnes.items() if not p.get("pere") or not p.get("mere")]


# ================================================================= profil

def profil(etat: el.Etat, pid: str) -> dict:
    p = etat.personnes[pid]
    nais = p.get("naissance") or {}
    an = annee(nais.get("date"))
    enfants = sorted(enfants_de(etat.personnes, pid), key=lambda e: annee((e.get("naissance") or {}).get("date")) or 9999)
    enfant = enfants[0] if enfants else None
    an_enf = annee(((enfant or {}).get("naissance") or {}).get("date"))
    lieu_enf = ((enfant or {}).get("naissance") or {}).get("lieu")
    if an:
        amin = amax = an
    elif an_enf:
        amin, amax = an_enf - (45 if p.get("sexe") == "F" else 60), an_enf - 16
    else:
        amin, amax = 1700, 1950
    conjoint = None
    if enfant:
        autre = enfant.get("mere") if enfant.get("pere") == pid else enfant.get("pere")
        if autre and autre in etat.personnes:
            c = etat.personnes[autre]
            conjoint = {"pid": autre, "nom": c.get("nom"), "prenoms": c.get("prenoms")}
    lieu = nais.get("lieu") or lieu_enf
    deces = p.get("deces") or {}
    pr = {
        "pid": pid, "nom": p.get("nom") or "", "prenoms": p.get("prenoms") or "", "sexe": p.get("sexe"),
        "annee": an, "date_naissance": nais.get("date"), "annee_min": amin, "annee_max": amax,
        "lieu": lieu, "lieux": sorted(mots_lieu(lieu) | mots_lieu(lieu_enf) | mots_lieu(deces.get("lieu"))),
        "conjoint": conjoint, "branche": p.get("branche"),
        "enfant": {"pid": enfant["id"], "prenoms": enfant.get("prenoms"), "nom": enfant.get("nom"),
                   "annee": an_enf, "lieu": lieu_enf} if enfant else None,
        "pays": sorted({x for x in (pays_de(lieu), pays_de(lieu_enf), pays_de(deces.get("lieu")),
                                    PAYS_BRANCHE.get(p.get("branche"))) if x} or {"FR"}),
        "indice": None,
    }
    return pr


def ajouter_indice_piste(pr: dict):
    """Branches françaises seulement : date/lieu de naissance selon MyHeritage/Excel, pour orienter les requêtes."""
    if pr["branche"] in BRANCHES_SANS_PISTES or pr["annee"]:
        return
    try:
        import pistes
        res = pistes.chercher(pr["nom"], pr["prenoms"].split()[0] if pr["prenoms"] else "", None)
    except Exception:
        return
    for r in res:
        an = annee(r["naissance"][0])
        if an and pr["annee_min"] <= an <= pr["annee_max"] and score_prenoms(r["prenoms"], pr["prenoms"]) >= 2:
            pr["indice"] = f"né(e) {r['naissance'][0]} à {r['naissance'][1] or '?'} selon un arbre familial"
            return


# ================================================================= rapprochement

def role_sujet(acte: dict, pr: dict) -> str | None:
    roles = {x["role"] for x in acte["personnes"]}
    if acte["type"] == "naissance":
        return "enfant"
    if acte["type"] == "deces":
        return "defunt"
    if acte["type"] == "mariage":
        if pr["sexe"] == "M":
            return "epoux"
        if pr["sexe"] == "F":
            return "epouse"
        for r in ("epoux", "epouse"):
            if r in roles and any(x["role"] == r and sim_nom(x["nom"], pr["nom"]) >= 0.8 for x in acte["personnes"]):
                return r
    return None


def personne_role(acte: dict, role: str) -> dict | None:
    return next((x for x in acte["personnes"] if x["role"] == role), None)


def score(acte: dict, pr: dict) -> tuple[int, list[str]]:
    """Score d'appariement acte ↔ personne ; -1000 si incompatible. Détail lisible pour le rapport."""
    role = role_sujet(acte, pr)
    sujet = personne_role(acte, role) if role else None
    if not sujet:
        return -1000, ["sujet absent"]
    s, d = 0, []
    sn = sim_nom(sujet["nom"], pr["nom"])
    if sn >= 0.9:
        s += 3; d.append("nom")
    elif sn >= 0.75:
        s += 1; d.append("nom proche")
    else:
        return -1000, ["nom différent"]
    sp = score_prenoms(sujet.get("prenoms"), pr["prenoms"])
    if sp == 0:
        return -1000, ["prénoms différents"]
    s += max(sp, 0); d.append(f"prénoms {sp}")
    # années
    an_acte = acte.get("annee") or annee(acte.get("date"))
    an_naiss = an_acte if acte["type"] == "naissance" else annee((acte.get("naissance_sujet") or {}).get("date"))
    if an_naiss:
        if pr["annee"]:
            ecart = abs(an_naiss - pr["annee"])
            if ecart <= 1:
                s += 3; d.append("année exacte")
            elif ecart <= 3:
                s += 1; d.append("année ±3")
            else:
                return -1000, [f"année {an_naiss} ≠ {pr['annee']}"]
        elif pr["annee_min"] - 1 <= an_naiss <= pr["annee_max"] + 1:
            s += 1; d.append("année dans la fenêtre")
        else:
            return -1000, [f"année {an_naiss} hors fenêtre"]
    if acte["type"] == "mariage" and an_acte:
        if not (pr["annee_min"] + 14 <= an_acte <= pr["annee_max"] + 70):
            return -1000, ["mariage hors fenêtre"]
        if pr.get("enfant") and pr["enfant"].get("annee") and an_acte <= pr["enfant"]["annee"] + 3:
            s += 1; d.append("mariage avant l'enfant")
    # lieux
    lieux_acte = mots_lieu(acte.get("lieu")) | mots_lieu((acte.get("naissance_sujet") or {}).get("lieu")) \
        | mots_lieu(sujet.get("lieu"))
    if lieux_acte & set(pr["lieux"]):
        s += 2; d.append("lieu")
    # conjoint
    if pr.get("conjoint"):
        autre = {"epoux": "epouse", "epouse": "epoux", "defunt": "conjoint"}.get(role)
        c = personne_role(acte, autre) if autre else None
        if c and meme_personne_nommee(c, pr["conjoint"]):
            s += 5; d.append("conjoint")
    return s, d


def parents_de(acte: dict, role: str) -> tuple[dict | None, dict | None]:
    rp, rm = ROLES_PARENTS.get(role, (None, None))
    pere, mere = personne_role(acte, rp) if rp else None, personne_role(acte, rm) if rm else None
    if pere and not pere.get("prenoms"):
        pere = None
    if mere and not mere.get("prenoms"):
        mere = None
    return pere, mere


def _cle_parents(pere, mere) -> str:
    return f"{norm((pere or {}).get('prenoms')).split()[:1]}|{norm((mere or {}).get('prenoms')).split()[:1]}|{norm((mere or {}).get('nom'))[:5]}"


def choisir(actes: list[dict], pr: dict) -> dict:
    """Trie les actes : retenus (cohérents entre eux), ou ambiguïté à arbitrer."""
    notes = []
    for a in actes:
        a["_score"], a["_detail"] = score(a, pr)
    bons = sorted([a for a in actes if a["_score"] >= SEUIL], key=lambda a: -a["_score"])
    avec_parents = [a for a in bons if any(parents_de(a, role_sujet(a, pr)))]
    # actes sans parents (ex. décès MatchID) : seulement s'ils sont seuls de leur type et bien rattachés
    par_type: dict[str, list] = {}
    for a in bons:
        if a not in avec_parents:
            par_type.setdefault(a["type"], []).append(a)
    sures = [l[0] for l in par_type.values() if len(l) == 1 and l[0]["_score"] >= SEUIL + 2]
    if len(sures) < len(par_type):
        notes.append("actes sans parents écartés (homonymes possibles ou rattachement faible)")
    groupes: dict[str, list[dict]] = {}
    for a in avec_parents:
        groupes.setdefault(_cle_parents(*parents_de(a, role_sujet(a, pr))), []).append(a)
    if len(groupes) > 1:
        tries = sorted(groupes.values(), key=lambda g: -max(x["_score"] for x in g))
        if max(x["_score"] for x in tries[0]) - max(x["_score"] for x in tries[1]) < ECART:
            return {"retenus": sures, "ambigus": [g[0] for g in tries], "notes": notes}
        notes.append(f"{len(groupes) - 1} groupe(s) de parents écarté(s) (score nettement inférieur)")
        avec_parents = tries[0]
    return {"retenus": avec_parents + sures, "ambigus": [], "notes": notes}


def _signature(acte: dict) -> str:
    return f"{acte['source']}|{acte['type']}|{acte.get('date')}|{acte.get('ref') or acte.get('url')}"


def _nouvelle_preuve(etat: el.Etat, acte: dict, confiance: str) -> str:
    pid = el.nouvel_id(etat.preuves, "PR")
    etat.preuves[pid] = {
        "id": pid, "type_acte": {"naissance": "naissance", "mariage": "mariage", "deces": "deces"}[acte["type"]],
        "date": acte.get("date"), "lieu": acte.get("lieu"), "depot": acte.get("depot") or acte["source"],
        "cote": acte.get("ref") or acte.get("collection"), "vue": None, "url": acte.get("url"),
        "extrait": acte.get("extrait") or "; ".join(f"{x['role']} : {x.get('prenoms')} {x.get('nom')}" for x in acte["personnes"]),
        "personnes_citees": [{"nom": f"{x.get('prenoms', '')} {x.get('nom', '')}".strip(), "role": x["role"],
                              "age": x.get("age")} for x in acte["personnes"]],
        "niveau": "B", "confiance": confiance, "consulte_le": aujourdhui(),
        "source_index": acte["source"], "moteur": "index",
    }
    return pid


def _creer_parent(etat: el.Etat, enfant: dict, mention: dict, sexe: str, preuve: str) -> str:
    nid = el.nouvel_id(etat.personnes, "P")
    sosa = (enfant["sosa"] * 2 + (1 if sexe == "F" else 0)) if enfant.get("sosa") else None
    etat.personnes[nid] = {
        "id": nid, "nom": mention.get("nom") or (enfant["nom"] if sexe == "M" else ""),
        "prenoms": mention.get("prenoms") or "", "sexe": sexe, "sosa": sosa,
        "generation": (enfant.get("generation") or 0) + 1, "branche": enfant.get("branche"),
        "statut": "prouve", "naissance": None, "bapteme": None, "deces": None,
        "metiers": [], "pere": None, "mere": None, "filiation_preuves": [],
        "notes": [f"créé par le moteur d'index depuis {preuve}" + (f" (âge cité : {mention['age']})" if mention.get("age") else "")],
    }
    return nid


def _poser_evenement(personne: dict, acte: dict, pr_id: str):
    cle = {"naissance": "naissance", "deces": "deces"}.get(acte["type"])
    if cle and not personne.get(cle):
        personne[cle] = {"date": acte.get("date"), "lieu": acte.get("lieu"), "preuves": [pr_id]}
    if acte.get("naissance_sujet") and not personne.get("naissance"):
        ns = acte["naissance_sujet"]
        personne["naissance"] = {"date": ns.get("date"), "lieu": ns.get("lieu"), "preuves": [pr_id]}


def integrer(depot: Depot, pid: str, actes: list[dict], rapport: dict) -> str:
    """Intègre les actes retenus pour `pid`. Renvoie le nouveau statut de la recherche."""
    etat = depot.etat
    personne = etat.personnes[pid]
    pr = profil(etat, pid)
    deja = depot.recherche(pid).setdefault("integres", [])
    actes = [a for a in actes if _signature(a) not in deja]
    deja += [_signature(a) for a in actes]
    concordants = {}
    for a in actes:
        role = role_sujet(a, pr)
        pere, mere = parents_de(a, role)
        cle = _cle_parents(pere, mere)
        concordants.setdefault(cle, []).append(a)
    for acte in actes:
        role = role_sujet(acte, pr)
        pere, mere = parents_de(acte, role)
        nb = len(concordants.get(_cle_parents(pere, mere), []))
        types = {x["type"] for x in concordants.get(_cle_parents(pere, mere), [])}
        confiance = "forte" if (pere or mere) and nb >= 2 and len(types) >= 2 else "moyenne"
        pr_id = _nouvelle_preuve(etat, acte, confiance)
        _poser_evenement(personne, acte, pr_id)
        lies = []
        for parent, champ, sexe in ((pere, "pere", "M"), (mere, "mere", "F")):
            if not parent:
                continue
            existant = personne.get(champ)
            if existant:
                ex = etat.personnes.get(existant, {})
                if meme_personne_nommee(ex, parent):
                    if pr_id not in personne["filiation_preuves"]:
                        personne["filiation_preuves"].append(pr_id)
                    lies.append(f"{champ} confirmé")
                else:
                    rapport["conflits"].append(f"{pid} {personne['prenoms']} {personne['nom']} : {champ} déjà "
                                               f"{ex.get('prenoms')} {ex.get('nom')}, l'index {acte['source']} dit "
                                               f"{parent.get('prenoms')} {parent.get('nom')} ({pr_id})")
                continue
            nid = _creer_parent(etat, personne, parent, sexe, pr_id)
            personne[champ] = nid
            if pr_id not in personne["filiation_preuves"]:
                personne["filiation_preuves"].append(pr_id)
            depot.recherche(nid)["notes"].append(f"parent de {pid}, trouvé par {acte['source']}")
            lies.append(f"{champ} {parent.get('prenoms')} {parent.get('nom')} → {nid}")
            rapport["nouvelles"].append(nid)
        # mariage : le conjoint de l'arbre gagne aussi ses parents
        if acte["type"] == "mariage" and pr.get("conjoint"):
            autre_role = "epouse" if role == "epoux" else "epoux"
            c_mention = personne_role(acte, autre_role)
            cpid = pr["conjoint"]["pid"]
            if c_mention and meme_personne_nommee(c_mention, pr["conjoint"]):
                conj = etat.personnes[cpid]
                cp, cm = parents_de(acte, autre_role)
                for parent, champ, sexe in ((cp, "pere", "M"), (cm, "mere", "F")):
                    if parent and not conj.get(champ):
                        nid = _creer_parent(etat, conj, parent, sexe, pr_id)
                        conj[champ] = nid
                        if pr_id not in conj["filiation_preuves"]:
                            conj["filiation_preuves"].append(pr_id)
                        depot.recherche(nid)["notes"].append(f"parent de {cpid}, trouvé par le mariage {pr_id}")
                        lies.append(f"{champ} du conjoint {parent.get('prenoms')} {parent.get('nom')} → {nid}")
                        rapport["nouvelles"].append(nid)
                if conj.get("pere") and conj.get("mere"):
                    depot.recherche(cpid)["statut"] = "trouve"
        rapport["liens"].append(f"{pid} {personne['prenoms']} {personne['nom']} — {acte['type']} {acte.get('date')} "
                                f"{acte.get('lieu')} [{acte['source']}, {confiance}] {pr_id}" + (f" : {', '.join(lies)}" if lies else ""))
    return "trouve" if personne.get("pere") and personne.get("mere") else "partiel"


# ================================================================= une personne

def chercher_personne(depot: Depot, pid: str, opts: dict, rapport: dict) -> str:
    etat = depot.etat
    rec = depot.recherche(pid)
    rec["essais"] += 1
    rec["maj_le"] = aujourdhui()
    pr = profil(etat, pid)
    ajouter_indice_piste(pr)
    cache = depot.cache(pid)
    actes, essayees = [], []

    def lancer(nom: str, fonction):
        etat_src = rec["sources"].get(nom, {})
        if nom in cache and etat_src.get("statut") in ("ok", "vide"):
            return cache[nom]["actes"]
        try:
            res = fonction(pr)
        except SourceIndisponible as e:
            rec["sources"][nom] = {"statut": "erreur", "le": aujourdhui(), "detail": str(e)}
            rapport["pannes"].add(nom)
            return None
        rec["sources"][nom] = {"statut": "ok" if res else "vide", "le": aujourdhui(), "actes": len(res)}
        cache[nom] = {"le": aujourdhui(), "actes": res}
        depot.ecrire_cache(pid, cache)
        return res

    for nom, applicable, fonction in SOURCES_SCRIPT:
        if not applicable(pr) or nom in rapport["pannes"] or nom in opts.get("sans", ()):
            continue
        res = lancer(nom, fonction)
        essayees.append(nom)
        if res:
            actes += res
            # MatchID précise la naissance : le profil s'affine avant les autres sources
            for a in res:
                if a.get("naissance_sujet") and score(a, pr)[0] >= SEUIL and not pr["annee"]:
                    pr["annee"] = pr["annee_min"] = pr["annee_max"] = annee(a["naissance_sujet"]["date"])
                    pr["lieux"] = sorted(set(pr["lieux"]) | mots_lieu(a["naissance_sujet"]["lieu"]))
                    pr["lieu"] = pr["lieu"] or a["naissance_sujet"]["lieu"]

    tri = choisir(actes, pr)
    a_des_parents = any(any(parents_de(a, role_sujet(a, pr))) for a in tri["retenus"])

    # éclaireur Chrome : seulement si les index par script n'ont pas donné les parents
    if not a_des_parents and opts.get("chrome") and "eclaireur" not in rapport["pannes"] \
            and rec["sources"].get("eclaireur", {}).get("statut") not in ("ok", "vide") \
            and rapport["cout_usd"] < opts["budget"]:
        sortie, mesures = cc.eclaireur(pr, depot.couts, budget_usd=min(0.8, opts["budget"] - rapport["cout_usd"]))
        rapport["cout_usd"] += mesures["cout_usd"]
        rapport["appels"] += 1
        essayees.append("eclaireur")
        if mesures["erreur"] or sortie is None:
            rec["sources"]["eclaireur"] = {"statut": "erreur", "le": aujourdhui(), "detail": str(mesures["erreur"])[:200]}
            rapport["pannes"].add("eclaireur")
        else:
            res = [dict(a, annee=annee(a.get("date")), ref=a.get("url") or a.get("collection"),
                        depot={"familysearch": "FamilySearch (index)", "geneanet": "Geneanet (relevé)"}.get(a["source"], a["source"]))
                   for a in sortie.get("actes", [])]
            statut = {"ok": "ok", "rien": "vide"}.get(sortie.get("statut"), "erreur")
            rec["sources"]["eclaireur"] = {"statut": statut if res or statut != "ok" else "vide", "le": aujourdhui(),
                                           "actes": len(res), "detail": sortie.get("note", "")[:200]}
            if sortie.get("statut") in ("connexion_requise", "bloque"):
                rapport["besoins"].add(f"éclaireur : {sortie.get('statut')} — {sortie.get('note', '')[:150]}")
            cache["eclaireur"] = {"le": aujourdhui(), "actes": res}
            depot.ecrire_cache(pid, cache)
            actes += res
            tri = choisir(actes, pr)

    if tri["ambigus"]:
        if opts.get("arbitrage") and rapport["cout_usd"] < opts["budget"]:
            choix, raison, mesures = cc.arbitrer(pr, tri["ambigus"], depot.couts)
            rapport["cout_usd"] += mesures["cout_usd"]
            rapport["appels"] += 1
            if choix is not None:
                rec["notes"].append(f"homonymes tranchés par arbitrage : {raison}")
                tri["retenus"] = [tri["ambigus"][choix]] + tri["retenus"]
                tri["ambigus"] = []
        if tri["ambigus"]:
            rec["statut"] = "pause_homonymes"
            rec["notes"].append("homonymes : " + " | ".join(f"{a['source']} {a.get('date')} {a.get('lieu')}" for a in tri["ambigus"][:4]))
            rapport["pauses"].append(f"{pid} {pr['prenoms']} {pr['nom']} : homonymes non départagés")
            return rec["statut"]

    statut = integrer(depot, pid, tri["retenus"], rapport) if tri["retenus"] else "rien"
    if statut == "trouve":
        rec["statut"] = "trouve"
    elif any(rec["sources"].get(s, {}).get("statut") == "erreur" for s in essayees):
        rec["statut"] = "a_reessayer"
    elif not opts.get("chrome") and "eclaireur" not in rec["sources"]:
        # FamilySearch/Geneanet pas encore essayés : la personne reste en file pour une passe avec --chrome
        rec["statut"] = "attente_chrome"
    else:
        rec["statut"] = "pause_sans_index"
        manque = "les deux parents" if statut == "rien" else "un parent"
        rec["notes"].append(f"{aujourdhui()} : {manque} introuvable(s) dans les index ({', '.join(essayees) or 'aucun index applicable'})")
        rapport["pauses"].append(f"{pid} {pr['prenoms']} {pr['nom']} : {manque} absent(s) des index ({', '.join(essayees) or 'aucun'})")
    return rec["statut"]


# ================================================================= file et passe

def file(depot: Depot, opts: dict) -> list[str]:
    statuts = set(STATUTS_ACTIFS)
    if opts.get("chrome"):
        statuts.add("attente_chrome")
    if opts.get("reprendre_pauses"):
        statuts |= {"pause_sans_index", "pause_homonymes"}
    candidats = []
    for pid in a_chercher(depot.etat.personnes):
        rec = depot.recherches.get(pid)
        if rec and rec["statut"] not in statuts:
            continue
        p = depot.etat.personnes[pid]
        candidats.append((rec["essais"] if rec else 0, p.get("generation") or 0, p.get("branche") or "", pid))
    candidats.sort()
    # branches alternées à génération et essais égaux
    ordre, vues = [], {}
    for essais, gen, branche, pid in candidats:
        vues[branche] = vues.get(branche, 0) + 1
    par_cle: dict[tuple, list] = {}
    for essais, gen, branche, pid in candidats:
        par_cle.setdefault((essais, gen), []).append((branche, pid))
    for cle in sorted(par_cle):
        groupes: dict[str, list] = {}
        for branche, pid in par_cle[cle]:
            groupes.setdefault(branche, []).append(pid)
        listes = list(groupes.values())
        while any(listes):
            for l in listes:
                if l:
                    ordre.append(l.pop(0))
    if opts.get("seulement"):
        ordre = [p for p in opts["seulement"] if p in depot.etat.personnes]
    return ordre


def nouveau_rapport() -> dict:
    return {"liens": [], "nouvelles": [], "pauses": [], "conflits": [], "pannes": set(), "besoins": set(),
            "cout_usd": 0.0, "appels": 0, "traitees": 0}


def passe(racine: Path, opts: dict) -> dict:
    depot = Depot(racine)
    rapport = nouveau_rapport()
    if opts.get("a_blanc"):
        rapport["plan"] = []
        for pid in file(depot, opts)[: opts["personnes"]]:
            pr = profil(depot.etat, pid)
            ajouter_indice_piste(pr)
            srcs = [n for n, app, _ in SOURCES_SCRIPT if app(pr)] + (["eclaireur"] if opts.get("chrome") else [])
            ne = pr["annee"] or f"{pr['annee_min']}-{pr['annee_max']}"
            lieu = ", " + pr["lieu"] if pr["lieu"] else ""
            gen = depot.etat.personnes[pid].get("generation")
            rapport["plan"].append(f"{pid} {pr['prenoms']} {pr['nom']} (G{gen}, {'/'.join(pr['pays'])}, né {ne}{lieu})"
                                   f" → {', '.join(srcs) or 'aucune source'}")
        return rapport
    traitees = 0
    while traitees < opts["personnes"] and rapport["cout_usd"] < opts["budget"]:
        candidats = [p for p in file(depot, opts) if p not in rapport.get("_faits", set())]
        if not candidats:
            break
        pid = candidats[0]
        rapport.setdefault("_faits", set()).add(pid)
        chercher_personne(depot, pid, opts, rapport)
        depot.sauver()
        traitees += 1
        rapport["traitees"] = traitees
        if opts.get("seulement") and traitees >= len(opts["seulement"]):
            break
    try:
        import export_gedcom
        export_gedcom.ecrire(depot.racine)
    except Exception as e:  # le GEDCOM se régénère à la passe suivante
        rapport["besoins"].add(f"export GEDCOM en échec : {e}")
    ecrire_rapport(depot, rapport)
    return rapport


def ecrire_rapport(depot: Depot, r: dict):
    stat: dict[str, int] = {}
    for pid in a_chercher(depot.etat.personnes):
        s = depot.recherches.get(pid, {}).get("statut", "a_chercher")
        stat[s] = stat.get(s, 0) + 1
    gmax = max((p.get("generation") or 0) for p in depot.etat.personnes.values())
    L = [f"# Rapport de recherche — {aujourdhui()}", "",
         f"Personnes traitées : {r['traitees']} · liens ajoutés : {len(r['liens'])} · personnes nouvelles : {len(r['nouvelles'])}"
         f" · coût Claude : {r['cout_usd']:.2f} $ ({r['appels']} appel(s))",
         f"Arbre : {len(depot.etat.personnes)} personnes, génération max {gmax}. File : "
         + ", ".join(f"{k}={v}" for k, v in sorted(stat.items())), ""]
    for titre, cle in (("Liens trouvés", "liens"), ("Conflits (à trancher par Clément)", "conflits"),
                       ("Mis en pause", "pauses")):
        L.append(f"## {titre}")
        L += [f"- {x}" for x in r[cle]] or ["- (aucun)"]
        L.append("")
    L.append("## À faire par Clément")
    besoins = sorted(r["besoins"]) + [f"source en panne pendant la passe : {s} (réessayée à la prochaine)" for s in sorted(r["pannes"])]
    L += [f"- {x}" for x in besoins] or ["- (rien)"]
    L += ["", "## Toutes les personnes en pause", ""]
    for pid, rec in sorted(depot.recherches.items()):
        if rec["statut"].startswith("pause") and pid in depot.etat.personnes:
            p = depot.etat.personnes[pid]
            L.append(f"- {pid} {p.get('prenoms')} {p.get('nom')} ({rec['statut']}) — {(rec['notes'] or [''])[-1]}")
    chemin = depot.racine / "rapports" / "recherche.md"
    chemin.parent.mkdir(parents=True, exist_ok=True)
    chemin.write_text("\n".join(L) + "\n", encoding="utf-8")


def resume_court(r: dict) -> list[str]:
    if "plan" in r:
        return ["Plan (à blanc, rien n'est interrogé) :"] + [f"  {x}" for x in r["plan"]]
    out = [f"{r['traitees']} personne(s) traitée(s), {len(r['liens'])} lien(s), {len(r['nouvelles'])} personne(s) nouvelle(s), "
           f"{len(r['pauses'])} pause(s), {len(r['conflits'])} conflit(s), coût Claude {r['cout_usd']:.2f} $"]
    out += [f"  + {x}" for x in r["liens"][:8]]
    if r["pannes"] or r["besoins"]:
        out.append("  ! " + " ; ".join(sorted(r["pannes"]) + sorted(r["besoins"]))[:300])
    out.append("Détail : rapports/recherche.md")
    return out
