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
- 2026-12-22 (sosa 104) : Saignelégier, registres paroissiaux au catalogue `…/search/catalog/koha:582644` ; baptêmes 1645-1852 = DGS 8095329 (`…/search/film/008095329`), images verrouillées à distance.
- 2026-12-22 (/chercher 142 mariage) : Gros-Fays, groupe 004933832 (991 images, n° global) : par année naissances, mariages, décès : 530 = 1811, 536 = 1812 (mariage), 538 = décès 1812, 541 = couverture AE Namur n° 698, 545 = table 1813-1822, 565 = naissances 1814. Champ « Image », puis « + » deux fois.
- 2026-12-22 (/chercher 142 décès) : Gros-Fays 004933832 : 860 = fin des années 1830, 875 = mariages 1841, 879-880 = décès 1841, 895 = table 1843. Autres groupes : 004933833 (1851-1870, 307 images) ; **registres paroissiaux 008189077 (1600-1796, 498 images)**.
- 2026-12-22 (/chercher 142-143 naissance) : Gros-Fays paroissial 008189077 (en français, ~2 images par an) : 387 = bapt. 1781-82, 390 = 1782-83, 400 = fin 1788-1789, 407 = 1792 ; 360 = sép. 1761, 420 = mariages années 1780, 440 = sép. 1783-84.
- 2026-12-25 (arbre, sosa 14) : ascendance lue sur `…/fr/tree/person/details/<ID>` (naissance, baptême, décès, parents et mariage des parents sur une seule page) ; `…/tree/pedigree/fanchart/<ID>` montre 7 générations. Ouvrir un onglet neuf toutes les 60 fiches environ, sinon il se fige.
- 2026-12-28 : Flandre-Orientale (cc=2138513), session ouverte, liens `pal:` de Prosapia redirigés vers l'ark. Encre pâle : style injecté `img{filter:brightness(.68) contrast(2.4)!important}`. Baaigem mariages 1796-1870 (463 images) : 179 = nov. 1821, 201 = fév. 1824.
