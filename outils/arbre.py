#!/usr/bin/env python3
"""Outil du registre de l'arbre (sans IA). Le registre (registre/) est la référence.

  python3 outils/arbre.py stats                         état général
  python3 outils/arbre.py fiche 32                      fiche lisible d'un ancêtre (sosa)
  python3 outils/arbre.py manques [--gen-max 6] [--dep 51] [--evenement naissance] [--limite 30]
                                                        actes à trouver, les plus faciles d'abord
  python3 outils/arbre.py maj modif.json                applique une modification (format : registre/REGLES.md)
  python3 outils/arbre.py lieux [--a-revoir]            lieux normalisés et leurs variantes
  python3 outils/arbre.py vue --ouvrir [--carte]        ouvre l'arbre (éventail, arbre entier, croisements) ou la carte animée, mis à jour après chaque maj
  python3 outils/arbre.py site                          version à partager dans site/, sans données privées (mise en ligne : npx wrangler deploy)
  python3 outils/arbre.py croisement 306 310 --raison "…" [--statut probable] [--retirer]
                                                        deux sosas sont la même personne (branches qui se croisent)
  python3 outils/arbre.py blocage 105 naissance --raison hors_ligne --detail "…" [--action "…"] [--toi]
                                                        note pourquoi un acte est bloqué (vue Blocages) ; --zone 62 pour un site entier,
                                                        --retirer pour effacer, sans argument : résumé
  python3 outils/arbre.py gedcom                        régénère arbre/arbre.ged depuis le registre
  python3 outils/arbre.py elaguer 10 --raison "…" [--sans-myheritage tout|naissance,deces]
                                                        coupe la branche au-dessus d'un ancêtre
  python3 outils/arbre.py importer FICHIER.ged          (ré)importe un export MyHeritage sans rien perdre
  python3 outils/arbre.py excel [--appliquer]           pistes de l'arbre Excel de Laurent (ascendants, en rose) ; aperçu par défaut
"""
from __future__ import annotations

import argparse
import signal
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from registre import base as B  # noqa: E402
from registre import lieux as L  # noqa: E402

NOMS_EV = {"naissance": "Naissance", "bapteme": "Baptême", "mariage": "Mariage", "deces": "Décès",
           "inhumation": "Inhumation", "militaire": "Militaire"}
STATUT_TXT = {"famille": "source familiale (papier manquant)", "verifie": "vérifié (acte vu)", "releve": "relevé d'index", "arbre": "d'après un arbre tiers (non prouvé)", "a_verifier": "à vérifier (MyHeritage)",
              "manquant": "manquant"}


def nom(f: dict | None) -> str:
    return f"{f.get('prenoms', '')} {f.get('nom', '')}".strip() if f else "?"


def ev_mariage(reg: B.Registre, f: dict) -> tuple[dict | None, int | None]:
    """(événement mariage, sosa du conjoint) — rangé chez le mari."""
    m = f.get("mariage")
    if isinstance(m, dict) and m.get("voir"):
        mari = reg.fiche(m["voir"])
        return ((mari or {}).get("mariage"), m["voir"])
    return (m, (m or {}).get("conjoint") if isinstance(m, dict) else None)


def site(reg: B.Registre, lieu: str | None) -> str:
    s = reg.site_archives(lieu)
    return f"{s['nom']} {s['url']}" if s else ""


def ligne_source(s: dict) -> str:
    bouts = [s.get("depot"), s.get("cote"), f"vue {s['vue']}" if s.get("vue") else None, s.get("url")]
    t = ", ".join(str(b) for b in bouts if b)
    return f"[{s.get('niveau') or '?'}] {s.get('type_acte') or s.get('type')} : {t}"


