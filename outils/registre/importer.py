"""Création du registre à partir d'un export GEDCOM MyHeritage + reprise de l'ancien projet (etat/).

- ne garde que les ascendants directs de la personne racine (sosa 1) ;
- données MyHeritage → statut « a_verifier » ; preuves de l'ancien projet → « verifie » (image vue) ou « releve » ;
- les textes de relevés que MyHeritage a exportés sont gardés comme « indices » ;
- relancé sur un registre existant : n'efface jamais une source ni un statut vérifié, complète seulement.
"""
from __future__ import annotations

import re
from pathlib import Path

from registre import base as B
from registre import gedcom as G
from registre import lieux as L

TAGS_EVENEMENTS = {"BIRT": "naissance", "CHR": "bapteme", "BAPM": "bapteme", "DEAT": "deces", "BURI": "inhumation"}
TYPE_INDICE = [("naiss", "naissance"), ("bapt", "bapteme"), ("mariage", "mariage"), ("marriage", "mariage"),
               ("deces", "deces"), ("décès", "deces"), ("sepult", "inhumation"), ("sépult", "inhumation"),
               ("milit", "militaire"), ("matricul", "militaire"), ("recensement", "recensement"),
               ("journa", "presse"), ("avis", "presse"), ("naturalis", "autre"), ("arbre", "arbre"), ("web site", "arbre")]


def _nom(indi: G.Noeud) -> tuple[str, str]:
    n = indi.premier("NAME")
    if not n:
        return "", ""
    prenoms = n.val("GIVN")
    nom = n.val("SURN")
    if prenoms is None or nom is None:
        m = re.match(r"([^/]*)/([^/]*)/?", n.valeur)
        if m:
            prenoms, nom = prenoms or m.group(1).strip(), nom or m.group(2).strip()
    return (nom or "").strip(), (prenoms or "").strip()


def trouver_racine(recs: dict, nom_complet: str) -> str:
    voulu = L.norm(nom_complet)
    for x, r in recs.items():
        if r.tag == "INDI":
            nom, prenoms = _nom(r)
            if L.norm(f"{prenoms} {nom}") == voulu:
                return x
    raise SystemExit(f"personne racine introuvable dans le GEDCOM : {nom_complet}")


def ascendants(recs: dict, racine: str) -> dict[int, str]:
    """{sosa: xref INDI}. En cas d'implexe, la personne garde son plus petit sosa (les autres sont notés)."""
    sosas, file = {1: racine}, [(1, racine)]
    while file:
        s, x = file.pop(0)
        famc = recs[x].premier("FAMC")
        if not famc:
            continue
        fam = recs.get(famc.valeur.strip("@"))
        if not fam:
            continue
        for tag, k in (("HUSB", 2 * s), ("WIFE", 2 * s + 1)):
            p = fam.premier(tag)
            if p and p.valeur.strip("@") in recs:
                sosas[k] = p.valeur.strip("@")
                file.append((k, sosas[k]))
    return sosas


def _evenement(n: G.Noeud | None) -> dict:
    ev = B.evenement_vide()
    if n:
        ev["date"] = n.val("DATE")
        ev["lieu_texte"] = n.val("PLAC")
        if n.val("AGE"):
            ev["age"] = n.val("AGE")
    return ev


def _type_indice(titre: str) -> str:
    t = titre.lower()
    return next((v for k, v in TYPE_INDICE if k in t), "autre")


def _indices(indi: G.Noeud, recs: dict) -> list[dict]:
    out = []
    for c in indi.tous("SOUR"):
        src = recs.get(c.valeur.strip("@"))
        titre = (src.val("TITL") if src else None) or c.valeur
        typ = _type_indice(titre)
        if typ == "arbre":
            continue  # arbres d'autres membres : pas des documents
        data = c.premier("DATA")
        texte = G.texte_propre(data.val("TEXT") if data else None)
        url = c.val("PAGE")
        out.append({"collection": titre, "type_probable": typ, "texte": texte or None,
                    "url": url if url and url.startswith("http") else None, "origine": "MyHeritage"})
    return out


