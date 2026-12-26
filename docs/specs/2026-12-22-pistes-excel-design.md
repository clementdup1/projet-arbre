# Pistes de l'arbre Excel de Laurent Dupin (2026-12-22)

## But
Les dates et lieux de l'Excel (`data/Arbre Généalogique Laurent DUPIN_ version 1 - 03-2021.xlsx`) servent de première
piste pour trouver vite le bon registre. Ce ne sont jamais des preuves.

## Décisions de Clément
- Les ancêtres que l'Excel connaît et pas le registre deviennent de nouvelles fiches, source « arbre tiers » (niveau C, **rose**).
  Clément les vérifie ensuite en cherchant les actes.
- **Ascendants directs seulement** : ni frères et sœurs, ni descendants.
- Branche belge (De Groote) : ajoutée aussi, en rose (décision du 2026-12-22, remplace la consigne du 2026-12-19).
- Branche italienne (sosas 14, 15 et au-dessus) : laissée de côté, `sans_excel` dans `registre/elagage.json`.

## Approches
1. Réparer le GEDCOM converti : liens faux dans des branches entières, couleurs et cases perdues. Écarté.
2. **Lire l'Excel directement et suivre le trait depuis des ancêtres déjà identifiés (retenu).** Contrôlable, case citée.
3. Saisie à la main : sûre mais longue.

## Règles
- Point de départ : une case dont le nom et au moins une date concordent avec une fiche (2 ans près, aucune date contradictoire).
- Parents retenus si : trait relié, père du même nom que l'enfant, âges plausibles, un seul couple possible. Sinon → doute, rien n'est écrit.
- Parent seul au prénom féminin = mère (enfant naturel), jamais père.
- Fiche existante : un événement `manquant` est rempli (rose) ; un événement `a_verifier` différent ne reçoit qu'une note
  « Piste Excel » ; `verifie`, `releve` et `famille` ne sont pas touchés.
- Personne déjà présente sous un autre sosa (implexe) : pas de doublon, signalée.
- Deux époux aux dates strictement identiques : note d'avertissement (copier-coller probable).
- Chaque source cite la feuille, la case et la couleur de validation de Laurent.

## Réalisation
`outils/registre/excel.py` (bibliothèque standard seule) ; commande `arbre.py excel` : aperçu ; `--appliquer` : écrit par `appliquer()`.
Relancer la commande n'ajoute rien deux fois. Tests : `outils/tests/test_excel.py`.
