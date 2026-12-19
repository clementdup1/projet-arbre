"""Appels à Claude Code en mode non interactif (`claude -p`), réduits au strict minimum.

- prompt système remplacé (pas le prompt de Claude Code), aucun outil intégré ;
- lancé depuis un dossier vide : ni CLAUDE.md, ni skills, ni agents du projet ;
- sortie JSON validée par un schéma ; coût et tokens journalisés dans etat/couts.jsonl.
L'éclaireur ajoute seulement les outils de Claude in Chrome nécessaires pour lire des pages.
"""
from __future__ import annotations

import json
import os
import shutil
import subprocess
import time
from pathlib import Path

DOSSIER_VIDE = Path.home() / ".cache" / "projet-arbre-claude"

OUTILS_CHROME = [
    "mcp__claude-in-chrome__tabs_context_mcp", "mcp__claude-in-chrome__tabs_create_mcp",
    "mcp__claude-in-chrome__tabs_close_mcp", "mcp__claude-in-chrome__navigate",
    "mcp__claude-in-chrome__get_page_text", "mcp__claude-in-chrome__find",
    "mcp__claude-in-chrome__form_input", "mcp__claude-in-chrome__computer",
]
CHROME_INTERDITS = [
    "mcp__claude-in-chrome__javascript_tool", "mcp__claude-in-chrome__gif_creator",
    "mcp__claude-in-chrome__upload_image", "mcp__claude-in-chrome__file_upload",
    "mcp__claude-in-chrome__read_network_requests", "mcp__claude-in-chrome__read_console_messages",
]


class ClaudeErreur(Exception):
    pass


def binaire() -> str:
    b = os.environ.get("CLAUDE_BIN") or shutil.which("claude")
    if not b:
        raise ClaudeErreur("commande `claude` introuvable (installer Claude Code ou définir CLAUDE_BIN)")
    return b


def commande(prompt: str, schema: dict, systeme: str, modele: str, max_tours: int,
             chrome: bool = False, budget_usd: float | None = None) -> list[str]:
    cmd = [binaire(), "-p", prompt, "--output-format", "json", "--json-schema", json.dumps(schema),
           "--model", modele, "--system-prompt", systeme, "--max-turns", str(max_tours),
           "--no-session-persistence", "--setting-sources", "project", "--tools", "",
           "--permission-mode", "dontAsk"]
    if budget_usd:
        cmd += ["--max-budget-usd", f"{budget_usd:.2f}"]
    if chrome:
        cmd += ["--chrome", "--allowedTools", ",".join(OUTILS_CHROME),
                "--disallowedTools", ",".join(CHROME_INTERDITS)]
    else:
        cmd += ["--strict-mcp-config"]
    return cmd


def appeler(prompt: str, schema: dict, systeme: str, *, modele: str = "sonnet", max_tours: int = 3,
            chrome: bool = False, budget_usd: float | None = None, journal: Path | None = None,
            etiquette: str = "", delai: int = 600) -> tuple[dict | None, dict]:
    """Renvoie (sortie structurée ou None, mesures {cout_usd, tokens_entree, tokens_sortie, tours, erreur})."""
    DOSSIER_VIDE.mkdir(parents=True, exist_ok=True)
    cmd = commande(prompt, schema, systeme, modele, max_tours, chrome, budget_usd)
    debut = time.time()
    try:
        r = subprocess.run(cmd, cwd=DOSSIER_VIDE, capture_output=True, text=True, timeout=delai)
        sortie = r.stdout.strip()
        donnees = json.loads(sortie[sortie.find("{"):]) if "{" in sortie else {}
        erreur = None if r.returncode == 0 and not donnees.get("is_error") else (
            donnees.get("result") or r.stderr.strip()[-300:] or f"code {r.returncode}")
    except subprocess.TimeoutExpired:
        donnees, erreur = {}, f"délai dépassé ({delai} s)"
    except (json.JSONDecodeError, OSError) as e:
        donnees, erreur = {}, f"{type(e).__name__}: {e}"
    usage = donnees.get("usage") or {}
    mesures = {
        "etiquette": etiquette, "modele": modele, "chrome": chrome,
        "cout_usd": round(float(donnees.get("total_cost_usd") or 0), 4),
        "tokens_entree": int(usage.get("input_tokens") or 0) + int(usage.get("cache_read_input_tokens") or 0)
                         + int(usage.get("cache_creation_input_tokens") or 0),
        "tokens_sortie": int(usage.get("output_tokens") or 0),
        "tours": donnees.get("num_turns"), "duree_s": round(time.time() - debut, 1), "erreur": erreur,
        "le": time.strftime("%Y-%m-%d %H:%M"),
    }
    if journal:
        journal.parent.mkdir(parents=True, exist_ok=True)
        with open(journal, "a", encoding="utf-8") as f:
            f.write(json.dumps(mesures, ensure_ascii=False) + "\n")
    structure = donnees.get("structured_output")
    if structure is None and not erreur and isinstance(donnees.get("result"), str):
        try:  # repli : JSON rendu en texte
            t = donnees["result"]
            structure = json.loads(t[t.find("{"):t.rfind("}") + 1])
        except (ValueError, json.JSONDecodeError):
            structure = None
    return structure, mesures