def afficher_fiche(reg: B.Registre, sosa: int) -> list[str]:
    f = reg.fiche(sosa)
    if not f:
        return [f"aucune fiche pour le sosa {sosa}"]
    out = [f"Sosa {sosa} — {nom(f)} ({f.get('sexe') or '?'}), génération {f['generation']}"]
    p, m = reg.fiche(2 * sosa), reg.fiche(2 * sosa + 1)
    out.append(f"Père : {2 * sosa} {nom(p) if p else '(inconnu)'} | Mère : {2 * sosa + 1} {nom(m) if m else '(inconnue)'}")
    for ev in B.EVENEMENTS:
        if ev == "mariage":
            e, conj = ev_mariage(reg, f)
        else:
            e, conj = f.get(ev), None
        if not isinstance(e, dict):
            if ev in ("naissance", "mariage", "deces"):
                out.append(f"{NOMS_EV[ev]} : — manquant")
            continue
        lieu = L.libelle(reg.lieu(e.get("lieu"))) if e.get("lieu") else (e.get("lieu_texte") or "lieu ?")
        avec = f" avec {conj} {nom(reg.fiche(conj))}" if conj else ""
        out.append(f"{NOMS_EV[ev]} : {e.get('date') or 'date ?'}, {lieu}{avec} — {STATUT_TXT.get(e.get('statut'), e.get('statut'))}"
                   + (f"   [archives : {site(reg, e.get('lieu'))}]" if e.get("statut") in ("a_verifier", "manquant") and site(reg, e.get("lieu")) else ""))
        ok = B.TYPES_COMPATIBLES.get(ev, set())
        for s in e.get("sources", []):
            mention = "" if (s.get("type_acte") or ev) in ok else "  (mention dans un autre acte)"
            out.append(f"    {ligne_source(s)}{mention}")
    if f.get("metiers"):
        out.append("Métiers : " + ", ".join(f["metiers"]))
    for s in f.get("autres_sources", []):
        out.append(f"Autre source : {ligne_source(s)}" + (f" ({s['note']})" if s.get("note") else ""))
    p1 = L.norm((f.get("prenoms") or "").split()[0] if f.get("prenoms") else "")
    indices = sorted(f.get("indices", []), key=lambda i: p1 not in L.norm(i.get("texte") or "")[:80])
    for i in indices[:6]:
        out.append(f"Indice MyHeritage [{i['type_probable']}] {i['collection']} : {(i.get('texte') or '')[:220]}")
    if len(indices) > 6:
        out.append(f"(+{len(indices) - 6} autres indices MyHeritage dans la fiche JSON)")
    for n in f.get("notes", []):
        out.append(f"Note : {n}")
    return out


def manques(reg: B.Registre, gen_max: int | None, dep: str | None, evenement: str | None, limite: int,
            jusqua: int = 1925, tous_pays: bool = False) -> list[str]:
    """Actes à trouver. Par défaut, ignore les actes postérieurs à `jusqua` (rarement en ligne)."""
    lignes, compte, recents = [], {}, 0
    for sosa, f in sorted(reg.fiches().items()):
        if gen_max is not None and f["generation"] > gen_max:
            continue
        for ev in ("naissance", "mariage", "deces", "militaire"):
            if evenement and ev != evenement:
                continue
            if ev == "mariage":
                if sosa % 2 == 1 or sosa == 1:
                    continue  # le mariage est rangé chez le mari
                e = f.get("mariage") if isinstance(f.get("mariage"), dict) else None
            else:
                e = f.get(ev)
            if ev == "militaire":
                # fiches matricules : hommes nés vers 1850-1920
                an = re.search(r"\d{4}", (f.get("naissance") or {}).get("date") or "")
                if f.get("sexe") != "M" or not an or not 1847 <= int(an.group()) <= 1921:
                    continue
            statut = (e or {}).get("statut", "manquant")
            if statut in ("verifie", "releve"):
                continue
            an_ev = re.search(r"\d{4}", (e or {}).get("date") or "")
            if an_ev and int(an_ev.group()) > jusqua:
                recents += 1
                continue
            l = reg.lieu((e or {}).get("lieu"))
            if not tous_pays and l and l.get("pays") not in (None, "France"):
                continue  # pour l'instant : archives françaises seulement
            if dep and (not l or (l.get("code_dep") or "").lower() != dep.lower()):
                continue
            compte[statut] = compte.get(statut, 0) + 1
            # priorité : date et lieu connus (vérification rapide) > lieu seul > rien ; génération basse d'abord
            facilite = 0 if (e or {}).get("date") and l else 1 if l else 2
            lignes.append((facilite, f["generation"], sosa, ev, e, l))
    lignes.sort(key=lambda x: (x[0], x[1], x[2]))
    out = [f"{sum(compte.values())} actes à trouver : " + ", ".join(f"{STATUT_TXT[k]} {v}" for k, v in sorted(compte.items()))
           + (f" (+{recents} postérieurs à {jusqua}, rarement en ligne : --jusqua 2026 pour les voir)" if recents else "")]
    for facilite, gen, sosa, ev, e, l in lignes[:limite]:
        s = reg.site_archives(l["id"]) if l else None
        out.append(f"{sosa:>5} {nom(reg.fiche(sosa))[:34]:34} {ev:9} {((e or {}).get('date') or '?')[:18]:18} "
                   f"{L.libelle(l) if l else '?':30} {s['nom'] if s else ''}")
    if len(lignes) > limite:
        out.append(f"… {len(lignes) - limite} autres (--limite N)")
    return out