def fiche_depuis_gedcom(sosa: int, x: str, recs: dict, sosa_de: dict[str, int]) -> dict:
    indi = recs[x]
    nom, prenoms = _nom(indi)
    f = {"sosa": sosa, "generation": B.generation(sosa), "nom": nom, "prenoms": prenoms,
         "sexe": indi.val("SEX"), "pere": None, "mere": None}
    for ev in B.EVENEMENTS:
        f[ev] = None
    f["naissance"], f["deces"] = B.evenement_vide(), B.evenement_vide()
    for tag, ev in TAGS_EVENEMENTS.items():
        n = indi.premier(tag)
        if n and (n.val("DATE") or n.val("PLAC")) and not (f.get(ev) or {}).get("date"):
            f[ev] = _evenement(n)
    for e in indi.tous("EVEN"):
        if "milit" in (e.val("TYPE") or "").lower():
            f["militaire"] = _evenement(e)
    f["metiers"] = [o.valeur.strip() for o in indi.tous("OCCU") if o.valeur.strip()]
    f["residences"] = [{"date": r.val("DATE"), "adresse": r.val("ADDR") or r.val("PLAC")} for r in indi.tous("RESI")]
    f["indices"] = _indices(indi, recs)
    f["autres_sources"] = []
    f["notes"] = []
    f["origine"] = {"myheritage": x}
    # mariage du couple (2n, 2n+1) : rangé chez le mari, la femme renvoie vers lui
    for fams in indi.tous("FAMS"):
        fam = recs.get(fams.valeur.strip("@"))
        if not fam:
            continue
        conj_tag = "WIFE" if indi.val("SEX") == "M" else "HUSB"
        conj = fam.premier(conj_tag)
        cs = sosa_de.get(conj.valeur.strip("@")) if conj else None
        if cs is None or {sosa, cs} != {sosa - sosa % 2, sosa - sosa % 2 + 1}:
            continue
        if sosa % 2 == 0:
            m = fam.premier("MARR")
            f["mariage"] = _evenement(m)
            f["mariage"]["conjoint"] = cs
        else:
            f["mariage"] = {"voir": cs}
    return f


SOURCES_REJETEES = {"matchid"}  # Clément : MatchID ne sert pas (et a donné un homonyme pour le sosa 70)


def _source_ancienne(pr: dict) -> dict:
    verif = pr.get("verification") or {}
    typ = {"naissance": "acte", "bapteme": "acte", "mariage": "acte", "deces": "acte", "recensement": "recensement",
           "matricule": "matricule", "presse": "presse"}.get(pr.get("type_acte"), "autre")
    if pr.get("niveau") == "B":
        typ = "releve" if typ == "acte" else typ
    return {"type": typ, "type_acte": pr.get("type_acte"), "date": pr.get("date"), "lieu_texte": pr.get("lieu"),
            "depot": pr.get("depot"), "cote": pr.get("cote"), "vue": pr.get("vue"), "url": pr.get("url"),
            "transcription": pr.get("extrait"), "personnes_citees": pr.get("personnes_citees") or [],
            "niveau": pr.get("niveau"), "consulte_le": pr.get("consulte_le"),
            "origine": f"ancien projet {pr.get('id')}" + (f", vérification : {verif.get('verdict')}" if verif.get("verdict") else "")}


def _ajouter_source(ev: dict, src: dict):
    if not any(s.get("origine", "").split(",")[0] == src["origine"].split(",")[0] for s in ev["sources"]):
        ev["sources"].append(src)


