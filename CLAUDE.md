# Projet arbre vérifié

Construire l'arbre **ascendant** de Clément où **chaque lien parent → enfant est prouvé par un document en accès libre**.
L'arbre MyHeritage et l'Excel 2021 de Laurent (dans `data/`) ne sont que des pistes : on reconstruit, preuve à l'appui, le plus loin possible.
Le travail se fait par vagues : l'orchestrateur (session principale) lance des chercheurs, des vérificateurs indépendants et des techniciens.
Tout l'état est sur disque : on peut s'arrêter et reprendre à tout moment.
Conception : `docs/specs/2026-12-19-arbre-verifie-design.md`. Mise en place : `docs/plans/2026-12-19-arbre-verifie-mise-en-place.md`.

## Pour continuer

`/genealogie-reprendre` (après une coupure) ou `/genealogie-vague` (une vague de plus).

## Carte

| Dossier | Contenu |
|---|---|
| `data/` | entrées, **lecture seule** (GEDCOM MyHeritage, GEDCOM issu de l'Excel, liens de l'Excel) |
| `etat/` | **source de vérité** : `personnes.json`, `preuves.json`, `file_attente.json` |
| `travail/Txxxx/` | brouillons d'une tâche : `resultat.json`, `verification.json`, transcriptions, `essai-N/` |
| `arbre/arbre_verifie.ged` | **généré** depuis `etat/` par `outils/export_gedcom.py`, jamais édité à la main |
| `rapports/` | `divergences.md` (écarts avec MyHeritage), `bloquees.md` |
| `outils/` | scripts Python + tests (`python3 -m pytest outils/tests -q -m "not reseau"`) ; `outils/sources/` = accès aux archives |
| `.claude/skills/genealogie/` | `SKILL.md` (règles de preuve, déroulé, formats), `sources/*.md` (une fiche par source), `methodes/` |
| `.claude/agents/` | `chercheur`, `verificateur`, `verificateur-releve`, `technicien` |

Commandes : `python3 outils/etat.py resume | prochaine-vague --n 4 | marquer Txxxx statut [--motif M] | reinitialiser-en-cours`,
`python3 outils/integrer.py Txxxx` (ou `--bloquer Txxxx MOTIF`, ou `--acquerir Txxxx --pere "Prénoms/Nom" --mere "Prénoms/Nom" --note "…"` sur décision de Clément), `python3 outils/etat.py chercher NOM PRENOMS`, `python3 outils/reference.py Txxxx`, `python3 outils/pistes.py NOM PRENOM ANNEE`.

## Règles absolues

- **Gratuit uniquement.** Aucune API facturée, aucun abonnement.
- `data/` est en lecture seule.
- Seul `outils/integrer.py` écrit dans `etat/` (plus `init_etat.py` à l'amorçage et `etat.py marquer`). Les sous-agents n'écrivent que dans `travail/Txxxx/` (le technicien : `outils/sources/` et les fiches).
- Niveaux de preuve : **A** (image vue, `QUAY 3`), **B** (relevé, `QUAY 2`), **C** (piste, jamais une preuve).
- Confiance : `forte` | `moyenne` | `faible` ; `faible` n'entre jamais dans l'arbre. Un lien n'entre que si le vérificateur **confirme**.
- Statuts de tâche : `a_faire` | `en_cours` | `a_verifier` | `prouve` | `bloque` | `conflit`. Verdicts : `confirme` | `infirme` | `incertain` | `reference_a_corriger`.
- Personnes acquises (sans preuve, note `ACQUIS`) : Clément (sosa 1), Laurent Pierre Dupin (2), Isabelle Alice Amélie Roch (3), Michel Dupin (4), Marie-Cécile Juliette Emma De Groote (5), Michel Armand Roch (6), Claudine Pierrette Filz (7). Liens acquis sur décision de Clément (2026-12-19, `integrer.py --acquerir`) : Pierre Fernand Dupin (8) et Albertine Yvonne Lefèvre (9), parents de Michel Dupin. Olderico Guerrino Filz (14) et Amelia Bisoffi (15), parents de Claudine Pierrette Filz (même décision, 2026-12-19).
  Julien Oscar De Groote et Fernande Delsaux, parents de Marie-Cécile De Groote (même décision, 2026-12-19).
- Actes directs trop récents (non en ligne) : rouvrir la tâche avec `marquer Txxxx a_faire --motif chemin_inverse` (prouver les parents probables, puis redescendre par recensement, presse, actes des parents). En cas de désaccord, **l'acte gagne** ; l'écart va dans `rapports/divergences.md`.
- L'orchestrateur ne lit jamais de transcriptions ni de pages web ; les sous-agents renvoient 10 lignes au plus.
- Chrome : scripts d'abord ; un onglet par agent, fermé à la fin ; au plus 2 agents sur Chrome ; tout site utile à la recherche généalogique ou documentaire (presse, registres…), pages anti-robot franchissables par le navigateur comprises (Clément, 2026-12-19) ; lecture seule, jamais d'identifiants ni de paiement ; cliquer « Accepter » sur une page de conditions de réutilisation sans compte ni donnée personnelle est autorisé (Clément, 2026-12-19).