# ---------------------------------------------------------------- éclaireur (index FamilySearch / Geneanet)

ROLES = ["enfant", "pere", "mere", "defunt", "conjoint", "epoux", "epouse",
         "pere_epoux", "mere_epoux", "pere_epouse", "mere_epouse"]

SCHEMA_ECLAIREUR = {
    "type": "object",
    "properties": {
        "statut": {"type": "string", "enum": ["ok", "rien", "connexion_requise", "bloque"]},
        "note": {"type": "string"},
        "actes": {"type": "array", "maxItems": 10, "items": {
            "type": "object",
            "properties": {
                "source": {"type": "string", "enum": ["familysearch", "geneanet"]},
                "type": {"type": "string", "enum": ["naissance", "mariage", "deces"]},
                "date": {"type": "string"}, "lieu": {"type": "string"},
                "collection": {"type": "string"}, "url": {"type": "string"},
                "personnes": {"type": "array", "items": {
                    "type": "object",
                    "properties": {"role": {"type": "string", "enum": ROLES}, "nom": {"type": "string"},
                                   "prenoms": {"type": "string"}, "age": {"type": "string"},
                                   "lieu": {"type": "string"}},
                    "required": ["role", "nom", "prenoms"]}},
            },
            "required": ["source", "type", "date", "lieu", "personnes"]}},
    },
    "required": ["statut", "actes"],
}

SYSTEME_ECLAIREUR = """Tu es un éclaireur généalogique. Tu lis des INDEX d'actes en ligne avec le navigateur et tu rends du JSON.
Règles :
- Uniquement les index d'actes : FamilySearch « Documents historiques » (record search) et Geneanet « relevés / registres ».
  JAMAIS les arbres en ligne (Family Tree, arbres Geneanet) : ce ne sont pas des sources.
- Lis les pages en TEXTE (get_page_text, find). Pas de capture d'écran sauf si une page ne rend aucun texte.
- Un seul onglet, que tu crées au début et fermes à la fin. Au plus 10 actions de navigateur.
- Ne te connecte jamais, ne saisis aucun identifiant, n'accepte rien qui crée un compte. Page de connexion ou
  anti-robot non franchissable : statut « connexion_requise » ou « bloque » et tu t'arrêtes sur ce site.
- Ne recopie que ce que l'index affiche (dates, lieux, noms des parents, conjoint) ; n'invente rien, ne complète pas.
- Rends au plus 10 actes, ceux qui peuvent concerner la personne demandée (même incertains : le tri est fait ensuite)."""


