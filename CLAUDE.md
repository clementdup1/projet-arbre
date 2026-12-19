# Projet arbre vérifié

Arbre **ascendant** de Clément, chaque lien parent → enfant appuyé sur un acte en accès libre.
Depuis le 2026-12-19, la recherche est faite par un **moteur Python** qui interroge les index
(conception : `docs/specs/2026-12-19-refonte-index-design.md`). Il n'y a plus d'orchestrateur ni d'agents.

## Lancer

```bash
python3 outils/chercher.py --etat            # où en est la file
python3 outils/chercher.py                   # passe gratuite : index par script (MatchID, Nati in Trentino, Agatha)
python3 outils/chercher.py --chrome          # + FamilySearch/Geneanet via Claude in Chrome (consomme des tokens)
python3 outils/chercher.py --couts           # ce que les appels à Claude ont coûté
```
Options : `--personnes N` (défaut 20), `--budget 2` ($ max par passe), `--seulement P0029`, `--reprendre-pauses`, `--a-blanc`.
Dans une session Claude Code : `/recherche [options]`.

Résultat : `rapports/recherche.md` (liens trouvés, pauses, conflits, ce que Clément doit faire), `arbre/arbre_verifie.ged`.

## Règles (Clément, 2026-12-19)

- On fait confiance aux index : un relevé qui nomme les parents, rattaché sans ambiguïté, entre dans l'arbre
  (niveau B ; confiance `forte` si deux actes distincts concordent). Sans index → la personne passe en pause
  (`pause_sans_index`) ; la lecture des registres viendra dans une phase 2.
- Branches belge (De Groote) et italiennes (Filz, Bisoffi) : jamais fondées sur MyHeritage ni l'Excel.
- Gratuit uniquement. `data/` en lecture seule. Jamais d'identifiants saisis par l'IA.
- En cas de désaccord, l'acte gagne ; un conflit avec un parent déjà en place n'est jamais écrasé (rapport).

## Si tu es Claude dans ce projet

- Ne refais pas la recherche à la main : lance le moteur, lis `rapports/recherche.md`, résume en quelques lignes.
- Ne lis pas `travail/index/*.json` ni `etat/*.json` en entier (gros fichiers) : utilise `--etat` ou `jq`/`grep`.
- Pour améliorer le moteur : `outils/moteur/` (noms, index, claude_cli, moteur), tests `python3 -m pytest outils/tests -q -m "not reseau"`.

## Carte

| Chemin | Contenu |
|---|---|
| `etat/personnes.json`, `preuves.json` | l'arbre et ses sources (vérité) |
| `etat/recherches.json` | statut de recherche par personne (`a_chercher`, `trouve`, `attente_chrome`, `pause_sans_index`, `pause_homonymes`, `a_reessayer`) |
| `travail/index/` | réponses des index en cache (jamais réinterrogées) |
| `etat/couts.jsonl` | coût de chaque appel à Claude |
| `outils/sources/` | accès aux archives (matchid, nati_trentino, arch_be, ad25, ad59) |
| `archives/ancien-systeme/` | ancien système : agents, commandes, règles, fiches de sources (utiles pour la phase 2), plan et conception |
