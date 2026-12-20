# Registre local de l'arbre, Claude en assistant (2026-12-20)

Remplace la recherche automatique (orchestrateur puis moteur d'index), jugée coûteuse et peu efficace :
le moteur a dépensé ~200 000 tokens par personne via Chrome pour quelques liens.

## Décisions de Clément
- Le registre local devient la référence ; MyHeritage ne sert qu'au départ (export du 2026-12-19).
- Ascendants directs seulement. Pour chaque ancêtre : dates, lieux, justificatifs — naissance, mariage, décès,
  registre militaire (fiches matricules) ; la presse dans un second temps.
- Archives françaises d'abord. MatchID abandonné.
- L'IA seulement à la demande : ajouter des entrées, chercher un acte précis avec Claude in Chrome.

## Conception
- `registre/personnes/NNNN-nom-prenoms.json` : une fiche par ancêtre (sosa). Événements avec date, lieu normalisé,
  statut calculé (`verifie` acte vu / `releve` index / `a_verifier` MyHeritage / `manquant`) et sources.
  Indices MyHeritage (textes de relevés exportés) gardés comme pistes.
- Lieux normalisés (`registre/lieux.json`) : variantes regroupées par commune + département ; corrections dans `lieux_alias.json`.
- `outils/arbre.py` (sans IA) : stats, fiche, manques (priorité aux actes dont date et lieu sont connus, en ligne avant 1925),
  maj (seule voie d'écriture, validée), lieux, gedcom, importer (réimport sans perte).
- Commandes Claude Code : `/manques`, `/chercher <sosa> <événement>`, `/lire`, `/ajouter` ; une personne et un acte par tâche,
  navigateur en texte d'abord, une capture zoomée, plafond 30 actions ; toute modification montrée à Clément avant `maj`.

## Approches écartées
- Garder MyHeritage comme référence (le registre ne serait qu'une couche de sources) : MyHeritage ne fusionne pas les
  GEDCOM réimportés, et Clément n'a plus le premium.
- Moteur automatique amélioré : la France du XIXᵉ n'a pas d'index gratuits interrogeables par script.
