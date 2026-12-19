# Portale Antenati (`antenati`)

> Fiche tenue par le technicien. Les chercheurs n'y écrivent pas : leurs `apprentissages` arrivent dans « Retours terrain » via `integrer.py`.

## Accès
- URL d'entrée : https://antenati.cultura.gov.it/ (recherche de registres : `/search-registry/`, de personnes : `/search-nominative/`, archives : `/archivio/`).
- Sans compte : oui (consultation libre).
- Mode : **Chrome requis** pour le Trentin, voire inaccessible pour l'instant : voir ci-dessous.

## Couverture
- Antenati = registres d'état civil (napoléonien, restauration, Italie unie) des Archives d'État. **Trentin : page « Archivio di Stato di Trento » (`/archivio/archivio-di-stato-di-trento/`, `/archivio/state-archives-of-trento/?lang=en`) avec numérisation indiquée « Scheduled » (prévue) d'après un résultat de recherche** (page non lisible par WebFetch : 403 ; à reconfirmer dans Chrome). Les registres paroissiaux/civils du Trentin sous régime autrichien (avant 1924) sont gardés par les paroisses et le diocèse, pas aux Archives d'État. Une mention d'un état civil napoléonien de Rovereto 1811-1814 existe, rattachée à tort ou non à une autre page : à vérifier.
- Pour le Trentin, attendre peu de résultats ; utiliser `adt-trento` et `familysearch`.

## Trouver un registre
1. `/search-registry/?localita=Rovereto` (filtre Archivio, Località, Tipologia, Anno), ou menu Archivi → Archivio di Stato di Trento.
2. Ouvrir un registre : visionneuse IIIF JavaScript (numéro de vue, zoom).
3. Recherche nominative `/search-nominative/` : index partiel, seulement pour des registres indexés.
4. **Constaté le 2026-12-19** : le backend de recherche répond une page vide (HTTP 200, 0 octet) ; l'HTML contient le commentaire `<!-- ERROR -->` d'un Solr interne indisponible, y compris pour des pages `/ark:/12657/an_ua…/`. Réessayer plus tard.

## Forme des cotes et URL stables
- Permalien d'unité : `https://antenati.cultura.gov.it/ark:/12657/an_ua<id>/` (registre) ; vue d'image : `…/ark:/12657/an_ua<id>/<code vue>` (forme connue de l'usage général, non revérifiée ici).
- Manifeste IIIF : sur `dam-antenati.cultura.gov.it` ; **Cloudflare renvoie 403 aux scripts** (constaté pour `dam-antenati` et `iiif-antenati`). Un outil IIIF par script n'est donc pas possible sans navigateur ; depuis Chrome, le manifeste peut être récupéré via `read_network_requests`.

## Outils
- Aucun (accès script bloqué, couverture du Trentin non confirmée).

## Pièges
- Pages vides côté serveur quand le Solr est en panne ; ce n'est pas une absence de données.
- Ne pas confondre Archivio di Stato di Trento (état civil italien, essentiellement après 1924) et archives paroissiales.

## Exemple vérifié
**Non obtenu** : aucun registre du Trentin consultable constaté. Constaté : la page de l'Archivio di Stato di Trento existe sur Antenati avec numérisation « prévue » ; `/search-registry/?localita=Rovereto` renvoie une erreur serveur ; les hôtes d'images sont derrière Cloudflare (403). À confirmer dans Chrome : présence ou non de registres Trento, puis relever un permalien `ark`.

## Retours terrain
