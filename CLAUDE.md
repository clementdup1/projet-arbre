# Projet arbre

Arbre **ascendant** de Clément (ascendants directs seulement). Pour chaque ancêtre : dates, lieux et justificatifs
(actes de naissance, mariage, décès, fiche matricule ; la presse plus tard). Pour l'instant : archives françaises.

**Le registre (`registre/`) est la référence.** Une fiche JSON par ancêtre, numérotée par sosa. Il a été créé depuis
l'export MyHeritage du 2026-12-19 (`data/76b6hq_…_A.ged`) et les actes déjà vus par l'ancien projet.
Claude est un **assistant à la demande** : pas de recherche automatique, sauf quand Clément lance `/salve`.

## Commandes

| | |
|---|---|
| `python3 outils/arbre.py stats` | état général |
| `python3 outils/arbre.py vue --ouvrir` | `arbre/arbre.html`, régénéré après chaque modification : éventail (qui chercher, quelle commande lancer), arbre entier, croisements de branches, blocages (où la recherche est arrêtée et pourquoi) |
| `python3 outils/arbre.py vue --ouvrir --carte` | carte animée des déplacements (`arbre/carte.html`) ; ce qui n'est pas prouvé est en pointillés et peut être masqué |
| `npx wrangler deploy` | met en ligne la version à partager (Cloudflare, `wrangler.jsonc`) ; reconstruit d'abord `site/` par `arbre.py site` : vivants masqués, sans notes ni commandes ; accès par clé familiale (`outils/site/connexion.mjs`, secret Cloudflare `CLE_FAMILLE`, ne jamais l'afficher) |
| `python3 outils/arbre.py croisement 306 310 --raison "…"` | déclare que deux sosas sont la même personne (`--statut probable`, `--retirer`) ; alimente la vue Croisements |
| `python3 outils/arbre.py blocage 105 naissance --raison hors_ligne --detail "…"` | note pourquoi un acte est bloqué (`--zone 62` pour un site entier, `--retirer` ; sans argument : résumé) ; raisons dans `registre/REGLES.md` ; alimente la vue Blocages |
| `python3 outils/arbre.py fiche 32` | fiche d'un ancêtre |
| `python3 outils/arbre.py manques` | actes à trouver, les plus faciles d'abord (`--gen-max`, `--dep`, `--evenement`, `--jusqua`, `--tous-pays`) |
| `python3 outils/arbre.py maj modif.json` | seule façon de modifier une fiche (format : `registre/REGLES.md`) |
| `python3 outils/arbre.py lieux --a-revoir` | lieux normalisés et variantes |
| `python3 outils/arbre.py gedcom` | régénère `arbre/arbre.ged` |
| `python3 outils/arbre.py elaguer 10 --raison "…"` | coupe une branche (fiches rangées dans `archives/elagage/`, protégée des réimports) |
| `python3 outils/arbre.py importer X.ged` | réimporte un export MyHeritage sans rien perdre |
| `python3 outils/arbre.py excel` | pistes de l'arbre Excel de Laurent (ascendants, en rose, jamais une preuve) ; aperçu et doutes, `--appliquer` pour écrire |
| `/salve` | Opus mène la recherche sur tout l'arbre, en autonomie : il choisit quoi chercher et fait lire les actes par des agents Sonnet (arrêt à 81 % d'utilisation hebdomadaire) ; méthode dans `.claude/skills/salve/` |
| `/manques`, `/chercher 32 naissance`, `/lire image.jpg 32`, `/ajouter …` | commandes Claude Code |

## Si tu es Claude dans ce projet

- Lis `registre/REGLES.md` avant toute modification ; montre la modification à Clément avant de l'appliquer.
- N'ouvre jamais plusieurs fiches JSON ni `registre/lieux.json` en entier : utilise `arbre.py fiche` / `manques`.
- Une tâche = une personne, un acte. Navigateur : texte d'abord, une capture zoomée sur l'acte, plafond 30 actions.
- Gratuit uniquement, jamais d'identifiants saisis, `data/` en lecture seule.

## Carte

| Chemin | Contenu |
|---|---|
| `registre/personnes/` | fiches des ancêtres (`0032-dupin-paul-emile.json`) |
| `registre/lieux.json`, `lieux_alias.json` | lieux normalisés ; corrections manuelles des libellés |
| `registre/archives.json`, `registre/sites/` | site d'archives par département et son mode d'emploi |
| `registre/a_trancher.md` | écarts MyHeritage / actes à trancher par Clément |
| `registre/croisements.json` | personnes présentes à deux numéros sosa (écrit par `arbre.py croisement`) |
| `registre/blocages.json` | actes et sites bloqués, avec la raison (écrit par `arbre.py blocage`) |
| `outils/arbre.py`, `outils/registre/` | outil du registre (sans IA), modèles des pages web dans `outils/registre/pages/` ; tests : `python3 -m pytest outils/tests -q -m "not reseau"` |
| `outils/salve/` | outils de `/salve` ; fichiers de travail dans `.salve/` (hors git) |
| `outils/sources/` | scripts d'accès à quelques archives (AD25 images, AD59, Agatha, Nati in Trentino) |
| `archives/ancien-systeme/` | ancien projet (agents, moteur automatique, état et rapports) — ne plus utiliser |