def reprendre_ancien(fiches: dict[int, dict], racine: Path, rapport: dict):
    """Rattache les personnes et preuves de l'ancien projet (etat/personnes.json, preuves.json) par sosa."""
    dossier = racine / "etat" if (racine / "etat" / "personnes.json").exists() else racine / "archives" / "ancien-systeme" / "etat"
    pers = B.lire_json(dossier / "personnes.json", {})
    preuves = B.lire_json(dossier / "preuves.json", {})
    par_sosa = {p["sosa"]: p for p in pers.values() if p.get("sosa")}
    # personnes créées sans sosa mais rattachées par pere/mere : on calcule leur sosa
    changement = True
    while changement:
        changement = False
        for p in pers.values():
            if not p.get("sosa"):
                continue
            for champ, dec in (("pere", 0), ("mere", 1)):
                q = pers.get(p.get(champ) or "")
                if q and not q.get("sosa"):
                    q["sosa"] = 2 * p["sosa"] + dec
                    par_sosa[q["sosa"]] = q
                    changement = True
    for sosa, p in sorted(par_sosa.items()):
        f = fiches.get(sosa)
        if f is None:
            f = {"sosa": sosa, "generation": B.generation(sosa), "nom": p.get("nom", ""), "prenoms": p.get("prenoms", ""),
                 "sexe": p.get("sexe"), "pere": None, "mere": None, "naissance": B.evenement_vide(), "bapteme": None,
                 "mariage": None, "deces": B.evenement_vide(), "inhumation": None, "militaire": None,
                 "metiers": [], "residences": [], "indices": [], "autres_sources": [], "notes": [],
                 "origine": {}}
            fiches[sosa] = f
            rapport["ajoutes_ancien"].append(f"{sosa} {p.get('prenoms')} {p.get('nom')}")
        elif L.norm(f["nom"])[:4] != L.norm(p.get("nom"))[:4] and p.get("nom"):
            rapport["divergences"].append(f"sosa {sosa} : nom MyHeritage « {f['prenoms']} {f['nom']} », "
                                          f"ancien projet « {p.get('prenoms')} {p.get('nom')} »")
        f["origine"]["ancien_projet"] = p["id"]
        f["metiers"] = sorted(set(f.get("metiers", [])) | set(p.get("metiers") or []))
        for ev in ("naissance", "deces"):
            old = p.get(ev) or {}
            if not old:
                continue
            e = f.get(ev) or B.evenement_vide()
            f[ev] = e
            bonnes = [x for x in old.get("preuves", []) if preuves.get(x, {}).get("source_index") not in SOURCES_REJETEES]
            if old.get("preuves") and not bonnes:
                continue
            approx = bool(re.match(r"\s*(ABT|BET|BEF|AFT|EST|CAL|vers|entre)", old.get("date") or "", re.I))
            an_old, an_mh = re.search(r"\d{4}", old.get("date") or ""), re.search(r"\d{4}", e.get("date") or "")
            if approx and e.get("date"):
                # l'ancien projet n'avait qu'une date approchée (âge cité) : on garde la date précise de MyHeritage
                for pid in bonnes:
                    src = _source_ancienne(preuves[pid])
                    src["note"] = f"cite la personne ({ev} {old.get('date')})"
                    if not any(s["origine"] == src["origine"] for s in f["autres_sources"]):
                        f["autres_sources"].append(src)
                continue
            if an_old and an_mh and an_old.group() != an_mh.group():
                rapport["divergences"].append(f"sosa {sosa} {f['prenoms']} {f['nom']} : {ev} {old.get('date')} (acte) "
                                              f"≠ {e.get('date')} (MyHeritage) — l'acte est retenu")
                f["notes"].append(f"MyHeritage donnait {ev} {e.get('date')} {e.get('lieu_texte') or ''}".strip())
            if bonnes or not e.get("date"):
                e["date"] = old.get("date") or e.get("date")
                e["lieu_texte"] = old.get("lieu") or e.get("lieu_texte")
            for pid in old.get("preuves", []):
                if pid in preuves and preuves[pid].get("source_index") not in SOURCES_REJETEES:
                    _ajouter_source(e, _source_ancienne(preuves[pid]))
        for pid in p.get("filiation_preuves", []):
            pr = preuves.get(pid)
            if not pr or pr.get("source_index") in SOURCES_REJETEES:
                continue
            src = _source_ancienne(pr)
            ev = {"naissance": "naissance", "bapteme": "naissance", "mariage": "mariage", "deces": "deces",
                  "matricule": "militaire"}.get(pr.get("type_acte"))
            if ev == "mariage":
                # mariage antérieur à la naissance (+14 ans) : c'est celui des parents, rangé chez le père (2N)
                an_n = re.search(r"\d{4}", (f.get("naissance") or {}).get("date") or "")
                an_m = re.search(r"\d{4}", pr.get("date") or "")
                if an_n and an_m and int(an_m.group()) < int(an_n.group()) + 14 and fiches.get(2 * sosa):
                    pere = fiches[2 * sosa]
                    if not isinstance(pere.get("mariage"), dict) or "voir" in pere["mariage"]:
                        pere["mariage"] = B.evenement_vide()
                        if 2 * sosa + 1 in fiches:
                            pere["mariage"]["conjoint"] = 2 * sosa + 1
                    if not pere["mariage"].get("date"):
                        pere["mariage"]["date"], pere["mariage"]["lieu_texte"] = pr.get("date"), pr.get("lieu")
                    _ajouter_source(pere["mariage"], src)
                    continue
                # le mariage de la personne ; pour une femme, il est rangé chez son mari (sosa pair)
                cible, m = f, f.get("mariage")
                if isinstance(m, dict) and m.get("voir") and fiches.get(m["voir"]):
                    cible = fiches[m["voir"]]
                if not isinstance(cible.get("mariage"), dict) or "voir" in cible["mariage"]:
                    cible["mariage"] = B.evenement_vide()
                    if cible["sosa"] % 2 == 0 and cible["sosa"] + 1 in fiches:
                        cible["mariage"]["conjoint"] = cible["sosa"] + 1
                if not cible["mariage"].get("date"):
                    cible["mariage"]["date"], cible["mariage"]["lieu_texte"] = pr.get("date"), pr.get("lieu")
                _ajouter_source(cible["mariage"], src)
            elif ev:
                e = f.get(ev) or B.evenement_vide()
                f[ev] = e
                if not e.get("date"):
                    e["date"], e["lieu_texte"] = pr.get("date"), pr.get("lieu")
                _ajouter_source(e, src)
            else:
                if not any(s["origine"] == src["origine"] for s in f["autres_sources"]):
                    f["autres_sources"].append(src)
        for n in p.get("notes") or []:
            if n not in f["notes"]:
                f["notes"].append(n)


