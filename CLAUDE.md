# Projet arbre

Arbre **ascendant** de Clément (ascendants directs seulement). Pour chaque ancêtre : dates, lieux et justificatifs
(actes de naissance, mariage, décès, fiche matricule ; la presse plus tard). Pour l'instant : archives françaises.

**Le registre (`registre/`) est la référence.** Une fiche JSON par ancêtre, numérotée par sosa. Il a été créé depuis
l'export MyHeritage du 2026-12-19 (`data/76b6hq_…_A.ged`) et les actes déjà vus par l'ancien projet.
Claude est un **assistant à la demande** : pas de recherche automatique.

## Commandes

| | |
|---|---|
| `python3 outils/arbre.py stats` | état général |
| `python3 outils/arbre.py vue --ouvrir` | éventail cliquable (`arbre/arbre.html`, régénéré après chaque modification) : qui chercher et quelle commande lancer |
| `npx wrangler deploy` | met en ligne la version à partager (Cloudflare, `wrangler.jsonc`) ; reconstruit d'abord `site/` par `arbre.py site` : vivants masqués, sans notes ni commandes ; accès par clé familiale (`outils/site/connexion.mjs`, secret Cloudflare `CLE_FAMILLE`, ne jamais l'afficher) |
| `python3 outils/arbre.py fiche 32` | fiche d'un ancêtre |
| `python3 outils/arbre.py manques` | actes à trouver, les plus faciles d'abord (`--gen-max`, `--dep`, `--evenement`, `--jusqua`, `--tous-pays`) |
| `python3 outils/arbre.py maj modif.json` | seule façon de modifier une fiche (format : `registre/REGLES.md`) |
| `python3 outils/arbre.py lieux --a-revoir` | lieux normalisés et variantes |
| `python3 outils/arbre.py gedcom` | régénère `arbre/arbre.ged` |
| `python3 outils/arbre.py elaguer 10 --raison "…"` | coupe une branche (fiches rangées dans `archives/elagage/`, protégée des réimports) |
| `python3 outils/arbre.py importer X.ged` | réimporte un export MyHeritage sans rien perdre |
| `/manques`, `/chercher 32 naissance`, `/lire image.jpg 32`, `/ajouter …` | commandes Claude Code |

## Si tu es Claude dans ce projet

- Lis `registre/REGLES.md` avant toute modification ; montre la modification à Clément avant de l'appliquer.
- N'ouvre jamais plusieurs fiches JSON ni `registre/lieux.json` en entier : utilise `arbre.py fiche` / `manques`.
- Une tâche = une personne, un acte. Navigateur : texte d'abord, une capture zoomée sur l'acte, plafond 30 actions.
- Gratuit uniquement, jamais d'identifiants saisis, `data/` en lecture seule. Exception : Clément a Geneanet Premium (connecté dans son Chrome, 2026-12-20) — relevés et index à consulter d'abord pour cibler (voir `registre/REGLES.md`).

## Carte

| Chemin | Contenu |
|---|---|
| `registre/personnes/` | fiches des ancêtres (`0032-dupin-paul-emile.json`) |
| `registre/lieux.json`, `lieux_alias.json` | lieux normalisés ; corrections manuelles des libellés |
| `registre/archives.json`, `registre/sites/` | site d'archives par département et son mode d'emploi |
| `registre/a_trancher.md` | écarts MyHeritage / actes à trancher par Clément |
| `outils/arbre.py`, `outils/registre/` | outil du registre (sans IA) ; tests : `python3 -m pytest outils/tests -q -m "not reseau"` |
| `outils/sources/` | scripts d'accès à quelques archives (AD25 images, AD59, Agatha, Nati in Trentino) |
| `archives/ancien-systeme/` | ancien projet (agents, moteur automatique, état et rapports) — ne plus utiliser |
