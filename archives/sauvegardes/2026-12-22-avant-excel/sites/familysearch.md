# FamilySearch (`familysearch`)

> Fiche tenue par le technicien. Les chercheurs n'y écrivent pas : leurs `apprentissages` arrivent dans « Retours terrain » via `integrer.py`.

## Accès
- URL d'entrée : https://www.familysearch.org/en/search/ ; collection Trentin : https://www.familysearch.org/search/collection/1430983 ; catalogue : https://www.familysearch.org/search/catalog/594056.
- Sans compte : **non**. Constaté le 2026-12-19 : la page de collection est lisible (métadonnées), mais le catalogue renvoie la page de connexion et la recherche/visionneuse exige un compte gratuit. `debloquer_par: connexion_familysearch`.
- Mode : **connexion requise** (Chrome, session de Clément connectée). Pas d'API publique sans jeton.

## Couverture
- « Italy, Trento, Diocesi di Trento, Catholic Church Records, 1548-1937 » : ~1,98 M d'enregistrements indexés (~5,6 M de personnes), baptêmes/mariages/décès, confirmations, stati delle anime, processetti ; index de baptêmes partiel 1567-1911 ; ~86 900 images seulement (restrictions italiennes de vie privée). Latin et italien.
- Catalogue « Registri ecclesiastici di Trento (Trento), 1548-1923 » : films par paroisse, certains en images en ligne, d'autres seulement en centre FamilySearch.

## Trouver un registre
Une fois Clément connecté (à confirmer dans Chrome) :
1. Recherche d'index : collection 1430983 → nom, lieu (Rovereto / Sacco), année → fiche d'index (niveau B), avec lien vers l'image si disponible.
2. Sinon catalogue → lieu « Trento, Rovereto » → film → icône d'appareil photo = images en ligne, clé = visionneuse limitée.
3. L'image donne le niveau A ; relever film/DGS et n° de vue.

## Forme des cotes et URL stables
- Index : `https://www.familysearch.org/ark:/61903/1:1:<id>` ; image : `https://www.familysearch.org/ark:/61903/3:1:<id>` (formes générales de FamilySearch, non vues ici pour le Trentin).

## Outils
- Aucun : connexion requise.

## Pièges
- Index limité : pas de baptême 1892 garanti ; essayer variantes orthographiques.
- Les images du Trentin sont une petite part de la collection ; un acte récent (XIXᵉ-XXᵉ) peut être restreint.

## Exemple vérifié
**Non vérifié** (connexion requise, Chrome non autorisé). Constaté : métadonnées de la collection 1430983 publiques. À tester : Olderico Filz, baptême 16 JUN 1892, Sacco (piste niveau C, rien à conclure).

## Retours terrain
- 2026-12-21 : session connectée, recherche directe `…/search/record/results?q.givenName=…&q.surname=…&f.collectionId=1430983`. L'image d'un baptême de Sacco 1920 n'est visible qu'en centre FamilySearch / bibliothèque affiliée.
- 2026-12-21 : Belgique (Namur) : images de l'état civil consultables connecté, via `…/records/images/search-results?place=<id>` (Gros-Fays = 6730979). Gros-Fays 1797-1850 : groupe 004933832, partie 3 (naissances 1814 : vues 134-136). Changer de vue par le champ « Image ».