def retirer_myheritage(f: dict, quoi) -> list[str]:
    """Retire les données MyHeritage non sourcées (« tout » ou une liste d'événements) ; elles vont en note."""
    evs = B.EVENEMENTS if quoi == "tout" else quoi
    faits = []
    for ev in evs:
        e = f.get(ev)
        if not isinstance(e, dict) or "voir" in e or e.get("sources"):
            continue
        if e.get("date") or e.get("lieu_texte"):
            note = f"MyHeritage (non fiable) donnait {ev} : {e.get('date') or '?'}, {e.get('lieu_texte') or '?'}"
            if note not in f["notes"]:
                f["notes"].append(note)
            faits.append(ev)
        conj = e.get("conjoint")
        f[ev] = B.evenement_vide() if ev in ("naissance", "deces", "mariage") else None
        if conj and ev == "mariage":
            f[ev]["conjoint"] = conj
    if quoi == "tout" and f.get("metiers"):
        f["notes"].append("MyHeritage (non fiable) donnait métiers : " + ", ".join(f["metiers"]))
        f["metiers"] = []
    return faits


def fusionner(existante: dict, nouvelle: dict) -> dict:
    """Garde tout ce qui est vérifié dans `existante` ; complète avec `nouvelle` (MyHeritage)."""
    for ev in B.EVENEMENTS:
        a, b = existante.get(ev), nouvelle.get(ev)
        if not isinstance(b, dict) or "voir" in (b or {}):
            existante.setdefault(ev, b)
            continue
        if not isinstance(a, dict) or "voir" in a:
            existante[ev] = b
            continue
        if a.get("sources"):
            continue
        for k in ("date", "lieu_texte"):
            a[k] = a.get(k) or b.get(k)
    vus = {(i["collection"], i.get("texte")) for i in existante.get("indices", [])}
    existante.setdefault("indices", []).extend(i for i in nouvelle.get("indices", []) if (i["collection"], i.get("texte")) not in vus)
    existante.setdefault("origine", {}).update(nouvelle.get("origine", {}))
    return existante


