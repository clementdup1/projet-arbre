"""Génère obsidian/ : un coffre Obsidian avec l'arbre (Arbre.canvas), une note par personne et par preuve.

Source : etat/*.json. Sortie entièrement régénérée à chaque appel : ne jamais éditer obsidian/ à la main.
Ouvrir ensuite le dossier obsidian/ comme coffre dans Obsidian ; l'arbre s'affiche au démarrage (workspace.json).
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import etat_lib as el  # noqa: E402

LARGEUR, HAUTEUR = 280, 96          # taille d'une case de l'arbre (pixels du canevas)
PAS_X, PAS_Y = 360, 120             # écart entre générations (x) et entre cases (y)
COULEUR = {"prouve": "4", "acquis": "3"}  # 4 = vert (preuve), 3 = jaune (acquis, non prouvé)
LEGENDE = (
    "**Arbre ascendant de Clément**, généré depuis `etat/`.\n\n"
    "Vert : lien prouvé par un acte. Jaune : acquis, non prouvé.\n\n"
    "Clique sur une case pour ouvrir la fiche. Les flèches vont de l'enfant vers le parent."
)


def nettoyer(texte: str) -> str:
    """Nom de fichier sûr pour Obsidian (pas de caractères réservés, pas d'espaces en trop)."""
    return re.sub(r'[\\/:*?"<>|#^\[\]]', "", str(texte)).strip()


def nom_note(pid: str, p: dict) -> str:
    return nettoyer(f"{pid} {p.get('prenoms', '')} {p.get('nom', '')}")


def _lien(pid: str | None, personnes: dict) -> str:
    if not pid or pid not in personnes:
        return "inconnu"
    return f"[[{nom_note(pid, personnes[pid])}]]"


def _disposition(personnes: dict) -> dict[str, tuple[int, int]]:
    """Coordonnées (x, y) du coin haut-gauche de chaque case.

    Numérotation de Sosa : la génération g = bit_length(sosa) - 1, et les cases d'une
    génération se répartissent sur 2^G emplacements (G = génération maximale), de sorte
    que l'arbre est centré sur Clément et que les branches ne se chevauchent pas.
    """
    avec_sosa = {pid: p for pid, p in personnes.items() if p.get("sosa")}
    if not avec_sosa:
        return {}
    G = max(int(p["sosa"]).bit_length() - 1 for p in avec_sosa.values())
    pos: dict[str, tuple[int, int]] = {}
    for pid, p in avec_sosa.items():
        s = int(p["sosa"])
        g = s.bit_length() - 1
        slot = s - 2 ** g
        span = 2 ** (G - g)
        centre = (slot * span + span / 2) * PAS_Y
        pos[pid] = (g * PAS_X, int(centre - HAUTEUR / 2))
    bas = max((y for _, y in pos.values()), default=0) + HAUTEUR + PAS_Y
    for i, pid in enumerate(sorted(p for p in personnes if p not in pos)):
        pos[pid] = (0, bas + i * PAS_Y)  # personnes hors arbre, en dessous
    return pos


def canevas(personnes: dict) -> dict:
    pos = _disposition(personnes)
    nodes: list[dict] = [{
        "id": "legende", "type": "text", "text": LEGENDE,
        "x": 0, "y": -260, "width": 640, "height": 160,
    }]
    for pid in sorted(personnes):
        if pid not in pos:
            continue
        p = personnes[pid]
        x, y = pos[pid]
        nodes.append({
            "id": pid, "type": "file", "file": f"personnes/{nom_note(pid, p)}.md",
            "x": x, "y": y, "width": LARGEUR, "height": HAUTEUR,
            "color": COULEUR.get(p.get("statut"), "0"),
        })
    edges: list[dict] = []
    for pid in sorted(personnes):
        if pid not in pos:
            continue
        p = personnes[pid]
        for parent in (p.get("pere"), p.get("mere")):
            if parent and parent in pos:
                edges.append({
                    "id": f"{pid}-{parent}", "fromNode": pid, "fromSide": "right",
                    "toNode": parent, "toSide": "left", "toEnd": "arrow",
                })
    return {"nodes": nodes, "edges": edges}


def _preuves_de(p: dict) -> list[str]:
    ids: list[str] = []
    for cle in ("naissance", "bapteme", "deces"):
        ev = p.get(cle) or {}
        ids += ev.get("preuves", [])
    ids += p.get("filiation_preuves", [])
    return list(dict.fromkeys(ids))


def note_personne(pid: str, p: dict, personnes: dict, preuves: dict | None = None) -> str:
    def evt(cle: str, libelle: str) -> str:
        ev = p.get(cle)
        if not ev:
            return ""
        morceaux = " ".join(x for x in (ev.get("date"), ev.get("lieu")) if x)
        return f"- {libelle} : {morceaux or '?'}\n"

    frontmatter = "\n".join([
        "---",
        f"id: {pid}",
        f"sosa: {p.get('sosa', '')}",
        f"generation: {p.get('generation', '')}",
        f"statut: {p.get('statut', '')}",
        f"pere: \"{_lien(p.get('pere'), personnes)}\"",
        f"mere: \"{_lien(p.get('mere'), personnes)}\"",
        "---",
    ])
    corps = [
        f"# {p.get('prenoms', '')} {p.get('nom', '')}",
        "",
        f"- Sosa : {p.get('sosa', '?')}  ·  statut : {p.get('statut', '?')}",
    ]
    corps += [e.rstrip("\n") for e in (evt("naissance", "Naissance"), evt("bapteme", "Baptême"),
                                        evt("deces", "Décès")) if e]
    if p.get("metiers"):
        corps.append("- Métiers : " + ", ".join(p["metiers"]))
    corps += ["", "## Parents", f"- Père : {_lien(p.get('pere'), personnes)}",
              f"- Mère : {_lien(p.get('mere'), personnes)}", "", "## Justification"]
    preuves = preuves or {}
    filiation = p.get("filiation_preuves", [])
    preuves_de = _preuves_de(p)
    if not preuves_de:
        corps.append("- aucune preuve enregistrée (lien acquis ou à prouver)")
    for pr in sorted(preuves_de, key=lambda i: i not in filiation):
        role = "filiation (parents)" if pr in filiation else "événement"
        corps += bloc_preuve(pr, preuves.get(pr), role)
    notes = p.get("notes") or []
    if notes:
        corps += ["", "## Notes"] + [f"- {n}" for n in notes]
    return frontmatter + "\n" + "\n".join(x for x in corps if x is not None) + "\n"


def bloc_preuve(pr_id: str, pr: dict | None, role: str) -> list[str]:
    """Justification lisible d'une preuve, directement dans la fiche de la personne."""
    if not pr:
        return [f"### [[{pr_id}]] ({role})", ""]
    verif = (pr.get("verification") or {}).get("verdict", "non vérifié")
    url = pr.get("url", "")
    titre = f"{pr.get('type_acte', '')} {pr.get('lieu', '')} {pr.get('date', '')}".strip()
    lignes = [
        f"### {titre} — {role}",
        f"- Image : [{pr.get('depot', '')}, {pr.get('cote', '')}, {pr.get('vue', '')}]({url})" if url
        else f"- Source : {pr.get('depot', '')}, {pr.get('cote', '')}, {pr.get('vue', '')}",
        f"- Niveau {pr.get('niveau', '')} · confiance {pr.get('confiance', '')} · vérification : {verif} · fiche [[{pr_id}]]",
        "",
    ]
    lignes += ["> " + l for l in (pr.get("extrait") or "(extrait vide)").splitlines()]
    notes = (pr.get("verification") or {}).get("notes")
    if notes:
        lignes += ["", "> [!note]- Notes du vérificateur", "> " + notes.replace("\n", "\n> ")]
    return lignes + [""]


def note_preuve(pr_id: str, pr: dict, concernes: list[str] | None = None) -> str:
    lignes = [
        "---", f"id: {pr_id}", f"type: {pr.get('type_acte', '')}", f"niveau: {pr.get('niveau', '')}",
        f"confiance: {pr.get('confiance', '')}", "---", "",
        f"# {pr_id} — {pr.get('type_acte', '')} {pr.get('lieu', '')} {pr.get('date', '')}".rstrip(),
        "",
        f"- Dépôt : {pr.get('depot', '')}",
        f"- Cote : {pr.get('cote', '')}",
        f"- Vue : {pr.get('vue', '')}",
        f"- URL : {pr.get('url', '')}",
        f"- Niveau : {pr.get('niveau', '')} ({'image vue' if pr.get('niveau') == 'A' else 'relevé, image non vue'})",
        f"- Confiance : {pr.get('confiance', '')}",
    ]
    verif = pr.get("verification") or {}
    if verif:
        lignes.append(f"- Vérification : {verif.get('verdict', '')} {verif.get('date', '')}".rstrip())
    lignes += ["", "## Extrait", pr.get("extrait", "") or "(vide)", ""]
    if concernes:
        lignes += ["## Prouve pour", *[f"- {c}" for c in concernes], ""]
    return "\n".join(lignes)


WORKSPACE = {
    "main": {
        "id": "principal", "type": "split", "direction": "vertical",
        "children": [{
            "id": "onglets", "type": "tabs",
            "children": [{
                "id": "arbre", "type": "leaf",
                "state": {"type": "canvas", "state": {"file": "Arbre.canvas"}, "icon": "", "title": "Arbre"},
            }],
        }],
    },
    "left": {
        "id": "gauche", "type": "split", "direction": "horizontal", "width": 300, "collapsed": False,
        "children": [{
            "id": "explorateur", "type": "tabs",
            "children": [{"id": "fichiers", "type": "leaf", "state": {"type": "file-explorer", "state": {}}}],
        }],
    },
    "active": "arbre",
    "lastOpenFiles": ["Arbre.canvas"],
}


def generer(personnes: dict, preuves: dict, dossier: Path) -> Path:
    """Écrit le coffre complet dans `dossier` (régénéré : les notes existantes sont remplacées)."""
    dossier = Path(dossier)
    (dossier / "personnes").mkdir(parents=True, exist_ok=True)
    (dossier / "preuves").mkdir(parents=True, exist_ok=True)
    (dossier / ".obsidian").mkdir(parents=True, exist_ok=True)
    for ancien in list((dossier / "personnes").glob("*.md")) + list((dossier / "preuves").glob("*.md")):
        ancien.unlink()

    for pid, p in personnes.items():
        (dossier / "personnes" / f"{nom_note(pid, p)}.md").write_text(
            note_personne(pid, p, personnes, preuves), encoding="utf-8")
    concernes: dict[str, list[str]] = {}
    for pid, p in personnes.items():
        for pr in _preuves_de(p):
            concernes.setdefault(pr, []).append(_lien(pid, personnes))
    for pr_id, pr in preuves.items():
        (dossier / "preuves" / f"{pr_id}.md").write_text(
            note_preuve(pr_id, pr, concernes.get(pr_id)), encoding="utf-8")

    (dossier / "Arbre.canvas").write_text(
        json.dumps(canevas(personnes), ensure_ascii=False, indent=1), encoding="utf-8")
    (dossier / ".obsidian" / "workspace.json").write_text(
        json.dumps(WORKSPACE, ensure_ascii=False, indent=1), encoding="utf-8")
    (dossier / "Accueil.md").write_text(
        "# Arbre vérifié de Clément\n\n"
        "- [[Arbre]] : l'arbre ascendant (canevas), ouvert au démarrage.\n"
        "- `personnes/` : une fiche par personne, avec ses parents et ses preuves.\n"
        "- `preuves/` : une fiche par acte.\n\n"
        "Ce dossier est généré par `outils/vers_obsidian.py` depuis `etat/`. Ne pas l'éditer à la main.\n",
        encoding="utf-8")
    return dossier


def ecrire(racine: Path) -> Path:
    etat = el.charger(Path(racine))
    return generer(etat.personnes, etat.preuves, Path(racine) / "obsidian")


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--racine", type=Path, default=Path(__file__).resolve().parents[1])
    args = ap.parse_args(argv)
    print(ecrire(args.racine))
    return 0


if __name__ == "__main__":
    sys.exit(main())
