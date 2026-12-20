"""Index interrogés par script (sans IA). Chaque source rend une liste d'« actes d'index » normalisés :

{"source", "type": naissance|mariage|deces, "date", "annee", "lieu", "ref", "url", "depot", "extrait",
 "personnes": [{"role", "nom", "prenoms", "sexe"?, "age"?}], "naissance_sujet"?: {"date", "lieu"}}

Rôles : enfant, pere, mere (naissance / décès) ; defunt, conjoint ; epoux, epouse, pere_epoux, mere_epoux,
pere_epouse, mere_epouse (mariage).
Une panne (réseau, 503) lève SourceIndisponible : la source sera réessayée à la passe suivante.
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "sources"))

from moteur.noms import annee, norm, separer_nom_complet  # noqa: E402


class SourceIndisponible(Exception):
    pass


def _prenom1(prenoms: str) -> str:
    return (prenoms or "").split()[0] if (prenoms or "").split() else ""


def _protege(fn):
    def appel(profil):
        try:
            return fn(profil)
        except SourceIndisponible:
            raise
        except Exception as e:  # réseau, HTTP, JSON inattendu
            raise SourceIndisponible(f"{type(e).__name__}: {str(e)[:150]}") from e
    appel.__name__ = fn.__name__
    return appel


# ---------------------------------------------------------------- MatchID (France, décès depuis 1970)

def matchid_applicable(p: dict) -> bool:
    return "FR" in p["pays"] and p["annee_max"] >= 1875


@_protege
def matchid(p: dict) -> list[dict]:
    import matchid as mi
    naissance = str(p["annee"]) if p.get("annee") else None
    res = mi.chercher(p["nom"], _prenom1(p["prenoms"]), naissance, taille=10, pause=1.0)
    actes = []
    for r in res:
        an = annee(r["naissance"]["date"])
        if an and not (p["annee_min"] - 1 <= an <= p["annee_max"] + 1):
            continue
        actes.append({
            "source": "matchid", "type": "deces", "date": r["deces"]["date"], "annee": annee(r["deces"]["date"]),
            "lieu": r["deces"]["lieu"], "ref": r["deces"].get("acte") or r["id"], "url": r["url"],
            "depot": "INSEE, fichier des décès (MatchID)",
            "extrait": f"{r['prenoms']} {r['nom']}, né le {r['naissance']['date']} à {r['naissance']['lieu']}, "
                       f"décédé le {r['deces']['date']} à {r['deces']['lieu']}",
            "personnes": [{"role": "defunt", "nom": r["nom"], "prenoms": r["prenoms"], "sexe": r.get("sexe")}],
            "naissance_sujet": {"date": r["naissance"]["date"], "lieu": r["naissance"]["lieu"]},
        })
    return actes


# ---------------------------------------------------------------- Nati in Trentino (naissances 1815-1923)

def nati_applicable(p: dict) -> bool:
    return "IT" in p["pays"] and p["annee_min"] <= 1923 and p["annee_max"] >= 1815


@_protege
def nati(p: dict) -> list[dict]:
    import nati_trentino as nt
    de, a = max(1815, p["annee_min"]), min(1923, p["annee_max"])
    fiches = nt.cerca(p["nom"], de, a, nome=_prenom1(p["prenoms"]) or None)
    actes = []
    for f in fiches[:40]:
        lieu = " / ".join(f["parrocchia"] + f["comune"])
        sexe = {"maschio": "M", "femmina": "F", "M": "M", "F": "F"}.get(str(f.get("sesso") or ""), None)
        pers = [{"role": "enfant", "nom": f["cognome"], "prenoms": f["nome"], "sexe": sexe}]
        if f.get("nome_padre"):
            pers.append({"role": "pere", "nom": f["cognome"], "prenoms": f["nome_padre"]})
        if f.get("nome_madre") or f.get("cognome_madre"):
            pers.append({"role": "mere", "nom": f.get("cognome_madre") or "", "prenoms": f.get("nome_madre") or ""})
        actes.append({
            "source": "nati", "type": "naissance", "date": f["data_nascita"], "annee": annee(f["data_nascita"]),
            "lieu": lieu, "ref": f["remoteId"], "depot": "Nati in Trentino (diocèse de Trente)",
            "url": "https://www.natitrentino.mondotrentino.net/ (fiche " + f["remoteId"] + ")",
            "extrait": f"{f['nome']} {f['cognome']} né le {f['data_nascita']} ({lieu}), fils/fille de "
                       f"{f.get('nome_padre') or '?'} {f['cognome']} et de {f.get('nome_madre') or '?'} {f.get('cognome_madre') or '?'}",
            "personnes": pers,
        })
    return actes


# ---------------------------------------------------------------- Agatha (Archives de l'État en Belgique)

ROLES_AGATHA = {"20": "enfant", "21": "pere", "22": "mere", "2": "epoux", "1": "epouse", "3": "pere_epoux",
                "4": "mere_epoux", "5": "pere_epouse", "6": "mere_epouse", "30": "defunt", "31": "pere",
                "32": "mere"}


def agatha_applicable(p: dict) -> bool:
    return "BE" in p["pays"]


def _type_agatha(doc: dict, roles: set[str]) -> str | None:
    t = norm(doc.get("EDITORIALFORM_ENG") or doc.get("type") or "")
    if "birth" in t or "bapt" in t or "enfant" in roles:
        return "naissance"
    if "marri" in t or "epoux" in roles or "epouse" in roles:
        return "mariage"
    if "death" in t or "burial" in t or "defunt" in roles:
        return "deces"
    return None


@_protege
def agatha(p: dict) -> list[dict]:
    import arch_be
    _, docs = arch_be.rechercher(p["nom"], (_prenom1(p["prenoms"]) + "*") if p["prenoms"] else "", maximum=40)
    actes = []
    for d in docs:
        roles_codes = [str(r) for r in (d.get("ACTROLE_CODE") or [])]
        noms = d.get("FULL_NAME") or []
        pers = []
        for complet, code in zip(noms, roles_codes):
            role = ROLES_AGATHA.get(code)
            if not role:
                continue
            nom_connu = p["nom"] if norm(p["nom"]) in norm(complet) else None
            nom, prenoms = separer_nom_complet(complet, nom_connu)
            pers.append({"role": role, "nom": nom, "prenoms": prenoms})
        typ = _type_agatha(d, {x["role"] for x in pers})
        if not typ:
            continue
        an = annee(d.get("ACTDATE_TEXT"))
        if typ == "naissance" and an and not (p["annee_min"] - 1 <= an <= p["annee_max"] + 1):
            continue
        if typ == "mariage" and an and not (p["annee_min"] + 14 <= an <= p["annee_max"] + 70):
            continue
        actes.append({
            "source": "agatha", "type": typ, "date": d.get("ACTDATE_TEXT"), "annee": an,
            "lieu": d.get("ACTPLACE"), "ref": d["ACT_ID"] + (f", acte n° {d['ACT_NUMBER']}" if d.get("ACT_NUMBER") else ""),
            "url": arch_be.acte_url(d["ACT_ID"]), "depot": "Archives de l'État en Belgique (Agatha, index)",
            "extrait": "; ".join(f"{x['role']} : {x['prenoms']} {x['nom']}" for x in pers),
            "personnes": pers,
        })
    return actes


SOURCES_SCRIPT = [
    ("matchid", matchid_applicable, matchid),
    ("nati", nati_applicable, nati),
    ("agatha", agatha_applicable, agatha),
]