def importer(gedcom: Path, racine_nom: str = "Clément Dupin", reg: B.Registre | None = None, neuf: bool = False) -> dict:
    """neuf=True : réécrit les fiches sans reprendre l'existant (à n'utiliser qu'avant tout travail sur le registre)."""
    reg = reg or B.Registre()
    recs = G.lire(gedcom)
    rx = trouver_racine(recs, racine_nom)
    sosas = ascendants(recs, rx)
    sosa_de = {}
    for s, x in sorted(sosas.items()):
        sosa_de.setdefault(x, s)
    rapport = {"divergences": [], "ajoutes_ancien": [], "implexes": [], "lieux": []}
    fiches: dict[int, dict] = {}
    coupes = reg.elagage.get("branches_coupees", {})
    sans_mh = {int(k): v for k, v in reg.elagage.get("sans_myheritage", {}).items()}
    for s in [s for s in sosas if B.au_dessus(s, coupes)]:
        del sosas[s]
    for s, x in sorted(sosas.items()):
        if sosa_de[x] != s:
            rapport["implexes"].append(f"sosa {s} = sosa {sosa_de[x]}")
            continue
        fiches[s] = fiche_depuis_gedcom(s, x, recs, sosa_de)
        if s in sans_mh:
            retirer_myheritage(fiches[s], sans_mh[s])
    reprendre_ancien(fiches, reg.racine, rapport)
    # lieux : tous les libellés, regroupés
    textes = []
    for f in fiches.values():
        for ev in B.EVENEMENTS:
            e = f.get(ev)
            if isinstance(e, dict) and e.get("lieu_texte"):
                textes.append(e["lieu_texte"])
            for s in (e or {}).get("sources", []) if isinstance(e, dict) else []:
                if s.get("lieu_texte"):
                    textes.append(s["lieu_texte"])
    lieux, corr, remarques = L.construire(textes, reg.alias)
    anciens = {} if neuf else reg.lieux
    for ident, l in lieux.items():
        if ident in anciens:
            l["variantes"] = sorted(set(l["variantes"]) | set(anciens[ident]["variantes"]))
    reg.lieux = {**anciens, **lieux}
    rapport["lieux"] = remarques
    for f in fiches.values():
        for ev in B.EVENEMENTS:
            e = f.get(ev)
            if isinstance(e, dict) and "voir" not in e:
                e["lieu"] = corr.get(e.get("lieu_texte")) if e.get("lieu_texte") else None
    # liens parents (sosa) et sauvegarde
    for s, f in fiches.items():
        f["pere"] = 2 * s if 2 * s in fiches else None
        f["mere"] = 2 * s + 1 if 2 * s + 1 in fiches else None
        ex = None if neuf else reg.fiche(s)
        reg.sauver_fiche(fusionner(ex, f) if ex else f)
    reg.sauver_lieux()
    rapport["nb"] = len(fiches)
    lignes = ["# À trancher par Clément", "", "Écarts entre MyHeritage et les actes déjà vus par l'ancien projet, lieux non reconnus.",
              "Une fois tranché : corriger avec `python3 outils/arbre.py maj` (ou dans MyHeritage avant un nouvel import), "
              "et pour un lieu, ajouter une ligne dans registre/lieux_alias.json.", ""]
    lignes += [f"- {x}" for x in rapport["divergences"] + rapport["lieux"] + rapport["implexes"]] or ["- (rien)"]
    (reg.dossier / "a_trancher.md").write_text("\n".join(lignes) + "\n", encoding="utf-8")
    return rapport
