# Archives diocésaines de Trente (`adt-trento`)

> Fiche tenue par le technicien. Les chercheurs n'y écrivent pas : leurs `apprentissages` arrivent dans « Retours terrain » via `integrer.py`.

## Accès
- URL d'entrée : https://www.archiviodiocesano.trento.it/ (Cloudflare : défi JS pour `curl`, constaté le 2026-12-19) ; page de l'archive sur https://www.diocesitn.it/ (l'URL `/archivio-diocesano/` renvoie 404). Base `nati-trentino` : voir sa fiche.
- Sans compte : site vitrine oui ; **pas de registres paroissiaux numérisés consultables en ligne constatés**.
- Mode : Chrome requis pour la vitrine ; **images : inaccessible en ligne** (consultation sur place / sur demande).

## Couverture
- Archivio Diocesano Tridentino : fonds paroissiaux et copies des registres (baptêmes, mariages, décès, `matricole`, XVIᵉ s.-XXᵉ s.). Il a microfilmé les registres du diocèse ; ces films sont diffusés par FamilySearch (`familysearch`) en images limitées par la vie privée italienne, et ont servi à bâtir `nati-trentino`.
- Les inventaires des archives paroissiales sont sur le portail de la Province : https://www.cultura.trentino.it/archivistorici/ (séries « Copie delle matricole » 1826-…), HTML consultable, utile pour connaître cotes et lacunes (non testé par script ici).
- Les certificats d'état civil historiques se demandent via le site `nati-trentino` (« Certificati anagrafici »).

## Trouver un registre
1. Chercher la paroisse dans `cultura.trentino.it/archivistorici` (recherche par nom de paroisse, ex. « Sacco », « San Marco Rovereto ») pour la cote et les années conservées.
2. Pour l'acte lui-même : `familysearch` (images partielles), sinon demande de certificat/copie à l'archive (hors périmètre gratuit automatique).

## Forme des cotes et URL stables
- Inventaires : `https://www.cultura.trentino.it/archivistorici/inventari/esporta/<id>` (export HTML/PDF d'un inventaire).
- Pas d'URL d'image.

## Outils
- Aucun.

## Pièges
- Ne pas supposer que les registres sont en ligne : le niveau A passe par FamilySearch ou n'est pas atteignable ; sinon rester en B via `nati-trentino`.
- Les matricole = registres par paroisse ; les registres de l'ancienne paroisse de Rovereto (San Marco, naissances 1558-1953 d'après un inventaire) sont cités mais leur numérisation publique n'est pas établie.

## Exemple vérifié
**Constat seulement** : vitrine Cloudflare, pas de visionneuse. Entrée d'inventaire repérée par recherche web : https://www.cultura.trentino.it/archivistorici/inventari/esporta/2210093 (non lue ici). À confirmer dans Chrome : le contenu et la cote de la paroisse de Sacco (Rovereto) pour 1892.

## Retours terrain
