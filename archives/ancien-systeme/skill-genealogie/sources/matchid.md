# MatchID — décès INSEE depuis 1970 (`matchid`)

> Fiche tenue par le technicien. Les chercheurs n'y écrivent pas : leurs `apprentissages` arrivent dans « Retours terrain » via `integrer.py`.

## Accès
- URL d'entrée : https://deces.matchid.io (interface) ; API : `https://deces.matchid.io/deces/api/v1/search`
- Sans compte : oui, gratuit, sans clé.
- Mode : **script (API JSON)**. Niveau de preuve **B** (relevé, image non vue).

## Couverture
- Fichier INSEE des décès : personnes décédées **depuis 1970** (France et étrangers nés en France). Donne nom, prénoms, sexe, date et lieu de naissance, date et lieu de décès, **n° d'acte de décès**. Ne nomme PAS les parents.
- Utile pour : dater/localiser le décès d'un parent ou d'un grand-parent mort après 1970, confirmer le lieu de naissance, retrouver le n° d'acte (l'acte se demande à la mairie du lieu de décès).

## Trouver un registre
Pas de registre : c'est un index. Chercher par nom + prénom + date de naissance exacte.
1. Script : `python3 outils/sources/matchid.py Dupin Pierre 29/01/1910`.
2. Ou interface : https://deces.matchid.io puis le formulaire (nom, prénom, date de naissance).

## Forme des cotes et URL stables
- Exemple de cote : « fichier INSEE 1999, ligne 510856, acte n° 470 » (champs `source`, `sourceLine`, `certificateId`).
- URL stable : `https://deces.matchid.io/id/<id>` (l'`id` est dans la réponse API, ex. `OSA0-OpHlX7L`).

## Outils
- `outils/sources/matchid.py` : `chercher(nom, prenom, naissance, taille)` et CLI. `naissance` au format **`JJ/MM/AAAA`** (ou `AAAA`). Sortie : une ligne JSON par personne (naissance, décès, acte, url, niveau B). Pause de 1 s avant chaque appel.
- Test : `python3 -m pytest outils/tests/sources -q -m reseau -k matchid`.

## Pièges
- `birthDate=19100129` est refusé (« invalid birthDate ») : utiliser `29/01/1910`.
- La recherche est floue : vérifier que prénoms, date et lieu correspondent (score dans la réponse API), homonymes possibles sans date de naissance.
- Aucun parent dans la base : ne prouve jamais une filiation, seulement l'état civil de la personne.
- curl direct fonctionne avec un User-Agent quelconque ; pas de bot-protection constatée.

## Exemple vérifié
Piste C (rien à conclure sur l'arbre) : Pierre Fernand Dupin, né 29/01/1910 à Châlons-sur-Marne, **décédé le 14/09/1999 à Châlons-sur-Marne (Châlons-en-Champagne), acte de décès n° 470, 89 ans** ; fichier INSEE 1999, ligne 510856 ; https://deces.matchid.io/id/OSA0-OpHlX7L. Trouvé le 2026-12-19 par `matchid.py Dupin Pierre 29/01/1910`. De même Albertine Yvonne Lefevre, née 19/02/1912 à Fresnes-en-Tardenois, décédée 20/02/2004 à Châlons-sur-Marne, acte n° 91 (`matchid.py Lefevre Albertine 19/02/1912`).

## Retours terrain
- 2026-12-19 (T0003) : Michel Armand Roch : deces 05/11/2007 Montbeliard, acte 806 (id 1YEReT1UC-g_), naissance 12/02/1930 Valentigney confirmee comme releve B de l'etat civil de la personne ; aucun parent.
- 2026-12-19 (T0002) : Marie Cécile Juliette Emma De Groote trouvée (matchid.py De\ Groote Marie 30/03/1950) : la recherche retourne aussi des homonymes d'autres personnes, filtrer par date et lieu. Aucun parent dans le fichier INSEE.
- 2026-12-19 (T0004) : Pas de résultat pour les décès avant 1970 ni pour les personnes vivantes ; ne nomme jamais les parents.
- 2026-12-19 (T0002) : Julien Oscar De Groote (prétendu né 1910 en Belgique, mort 12/09/1989 Charmes 02) absent du fichier INSEE sous De Groote/Degroote avec date de décès ou de naissance ; l'API accepte lastName, firstName, birthDate, deathDate, q (format JJ/MM/AAAA).
- 2026-12-19 (T0004) : Filz Natale (° 22/12/1931 Vieux-Charmont, † 22/02/1982 Sausheim) est trouvé ; pas Olderico ni Amelia.
- 2026-12-19 (T0004) : Filz Natale (° 22/12/1931 Vieux-Charmont, † 22/02/1982 Sausheim) est trouvé ; pas Olderico ni Amelia.