def prompt_eclaireur(p: dict) -> str:
    from urllib.parse import quote
    lignes = [f"Personne : {p['prenoms']} {p['nom']} ({'homme' if p['sexe'] == 'M' else 'femme' if p['sexe'] == 'F' else 'sexe ?'})",
              f"Naissance : {p.get('date_naissance') or ''} entre {p['annee_min']} et {p['annee_max']}, vers {p.get('lieu') or 'lieu inconnu'}"]
    if p.get("conjoint"):
        c = p["conjoint"]
        lignes.append(f"Conjoint : {c['prenoms']} {c['nom']}")
    if p.get("enfant"):
        e = p["enfant"]
        lignes.append(f"Enfant : {e['prenoms']} {e['nom']}, né en {e.get('annee') or '?'} à {e.get('lieu') or '?'}")
    if p.get("indice"):
        lignes.append(f"Indice (non prouvé) : {p['indice']}")
    q = (f"https://www.familysearch.org/search/record/results?count=20&q.givenName={quote(p['prenoms'])}"
         f"&q.surname={quote(p['nom'])}&q.birthLikeDate.from={p['annee_min']}&q.birthLikeDate.to={p['annee_max']}")
    if p.get("lieu"):
        q += f"&q.birthLikePlace={quote(p['lieu'].split(',')[0])}"
    if p.get("conjoint"):
        q += f"&q.spouseGivenName={quote(p['conjoint']['prenoms'])}&q.spouseSurname={quote(p['conjoint']['nom'])}"
    g = (f"https://www.geneanet.org/fonds/individus/?go=1&nom={quote(p['nom'])}&prenom={quote(p['prenoms'].split()[0] if p['prenoms'] else '')}"
         f"&type_periode=between&from={p['annee_min']}&to={p['annee_max'] + 60}")
    lignes += ["", "But : trouver dans les index son acte de naissance (ou baptême), de mariage et de décès, surtout ceux qui nomment ses parents.",
               f"1. FamilySearch : {q}",
               "   (si la liste est vide, refais une recherche plus large sans le lieu ; ouvre au plus 3 fiches pour lire les parents)",
               f"2. Geneanet, seulement si FamilySearch n'a rien donné : {g}",
               "Rends le JSON demandé."]
    return "\n".join(lignes)


def eclaireur(p: dict, journal: Path, budget_usd: float = 0.8, modele: str = "sonnet") -> tuple[dict | None, dict]:
    return appeler(prompt_eclaireur(p), SCHEMA_ECLAIREUR, SYSTEME_ECLAIREUR, modele=modele, max_tours=16,
                   chrome=True, budget_usd=budget_usd, journal=journal, etiquette=f"eclaireur {p['pid']}", delai=900)


# ---------------------------------------------------------------- arbitrage d'homonymes (texte seul)

SCHEMA_ARBITRAGE = {
    "type": "object",
    "properties": {"choix": {"type": ["integer", "null"]}, "raison": {"type": "string"}},
    "required": ["choix", "raison"],
}

SYSTEME_ARBITRAGE = """Tu es un généalogiste prudent. On te donne une personne d'un arbre et des actes d'index candidats.
Choisis le numéro de l'acte qui concerne certainement CETTE personne (dates, lieux, conjoint, enfant cohérents).
Si plusieurs restent possibles ou si aucun ne convient, réponds choix = null. Raison en une phrase."""


def arbitrer(p: dict, candidats: list[dict], journal: Path) -> tuple[int | None, str, dict]:
    lignes = [f"Personne : {json.dumps({k: p.get(k) for k in ('nom', 'prenoms', 'sexe', 'annee_min', 'annee_max', 'lieu', 'conjoint', 'enfant')}, ensure_ascii=False)}",
              "Candidats :"]
    for i, a in enumerate(candidats):
        lignes.append(f"{i}: {a['type']} {a.get('date')} {a.get('lieu')} — {a.get('extrait') or a['personnes']}")
    sortie, mesures = appeler("\n".join(lignes), SCHEMA_ARBITRAGE, SYSTEME_ARBITRAGE, modele="haiku",
                              max_tours=2, budget_usd=0.05, journal=journal, etiquette=f"arbitrage {p['pid']}", delai=180)
    if not sortie:
        return None, mesures.get("erreur") or "pas de réponse", mesures
    choix = sortie.get("choix")
    if not isinstance(choix, int) or not 0 <= choix < len(candidats):
        choix = None
    return choix, sortie.get("raison", ""), mesures
