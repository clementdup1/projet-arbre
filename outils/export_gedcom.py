"""Génère arbre/arbre_verifie.ged (GEDCOM 5.5.1, UTF-8) depuis etat/*.json. Ne jamais éditer le .ged à la main."""
from __future__ import annotations

import argparse
import sys
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import etat_lib as el  # noqa: E402

LARGEUR = 200
QUAY = {"A": "3", "B": "2"}
EVENEMENTS = (("naissance", "BIRT"), ("bapteme", "BAPM"), ("deces", "DEAT"))


def _decouper(texte: str, largeur: int = LARGEUR) -> list[str]:
    """Coupe une ligne en morceaux sans couper juste avant ou après une espace (CONC les recolle)."""
    morceaux = []
    while len(texte) > largeur:
        coupe = largeur
        while coupe > 1 and (texte[coupe - 1] == " " or texte[coupe] == " "):
            coupe -= 1
        if coupe <= 1:
            coupe = largeur
        morceaux.append(texte[:coupe])
        texte = texte[coupe:]
    morceaux.append(texte)
    return morceaux


def _ligne(niveau: int, tag: str, valeur: str | None = None) -> list[str]:
    """Une ligne GEDCOM, avec CONT pour les retours à la ligne et CONC pour les lignes longues."""
    if valeur is None or valeur == "":
        return [f"{niveau} {tag}"]
    sortie = []
    for i, para in enumerate(str(valeur).split("\n")):
        morceaux = _decouper(para)
        for j, m in enumerate(morceaux):
            if i == 0 and j == 0:
                sortie.append(f"{niveau} {tag} {m}".rstrip())
            elif j == 0:
                sortie.append(f"{niveau + 1} CONT {m}".rstrip())
            else:
                sortie.append(f"{niveau + 1} CONC {m}")
    return sortie


def _citation(niveau: int, pr_id: str, preuves: dict) -> list[str]:
    lignes = [f"{niveau} SOUR @{pr_id}@"]
    pr = preuves.get(pr_id, {})
    if pr.get("vue") or pr.get("cote"):
        page = ", ".join(x for x in (pr.get("cote"), f"vue {pr['vue']}" if pr.get("vue") else None) if x)
        lignes += _ligne(niveau + 1, "PAGE", page)
    if pr.get("niveau") in QUAY:
        lignes.append(f"{niveau + 1} QUAY {QUAY[pr['niveau']]}")
    return lignes


def _familles(personnes: dict) -> dict[tuple, dict]:
    """(pere, mere) -> {"id": Fn, "enfants": [...]}, dans un ordre stable."""
    fams: dict[tuple, dict] = {}
    for pid in sorted(personnes):
        p = personnes[pid]
        if p.get("pere") or p.get("mere"):
            cle = (p.get("pere"), p.get("mere"))
            fams.setdefault(cle, {"enfants": []})["enfants"].append(pid)
    for i, cle in enumerate(fams, start=1):
        fams[cle]["id"] = f"F{i:04d}"
    return fams


