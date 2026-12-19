# Grand Mémorial — matricules de la Grande Guerre (`grandmemorial`)

> Fiche tenue par le technicien. Les chercheurs n'y écrivent pas : leurs `apprentissages` arrivent dans « Retours terrain » via `integrer.py`.

## Accès
- URL d'entrée : https://grandmemorial.culture.gouv.fr (**en service** le 2026-12-19). L'ancien domaine grandmemorial.org ne résout plus (DNS).
- Sans compte : oui, recherche libre.
- Mode : **Chrome requis** (le site exige JavaScript + cookies ; un `curl` ne renvoie qu'un message « requires JS enabled »). Les résultats sont dans l'URL (GET) : on peut ouvrir directement une URL de recherche dans son onglet. Niveau **B** (relevé, image non vue ; la cote du registre permet ensuite d'aller voir l'image chez les AD).

## Couverture
- Registres matricules des soldats français **classes 1887 à 1921**, agrégés depuis les bases des archives départementales (selon les départements : les résultats varient, un soldat peut manquer), des ANOM, du MAE, plus la base des Morts pour la France 14-18.
- Filtres de résultats : type de document (Mort pour la France 14-18 / Registre matricule), base de données (département).

## Trouver un registre
1. Ouvrir une URL du type  
   `https://grandmemorial.culture.gouv.fr/?nom=Dupin&prenoms=Louis+Fernand&annee_naissance_gte=1876&annee_naissance_lte=1876&op=Rechercher`  
   (autres paramètres : `commune_naissance`, `code_dept_naissance`, `classe_gte`, `classe_lte`, `dept`, `base`, `type`).
2. Dans l'onglet, lire la liste (`get_page_text` ou JS sur `main`) : naissance, classe, bureau de recrutement, commune, **cote du registre, matricule**.
3. Pour l'image : aller dans la base d'archives départementales du département (cote donnée), voir la fiche `ad51` / `ad02`.

## Forme des cotes et URL stables
- Exemple de cote : `1 R 1216`, matricule 545 (registre du bureau de Châlons-sur-Marne, classe 1896).
- URL stable : l'URL de recherche ci-dessus (pas de permalien de fiche relevé).

## Outils
- Aucun : site JavaScript (curl inutilisable) ; marche manuelle ci-dessus.

## Pièges
- Orthographe : cocher/ignorer « orthographe exacte » ; essayer variantes (Lefevre / Lefèvre) ; prénoms multiples tolérés.
- Un nom très courant renvoie des homonymes d'autres départements : filtrer par année de naissance et `code_dept_naissance`.
- Par ex. Ernest Alphonse Lefevre (Aisne, né 1878) ne ressort pas : les 9 résultats pour « Lefevre Ernest Alphonse » sont des homonymes (Calvados, Eure…) ; ne rien en déduire (absence de couverture de l'Aisne dans ce cas).
- Cookies : le bandeau n'a pas eu besoin d'être touché.

## Exemple vérifié
Piste C (rien à conclure) : **Louis Fernand Dupin**, né en 1876 à Reims (Marne), classe 1896, bureau de recrutement de Châlons-sur-Marne, résidence Suippes (Marne), **registre 1 R 1216, matricule 545** — 1 résultat, trouvé le 2026-12-19 avec l'URL ci-dessus. Niveau B.

## Retours terrain
- 2026-12-19 (T0003) : Grand Mémorial : Roch Georges Gaston Arsène (Charquemont 1895, classe 1915, bureau de Belfort, 1_r_438 matricule 2344) ; le lien externe ouvre directement la visionneuse AD90 (Territoire de Belfort) sur la bonne vue, après acceptation des conditions de réutilisation. Les conscrits de l'arrondissement de Montbéliard relèvent de Belfort.
