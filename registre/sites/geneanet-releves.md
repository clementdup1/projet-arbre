# Geneanet — relevés et index gratuits (`geneanet-releves`)

> Fiche tenue par le technicien. Les chercheurs n'y écrivent pas : leurs `apprentissages` arrivent dans « Retours terrain » via `integrer.py`.

## Accès
- URL d'entrée : `https://www.geneanet.org/fonds/individus/?go=1&nom=<NOM>&prenom=<PRENOM>&place__0__=<COMMUNE>&type_periode=between&from=<AAAA>&to=<AAAA>`
- Sans compte : la **liste des résultats** est visible (nom, conjoint, collection, année, lieu). Le détail des relevés « Premium » (collections de partenaires comme Ancestry/CEGFC) est **masqué** (champs « Xxxx ») : inexploitable sans abonnement, donc interdit au projet. Aucun accès script : `curl` reçoit une page Cloudflare 403 ; Chrome seulement. Si Chrome est connecté au compte de Clément, la session peut changer ce qui s'affiche : se fier à ce que montre la page, pas à une hypothèse.
- Mode : Chrome requis (résultats) ; images d'archives parfois ouvertes (voir ci-dessous).

## Ce qui vaut quoi
- **Niveau C (piste)** : « Arbres en ligne » (« Arbre de … »). Jamais une preuve.
- **Piste de localisation** : une ligne « Archives : Relevés de naissances Doubs », « Actes de mariages relevés par le CEGFC », « Recensement du département du Doubs » indique qu'un relevé existe, mais son contenu est Premium (masqué). Utile pour savoir qu'un acte existe, pas pour le citer.
- **Niveau A possible** : les images de « registres » (`/registres/view/<id>/<vue>`), notamment des registres matricules numérisés par des AD partenaires, sont affichées **sans compte** (le panneau « Noms page » et l'index demandent une connexion, pas l'image). Refuser les cookies (« Tout refuser ») ; lire l'image avec zoom. C'est une image d'archives vue : niveau A.
- **Niveau B** : seulement un relevé gratuit lisible qui cite un acte précis (date, lieu, cote). Aucun trouvé en Nord / Pas-de-Calais / Doubs lors de cette reconnaissance : les relevés de ces départements croisés étaient soit Premium soit des arbres.

## Couverture constatée
- Doubs : relevés Ancestry/CEGFC (naissances, mariages 1825-1900, recensements) = Premium ; Delsaux (Épinoy, 1880) : uniquement des arbres (7 résultats, 0 archive) ; Copin (Haynecourt) : non testé séparément.
- Associations gratuites du Nord / Pas-de-Calais : non identifiées avec certitude (sites testés injoignables) ; à rechercher au cas par cas.

## Trouver un registre
1. Recherche : formulaire ci-dessus (nom, prénom, commune sans accent possible, période). Filtre « Type de fonds : Archives » pour écarter les arbres.
2. Ouvrir un résultat « Archives » : `/cercles/view/<collection>/<id>` (relevé, souvent Premium) ou `/registres/view/<registre>/<vue>?individu_filter=<id>` (image).
3. Dans la visionneuse : refuser les cookies ; image au centre, n° de vue en bas ; zoom par l'outil `zoom` de Chrome.

## Forme des cotes et URL stables
- URL de vue : `https://www.geneanet.org/registres/view/1678227/407` = registre 1678227, vue 407/522 (titre de l'onglet : `[1 R 155] - Belfort … - Registres matricules | 1884`). Citer titre + cote + vue.

## Outils
Aucun (Cloudflare bloque les scripts ; marche manuelle ci-dessus).

## Pièges
- Ne pas confondre une ligne de relevé Premium masquée avec un relevé lisible.
- Les arbres répètent les mêmes erreurs (ex. dates à 1 jour près) : jamais de conclusion.
- L'image matricule de Belfort peut concerner un natif du Doubs (recrutement dans le Territoire de Belfort).

## Exemple vérifié
Piste (niveau C, rien à conclure) : Paul Léon Aimé Roch, né le 4 octobre 1864 à Charquemont. Recherche Geneanet (nom Roch, prénom Paul, Charquemont, 1864) → 18 résultats dont une ligne « Archives : Nos 1000-1503 », qui ouvre `https://www.geneanet.org/registres/view/1678227/407?individu_filter=40754191` : registre matricule `1 R 155` (Belfort, classe 1884), vue 407/522. Image vue le 2026-12-19, sans compte : fiche n° matricule 1394 au nom de Roch, « Paul Léon Aimé » (lecture), né le 4 octobre 1864 à Charquemont, canton de Maiche, Doubs, fils de Hippolyte Lucien et de Herminie Poncot [lecture partielle, à confirmer par un vérificateur]. Le relevé de naissances correspondant (`/cercles/view/colgnecac25n/130742`) est Premium, masqué.

## Retours terrain


## Geneanet Premium (2026-12-20)
Clément est abonné Premium et connecté dans son Chrome : les relevés collaboratifs, les index et les registres
numérisés réservés aux abonnés sont accessibles. Recherche : https://www.geneanet.org/fonds/individus/ (filtrer sur
« Relevés », « Registres », « Archives » ; ignorer « Arbres »). Ne jamais saisir d'identifiant.
- Astuce : ajouter `&with_variantes_nom=1&with_variantes_nom_conjoint=1` à l'URL de recherche fait sortir les variantes (« Chatelain » pour « Chatelin ») (2026-12-22).
- 2026-12-28, relevés du CEGFC (Besançon Ste-Madeleine), lisibles avec la session de Clément : `/cercles/view/colgnecmcegfcm/<id>` mariages, `…cegfcn/<id>` naissances, `…cegfcd/<id>` décès. Filtre : `&categories[0]=releves_collaboratifs&size=100`. Lire `document.body.innerText` entre « documents d'origine » et « Collection mise ». Une femme peut y porter le nom de son mari.
- 2026-12-28 : sans filtre de paroisse, les relevés CEGFC font aussi sortir `colgnecmcegfcdiv` (contrats de mariage notariés, origine des futurs, cote 3 E).