def exporter(etat: el.Etat) -> str:
    personnes, preuves = etat.personnes, etat.preuves
    fams = _familles(personnes)
    famc = {pid: f["id"] for f in fams.values() for pid in f["enfants"]}
    fams_de: dict[str, list[str]] = {}
    for (pere, mere), f in fams.items():
        for parent in (pere, mere):
            if parent:
                fams_de.setdefault(parent, []).append(f["id"])

    L: list[str] = [
        "0 HEAD", "1 SOUR ArbreVerifie", "2 NAME Arbre vérifié (projet-arbre)",
        "1 DATE " + date.today().strftime("%d %b %Y").upper(),
        "1 GEDC", "2 VERS 5.5.1", "2 FORM LINEAGE-LINKED", "1 CHAR UTF-8", "1 LANG French",
    ]

    for pid in sorted(personnes):
        p = personnes[pid]
        L.append(f"0 @{pid}@ INDI")
        L += _ligne(1, "NAME", f"{p.get('prenoms', '')} /{p.get('nom', '')}/".strip())
        if p.get("prenoms"):
            L += _ligne(2, "GIVN", p["prenoms"])
        if p.get("nom"):
            L += _ligne(2, "SURN", p["nom"])
        if p.get("sexe") in ("M", "F"):
            L.append(f"1 SEX {p['sexe']}")
        for cle, tag in EVENEMENTS:
            ev = p.get(cle)
            if ev:
                L.append(f"1 {tag}")
                if ev.get("date"):
                    L += _ligne(2, "DATE", ev["date"])
                if ev.get("lieu"):
                    L += _ligne(2, "PLAC", ev["lieu"])
                for pr_id in ev.get("preuves", []):
                    L += _citation(2, pr_id, preuves)
        for metier in p.get("metiers", []):
            L += _ligne(1, "OCCU", metier)
        L.append(f"1 REFN {pid}")
        if p.get("sosa"):
            L.append(f"1 _SOSA {p['sosa']}")
        if p.get("statut") == "acquis":
            L.append("1 NOTE ACQUIS")
        for note in p.get("notes", []):
            L += _ligne(1, "NOTE", note)
        if pid in famc:
            L.append(f"1 FAMC @{famc[pid]}@")
        for fid in fams_de.get(pid, []):
            L.append(f"1 FAMS @{fid}@")

    for (pere, mere), f in fams.items():
        L.append(f"0 @{f['id']}@ FAM")
        if pere:
            L.append(f"1 HUSB @{pere}@")
        if mere:
            L.append(f"1 WIFE @{mere}@")
        for enfant in f["enfants"]:
            L.append(f"1 CHIL @{enfant}@")
        vus = []
        for enfant in f["enfants"]:
            for pr_id in personnes[enfant].get("filiation_preuves", []):
                if pr_id not in vus:
                    vus.append(pr_id)
                    L += _citation(1, pr_id, preuves)

    for pr_id in sorted(preuves):
        pr = preuves[pr_id]
        L.append(f"0 @{pr_id}@ SOUR")
        nature = "Article de presse" if pr.get("type_acte") == "presse" else f"Acte de {pr.get('type_acte', '?')}"
        titre = f"{nature} — {pr.get('lieu', '')} {pr.get('date', '')}".strip()
        L += _ligne(1, "TITL", titre)
        if pr.get("depot"):
            L += _ligne(1, "AUTH", pr["depot"])
        if pr.get("cote"):
            L += _ligne(1, "PUBL", pr["cote"])
        verif = pr.get("verification") or {}
        note = "\n".join([
            f"URL : {pr.get('url', '')}",
            f"Vue : {pr.get('vue', '')}",
            f"Niveau : {pr.get('niveau', '')} ({'image vue' if pr.get('niveau') == 'A' else 'relevé, image non vue'})",
            f"Confiance : {pr.get('confiance', '')}",
            f"Vérification : {verif.get('verdict', '')} {verif.get('date', '')}".rstrip(),
            f"Extrait : {pr.get('extrait', '')}",
        ])
        L += _ligne(1, "NOTE", note)
        L.append(f"1 REFN {pr_id}")

    L.append("0 TRLR")
    return "\n".join(L) + "\n"


def ecrire(racine: Path) -> Path:
    racine = Path(racine)
    chemin = racine / "arbre" / "arbre_verifie.ged"
    chemin.parent.mkdir(parents=True, exist_ok=True)
    tmp = chemin.with_suffix(".ged.tmp")
    tmp.write_text(exporter(el.charger(racine)), encoding="utf-8")
    tmp.replace(chemin)
    return chemin


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--racine", type=Path, default=Path(__file__).resolve().parents[1])
    args = ap.parse_args(argv)
    print(ecrire(args.racine))
    return 0


if __name__ == "__main__":
    sys.exit(main())