# ------------------------------------------------------------------ modifications

class ErreurModif(Exception):
    pass


def appliquer(reg: B.Registre, modif: dict) -> list[str]:
    """Applique une modification (voir registre/REGLES.md). Renvoie un compte rendu."""
    if "sosa" not in modif:
        raise ErreurModif("champ « sosa » obligatoire")
    sosa = int(modif["sosa"])
    f = reg.fiche(sosa)
    cr = []
    if f is None:
        if sosa > 1 and reg.fiche(sosa // 2) is None:
            raise ErreurModif(f"sosa {sosa} : ni fiche, ni enfant (sosa {sosa // 2}) dans le registre")
        p = modif.get("personne") or {}
        if not p.get("nom") and not p.get("prenoms"):
            raise ErreurModif(f"sosa {sosa} nouveau : donner « personne » avec nom et prénoms")
        f = {"sosa": sosa, "generation": B.generation(sosa), "nom": p.get("nom", ""), "prenoms": p.get("prenoms", ""),
             "sexe": p.get("sexe") or ("M" if sosa % 2 == 0 else "F"), "pere": None, "mere": None,
             "naissance": B.evenement_vide(), "bapteme": None, "mariage": None, "deces": B.evenement_vide(),
             "inhumation": None, "militaire": None, "metiers": [], "residences": [], "indices": [],
             "autres_sources": [], "notes": [], "origine": {"cree_par": "maj"}}
        enfant = reg.fiche(sosa // 2)
        if enfant:
            enfant["pere" if sosa % 2 == 0 else "mere"] = sosa
            reg.sauver_fiche(enfant)
        cr.append(f"nouvelle fiche : sosa {sosa} {nom(f)}")
    elif modif.get("personne"):
        for k in ("nom", "prenoms", "sexe"):
            v = modif["personne"].get(k)
            if v and v != f.get(k):
                f["notes"].append(f"{k} corrigé : « {f.get(k)} » → « {v} » ({B.aujourdhui()})")
                f[k] = v
                cr.append(f"{k} → {v}")
    ev = modif.get("evenement")
    if ev:
        if ev not in B.EVENEMENTS:
            raise ErreurModif(f"événement inconnu : {ev} (attendu : {', '.join(B.EVENEMENTS)})")
        cible = f
        if ev == "mariage":
            if sosa % 2 == 1 and reg.fiche(sosa - 1):
                cible = reg.fiche(sosa - 1)
                f["mariage"] = {"voir": sosa - 1}
            if not isinstance(cible.get("mariage"), dict) or "voir" in cible["mariage"]:
                cible["mariage"] = B.evenement_vide()
            if cible["sosa"] % 2 == 0 and reg.fiche(cible["sosa"] + 1):
                cible["mariage"]["conjoint"] = cible["sosa"] + 1
                conj = reg.fiche(cible["sosa"] + 1)
                if conj.get("mariage") != {"voir": cible["sosa"]}:
                    conj["mariage"] = {"voir": cible["sosa"]}
                    reg.sauver_fiche(conj)
        e = cible.get(ev) if isinstance(cible.get(ev), dict) else None
        if e is None:
            e = cible[ev] = B.evenement_vide()
        if modif.get("detacher"):
            # acte d'un homonyme : l'événement redevient inconnu, ses sources restent consultables dans « autres_sources »
            if ev == "mariage" or modif.get("date") or modif.get("source") or not modif.get("note"):
                raise ErreurModif("detacher : hors mariage, sans date ni source, avec une « note » qui dit pourquoi")
            cible["autres_sources"] += [{**s, "note": f"détachée ({ev}) : {modif['note']}"} for s in e["sources"]]
            cible["notes"].append(f"{ev} : « {e.get('date') or '?'}, {e.get('lieu_texte') or '?'} » retiré ({B.aujourdhui()})")
            e = cible[ev] = B.evenement_vide()
            cr.append(f"{ev} détaché")
        if modif.get("date") and modif["date"] != e.get("date"):
            if e.get("date"):
                cible["notes"].append(f"{ev} : date « {e['date']} » remplacée par « {modif['date']} » ({B.aujourdhui()})")
            e["date"] = modif["date"]
            cr.append(f"{ev} date → {modif['date']}")
        if modif.get("lieu") and modif["lieu"] != e.get("lieu_texte"):
            e["lieu_texte"] = modif["lieu"]
            e["lieu"] = reg.resoudre_lieu(modif["lieu"])
            cr.append(f"{ev} lieu → {L.libelle(reg.lieu(e['lieu']))}")
        src = modif.get("source")
        if src:
            if src.get("niveau") not in ("A", "B", "C"):
                raise ErreurModif("source.niveau : « A » (image de l'acte vue), « B » (relevé, index) ou « C » (arbre tiers, non prouvé)")
            if src.get("type") not in B.TYPES_SOURCE:
                raise ErreurModif(f"source.type attendu parmi {', '.join(B.TYPES_SOURCE)}")
            if not (src.get("url") or src.get("cote")):
                raise ErreurModif("source : donner au moins « url » ou « cote »")
            src = {**src, "type_acte": src.get("type_acte") or ev, "consulte_le": src.get("consulte_le") or B.aujourdhui()}
            deja = next((s for s in e["sources"] if s.get("url") == src.get("url") and s.get("cote") == src.get("cote")
                         and s.get("vue") == src.get("vue")), None)
            if deja is not None:
                # même source déjà notée : on corrige seulement sa nature (type, type_acte, niveau)
                for k in ("type", "type_acte", "niveau"):
                    if modif["source"].get(k) and deja.get(k) != modif["source"][k]:
                        cr.append(f"{ev} : source {k} {deja.get(k)} → {modif['source'][k]}")
                        deja[k] = modif["source"][k]
            else:
                e["sources"].append(src)
                cr.append(f"{ev} : source ajoutée ({src['niveau']}) {src.get('depot') or ''} {src.get('cote') or ''}".rstrip())
        if cible is not f:
            reg.sauver_fiche(cible)
    for m in modif.get("metiers", []):
        if m not in f["metiers"]:
            f["metiers"].append(m)
            cr.append(f"métier + {m}")
    if modif.get("blocage"):
        from registre import blocages
        b = modif["blocage"]
        try:
            cr.append("bloqué, " + blocages.declarer(reg, sosa, ev, b.get("raison"), b.get("detail"), b.get("action") or "", bool(b.get("toi")), b.get("url") or ""))
        except ValueError as e:
            raise ErreurModif(str(e))
    if modif.get("note"):
        f["notes"].append(f"{modif['note']} ({B.aujourdhui()})")
        cr.append("note ajoutée")
    reg.sauver_fiche(f)
    return cr or ["rien à changer"]


# ------------------------------------------------------------------ GEDCOM

def exporter_gedcom(reg: B.Registre) -> Path:
    from datetime import date
    fiches = reg.fiches()
    L_ = ["0 HEAD", "1 SOUR RegistreArbre", "1 GEDC", "2 VERS 5.5.1", "2 FORM LINEAGE-LINKED", "1 CHAR UTF-8",
          "1 DATE " + date.today().strftime("%d %b %Y").upper()]
    sources, n_src = [], 0
    tags = {"naissance": "BIRT", "bapteme": "BAPM", "deces": "DEAT", "inhumation": "BURI", "militaire": "EVEN"}

    def cit(s, niv):
        nonlocal n_src
        n_src += 1
        sources.append((f"S{n_src}", s))
        out = [f"{niv} SOUR @S{n_src}@"]
        if s.get("vue") or s.get("cote"):
            out.append(f"{niv + 1} PAGE {', '.join(str(x) for x in (s.get('cote'), 'vue ' + str(s['vue']) if s.get('vue') else None) if x)}")
        out.append(f"{niv + 1} QUAY " + {"A": "3", "B": "2"}.get(s.get("niveau"), "1"))
        return out

    def evt(e, tag):
        if not isinstance(e, dict) or "voir" in e or not (e.get("date") or e.get("lieu_texte") or e.get("sources")):
            return []
        out = [f"1 {tag}"] + (["2 TYPE Registre matricule"] if tag == "EVEN" else [])
        if e.get("date"):
            out.append(f"2 DATE {e['date']}")
        l = reg.lieu(e.get("lieu"))
        lieu = ", ".join(x for x in ((l or {}).get("commune"), (l or {}).get("departement"), (l or {}).get("pays")) if x) or e.get("lieu_texte")
        if lieu:
            out.append(f"2 PLAC {lieu}")
        for s in e.get("sources", []):
            out += cit(s, 2)
        return out

    for sosa, f in sorted(fiches.items()):
        L_ += [f"0 @I{sosa}@ INDI", f"1 NAME {f.get('prenoms', '')} /{f.get('nom', '')}/"]
        if f.get("sexe") in ("M", "F"):
            L_.append(f"1 SEX {f['sexe']}")
        for ev, tag in tags.items():
            L_ += evt(f.get(ev), tag)
        for m in f.get("metiers", []):
            L_.append(f"1 OCCU {m}")
        L_.append(f"1 _SOSA {sosa}")
        if 2 * sosa in fiches or 2 * sosa + 1 in fiches:
            L_.append(f"1 FAMC @F{sosa}@")
        if sosa > 1:
            L_.append(f"1 FAMS @F{sosa // 2}@")
    for sosa in sorted(fiches):
        if 2 * sosa in fiches or 2 * sosa + 1 in fiches:
            L_.append(f"0 @F{sosa}@ FAM")
            if 2 * sosa in fiches:
                L_.append(f"1 HUSB @I{2 * sosa}@")
                L_ += [x.replace("1 BIRT", "1 MARR") for x in evt((fiches[2 * sosa].get("mariage") or {}), "MARR")]
            if 2 * sosa + 1 in fiches:
                L_.append(f"1 WIFE @I{2 * sosa + 1}@")
            L_.append(f"1 CHIL @I{sosa}@")
    for sid, s in sources:
        titre = f"{s.get('type_acte') or s.get('type')} — {s.get('lieu_texte') or ''} {s.get('date') or ''}".strip()
        L_ += [f"0 @{sid}@ SOUR", f"1 TITL {titre}"]
        if s.get("depot"):
            L_.append(f"1 AUTH {s['depot']}")
        note = " | ".join(x for x in (s.get("url"), s.get("transcription")) if x)
        if note:
            L_.append(f"1 NOTE {' '.join(note.split())[:4000]}")
    L_.append("0 TRLR")
    chemin = reg.racine / "arbre" / "arbre.ged"
    chemin.parent.mkdir(parents=True, exist_ok=True)
    chemin.write_text("\n".join(L_) + "\n", encoding="utf-8")
    return chemin


def elaguer(reg: B.Registre, sosa: int, raison: str, sans_myheritage: str | None) -> list[str]:
    """Coupe la branche au-dessus de `sosa` : les fiches des ascendants vont dans archives/elagage/,
    et un réimport MyHeritage ne les recrée pas (registre/elagage.json)."""
    import os
    from registre import importer as I
    out = []
    dest = reg.racine / "archives" / "elagage" / B.aujourdhui()
    dest.mkdir(parents=True, exist_ok=True)
    for s in sorted(reg.fiches()):
        if B.au_dessus(s, [sosa]):
            for chemin in reg.dossier_personnes.glob(f"{s:04d}-*.json"):
                os.replace(chemin, dest / chemin.name)
            out.append(f"rangé : {s} {nom(reg.fiche(s))}")
            del reg.fiches()[s]
    f = reg.fiche(sosa)
    if f:
        f["pere"] = f["mere"] = None
        if sans_myheritage:
            faits = I.retirer_myheritage(f, "tout" if sans_myheritage == "tout" else sans_myheritage.split(","))
            out.append(f"{sosa} : données MyHeritage retirées ({', '.join(faits) or 'rien'})")
        f["notes"].append(f"branche au-dessus coupée le {B.aujourdhui()} : {raison}")
        reg.sauver_fiche(f)
    reg.elagage.setdefault("branches_coupees", {})[str(sosa)] = raison
    if sans_myheritage:
        reg.elagage.setdefault("sans_myheritage", {})[str(sosa)] = (
            "tout" if sans_myheritage == "tout" else sans_myheritage.split(","))
    B.ecrire_json(reg.dossier / "elagage.json", reg.elagage)
    return out or ["rien à ranger"]


def regenerer(reg: B.Registre):
    """GEDCOM + vue HTML, après chaque modification."""
    from registre import geo, mouvements, vue
    exporter_gedcom(reg)
    try:
        geo.completer(reg, mouvements.lieux_carte(reg))
    except Exception:
        pass  # carte sans les nouveaux lieux ; on réessaiera
    vue.ecrire(reg)
    vue.ecrire_carte(reg)


def stats(reg: B.Registre) -> list[str]:
    fiches = reg.fiches()
    c: dict = {}
    for sosa, f in fiches.items():
        for ev in ("naissance", "mariage", "deces"):
            if ev == "mariage" and sosa % 2 == 1:
                continue
            e = f.get(ev) if isinstance(f.get(ev), dict) else {}
            c.setdefault(ev, {}).setdefault(e.get("statut", "manquant"), 0)
            c[ev][e.get("statut", "manquant")] += 1
    gmax = max(f["generation"] for f in fiches.values()) if fiches else 0
    out = [f"{len(fiches)} ancêtres, génération max {gmax}, {len(reg.lieux)} lieux"]
    for ev, d in c.items():
        out.append(f"  {NOMS_EV[ev]:10} " + ", ".join(f"{STATUT_TXT[k]} {v}" for k, v in sorted(d.items())))
    return out


def main(argv=None) -> int:
    signal.signal(signal.SIGPIPE, signal.SIG_DFL)
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sp = ap.add_subparsers(dest="cmd", required=True)
    sp.add_parser("stats")
    a = sp.add_parser("fiche"); a.add_argument("sosa", type=int)
    a = sp.add_parser("manques")
    a.add_argument("--gen-max", type=int); a.add_argument("--dep"); a.add_argument("--evenement")
    a.add_argument("--limite", type=int, default=30); a.add_argument("--jusqua", type=int, default=1925)
    a.add_argument("--tous-pays", action="store_true")
    a = sp.add_parser("maj"); a.add_argument("fichier", type=Path)
    a = sp.add_parser("lieux"); a.add_argument("--a-revoir", action="store_true")
    sp.add_parser("gedcom")
    a = sp.add_parser("vue", help="régénère arbre/arbre.html (éventail) et arbre/carte.html (carte)")
    a.add_argument("--ouvrir", action="store_true"); a.add_argument("--carte", action="store_true", help="ouvrir la carte")
    sp.add_parser("site", help="construit site/, la version à partager (vivants masqués)")
    a = sp.add_parser("croisement", help="déclare que deux sosas sont la même personne (branches qui se croisent)")
    a.add_argument("a", type=int); a.add_argument("b", type=int); a.add_argument("--raison", default="")
    a.add_argument("--statut", choices=("prouve", "probable"), default="prouve"); a.add_argument("--retirer", action="store_true")
    a = sp.add_parser("blocage", help="note pourquoi un acte, ou un site entier, est bloqué ; sans argument : résumé")
    a.add_argument("sosa", type=int, nargs="?"); a.add_argument("evenement", nargs="?"); a.add_argument("--zone", help="département ou pays")
    a.add_argument("--raison"); a.add_argument("--detail", default=""); a.add_argument("--action", default="", help="ce qui débloquerait")
    a.add_argument("--url", default="", help="page où l'on voit le blocage (obligatoire pour la raison « site »)")
    a.add_argument("--toi", action="store_true", help="seul Clément peut débloquer"); a.add_argument("--retirer", action="store_true")
    a = sp.add_parser("retirer-myheritage", help="retire les données MyHeritage non sourcées d'une fiche (et aux réimports)")
    a.add_argument("sosa", type=int); a.add_argument("--quoi", default="tout")
    a = sp.add_parser("elaguer", help="coupe la branche au-dessus d'un ancêtre")
    a.add_argument("sosa", type=int); a.add_argument("--raison", required=True)
    a.add_argument("--sans-myheritage", help="« tout » ou liste d'événements (naissance,deces…) à retirer de la fiche")
    a = sp.add_parser("importer"); a.add_argument("fichier", type=Path); a.add_argument("--racine-nom", default="Clément Dupin")
    a.add_argument("--neuf", action="store_true", help="réécrit tout le registre (perd les ajouts faits depuis)")
    a = sp.add_parser("excel", help="pistes de l'arbre Excel de Laurent : aperçu, ou écriture avec --appliquer")
    a.add_argument("fichier", type=Path, nargs="?"); a.add_argument("--appliquer", action="store_true")
    x = ap.parse_args(argv)
    reg = B.Registre()
    if x.cmd == "stats":
        print("\n".join(stats(reg)))
    elif x.cmd == "fiche":
        print("\n".join(afficher_fiche(reg, x.sosa)))
    elif x.cmd == "manques":
        print("\n".join(manques(reg, x.gen_max, x.dep, x.evenement, x.limite, x.jusqua, x.tous_pays)))
    elif x.cmd == "maj":
        donnees = json.loads(x.fichier.read_text(encoding="utf-8"))
        try:
            for m in (donnees if isinstance(donnees, list) else [donnees]):
                print(f"sosa {m.get('sosa')} : " + " ; ".join(appliquer(reg, m)))
        except ErreurModif as e:
            print(f"REFUS : {e}")
            return 1
        regenerer(reg)
    elif x.cmd == "lieux":
        for ident, l in sorted(reg.lieux.items(), key=lambda kv: (kv[1].get("pays") or "", kv[0])):
            if x.a_revoir and l.get("code_dep") and len(l["variantes"]) < 2:
                continue
            if x.a_revoir and not (not l.get("code_dep") and l.get("pays") in (None, "France")) and len(l["variantes"]) < 2:
                continue
            print(f"{ident:38} {L.libelle(l):40} {len(l['variantes'])} variante(s)" + (
                "  ← sans département" if not l.get("code_dep") and l.get("pays") in (None, "France") else ""))
            if x.a_revoir:
                for v in l["variantes"]:
                    print(f"      « {v} »")
    elif x.cmd == "gedcom":
        print(exporter_gedcom(reg))
    elif x.cmd == "vue":
        from registre import vue
        regenerer(reg)
        chemin = reg.racine / "arbre" / ("carte.html" if x.carte else "arbre.html")
        print(chemin)
        if x.ouvrir:
            import subprocess
            subprocess.Popen(["xdg-open", str(chemin)], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    elif x.cmd == "site":
        from registre import site
        print(site.ecrire(reg))
    elif x.cmd == "croisement":
        from registre import croisements
        try:
            print(croisements.declarer(reg, x.a, x.b, x.statut, x.raison, x.retirer))
        except ValueError as e:
            print(f"REFUS : {e}")
            return 1
        regenerer(reg)
    elif x.cmd == "blocage":
        from registre import blocages as K
        if not x.zone and x.sosa is None:
            print("\n".join(K.resume(reg)))
            return 0
        try:
            if x.retirer:
                print(K.retirer(reg, x.zone or f"{x.sosa} {x.evenement}"))
            elif x.zone:
                print(K.declarer_zone(reg, x.zone, x.raison, x.detail, x.action, x.toi, x.url))
            else:
                print(K.declarer(reg, x.sosa, x.evenement, x.raison, x.detail, x.action, x.toi, x.url))
        except ValueError as e:
            print(f"REFUS : {e}")
            return 1
        regenerer(reg)
    elif x.cmd == "retirer-myheritage":
        from registre import importer as I
        f = reg.fiche(x.sosa)
        quoi = "tout" if x.quoi == "tout" else x.quoi.split(",")
        print(f"{x.sosa} : retiré " + (", ".join(I.retirer_myheritage(f, quoi)) or "rien"))
        reg.sauver_fiche(f)
        reg.elagage.setdefault("sans_myheritage", {})[str(x.sosa)] = quoi
        B.ecrire_json(reg.dossier / "elagage.json", reg.elagage)
        regenerer(reg)
    elif x.cmd == "elaguer":
        print("\n".join(elaguer(reg, x.sosa, x.raison, x.sans_myheritage)))
        regenerer(reg)
    elif x.cmd == "importer":
        from registre import importer as I
        r = I.importer(x.fichier, x.racine_nom, reg, neuf=x.neuf)
        print(f"{r['nb']} ancêtres importés")
        for k in ("divergences", "implexes", "lieux"):
            for l in r[k]:
                print(f"  {k} : {l}")
        regenerer(B.Registre())
    elif x.cmd == "excel":
        from registre import excel as X
        fichier = x.fichier or next((reg.racine / "data").glob("*.xlsx"), None)
        if not fichier or not fichier.exists():
            print("fichier Excel introuvable (data/*.xlsx)")
            return 1
        p = X.proposer(reg, X.lire_classeur(fichier))
        print(f"{len(p['nouvelles'])} nouveaux ancêtres, {len(p['modifs'])} modifications, {len(p['doutes'])} doutes (non écrits)")
        for s, n in p["nouvelles"].items():
            print(f"  + {s:>5} {n}")
        for m in p["modifs"]:
            if m["sosa"] not in p["nouvelles"]:
                print(f"  ~ {m['sosa']:>5} " + (m.get("note") or f"{m['evenement']} : {m.get('date') or '?'}, {m.get('lieu') or '?'}"))
        for d in p["doutes"]:
            print(f"  ? {d}")
        if x.appliquer:
            print(f"{X.ecrire(reg, p)} modifications écrites")
            regenerer(reg)
        else:
            print("Aperçu seulement : relancer avec --appliquer pour écrire.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
