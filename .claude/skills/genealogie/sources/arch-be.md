# Archives de l'État en Belgique — AGATHA (`arch-be`)

> Fiche tenue par le technicien. Les chercheurs n'y écrivent pas : leurs `apprentissages` arrivent dans « Retours terrain » via `integrer.py`.

## Accès
- URL d'entrée : https://agatha.arch.be/en/ (`search.arch.be` redirige ici ; versions `/fr/`, `/nl/`, `/de/`). Trois moteurs : `/en/search/analyses/` (index de personnes, « Rechercher une personne »), `/en/search/genealogie/` (registres numérisés par commune, paroissiaux avant 1796, état civil 1796-1920), `/en/search/ead/` (inventaires).
- Sans compte : **index de personnes : oui, entièrement** (nom, prénom, rôle, lieu, année ; fiche de chaque acte avec parents, âges, métiers). **Liste des registres par commune : oui** (périodes, types). **Images : non, connexion requise** (« You must be connected to your account to view images » ; compte gratuit, inscription avec captcha, non faite).
- Mode : **script** pour l'index (niveau B) ; **connexion requise** pour voir l'image (niveau A).

## Couverture
- Index : plus de 42 millions de noms, 13 millions d'actes, saisis par des bénévoles et projets (champ `PROJECT_ID` : GEWVL = naissances Flandre-Occidentale, OVWVL = décès F.-Occ., HUVLB = mariages Brabant/Bruxelles, GENTBRUG = Gentbrugge, VISU = « DemoGen Visu » état civil 1796-… d'une partie de la Flandre-Orientale, GSU = relevés FamilySearch…). La couverture est **inégale selon la commune et le type d'acte** : Dikkelvenne et Baaigem sont indexés surtout en décès/actes de la période 1796-1850 (VISU) ; Meilegem et Nederzwalm-Hermelgem donnent 0 résultat pour « De Groote » ; pas de naissance Dikkelvenne 1880 ni Gentbrugge 1910 trouvées. Un 0 résultat ne prouve rien : aller voir le registre (images).
- Registres : plus de 28 000 registres paroissiaux (jusqu'en 1796) et 36 000 d'état civil (1796-1920) en ligne ; les actes de moins de 100 ans (naissance) / 75 ans (mariage) / 50 ans (décès) ne sont pas publiés.

## Trouver un registre
1. Script : `python3 outils/sources/arch_be.py --lieux Dikkelvenne` donne le libellé exact de la commune.
2. Registres d'une commune (sans compte) : POST `https://agatha.arch.be/en/search/genealogie/results/` avec `PLACE_CS` (ou `PLACE_PR` pour paroissiaux), `PLACEPOINT_ID_CS`, `CURRENT_NAME_CS`, `WHICH_TAB=CS`, `TYPEACTES_CS[]=1` (1 naissances, 2 mariages, 3 décès), `TYPEINDEX_CS[]=1`, puis POST `/en/search/genealogie/ajax.php` `method=getResults&pageNumber=1&pageSize=50` avec le même cookie de session : JSON des volumes (`BOOKPART_ID`, `START_YEAR`, `END_YEAR`, `DESCRIPTION`). L'id de commune vient de `ajax.php` `method=getMunicipalities&term=…&type=CS` (`PLACEPOINT_ID`). Exemple : Dikkelvenne (Gavere) = 1169, paroisse Sint-Petrus 1041 ; volume « Birth certificates 1901-1910 » = BOOKPART_ID 60081.
3. Image du volume : `https://agatha.arch.be/en/data/images/514/514_9997_997_44020_038/0_0001` (ouverte depuis `/en/search/genealogie/<BOOKPART_ID>`) → **connexion requise**. Non testé : à confirmer avec Chrome si Clément est connecté (vue de l'acte par n° de vue).

## Forme des cotes et URL stables
- Index : `ACT_ID` (ex. `HUVLB_HUBRU_00570646_0`, `Visu-514_9999_999_761594_000_A_5123-00000013`, `GEWVL_GEBWVL_00998762`) ; permalien d'acte : `https://agatha.arch.be/en/data/acts/<ACT_ID>` (public, stable). Cote de l'acte = numéro d'acte du registre (`ACT_NUMBER`) + commune + date.
- Registre : `https://agatha.arch.be/en/search/genealogie/<BOOKPART_ID>`.

## Outils
- `outils/sources/arch_be.py` (Python 3 + `requests`, 1 s de pause entre appels) :
  - `python3 outils/sources/arch_be.py "De Groote" "Isidor*" --lieu Dikkelvenne --annee 1880 --max 20` (JSON par ligne : type, lieu, date, n°, personnes avec code de rôle, URL) ;
  - `python3 outils/sources/arch_be.py --acte HUVLB_HUBRU_00570646_0` (texte de la fiche) ;
  - `python3 outils/sources/arch_be.py --lieux Zwalm` (libellés de lieux acceptés).
- Rôles utiles (`--role`) : 1 épouse, 2 époux, 3/4 père/mère de l'époux, 5/6 père/mère de l'épouse, 20 enfant, 21/22 père/mère, 30 défunt, 31/32 père/mère du défunt, 1000 déclarant, 7 témoin. L'API est celle du site (`/en/search/analyses/results/` en POST pour fixer la recherche dans la session, puis `/en/search/analyses/ajax.php` `method=getResults`). Test : `python3 -m pytest outils/tests/sources -q -m reseau -k arch_be`.

## Pièges
- Le filtre lieu exige le libellé exact (« Dikkelvenne », « Nederzwalm », pas « Dikkelvenne (Gavere) » ni « Nederzwalm-Hermelgem » ici : ce dernier a rendu des résultats hors lieu). Vérifier toujours `lieu` dans chaque résultat.
- `exactYear` : `CHOOSE_DATE_PERIODE` 0 = année exacte, 1 = à partir de, 2 = avant, 3 = après. Sans lui, résultats triés par pertinence, toutes années.
- Orthographes variables (De Groote / DeGroote / Degroote ; Meylegem / Meilegem ; Dickelvenne / Dikkelvenne) ; utiliser `*` et `?`. Les prénoms latinisés en paroissial (Franciscus Xaverius) diffèrent des formes françaises/néerlandaises.
- La requête `getResults` sans POST préalable de `/results/` donne une erreur 500 (état en session).
- Le site de recherche affiche parfois `Link` vide : pas de lien vers l'image dans l'index ; l'image se retrouve via le registre (commune, volume, n° d'acte).
- Un index est un **relevé (niveau B)** ; ne pas le citer comme image vue.

## Exemple vérifié
Piste C (rien à conclure) : père supposé de Julien Oscar De Groote = Isidore De Groote né 1880 Dickelvenne, grands-parents Franciscus Xaverius De Groote et Philomena Van Huffel (Meilegem/Dikkelvenne). Index trouvé (niveau B, consulté le 2026-12-19) : acte de mariage **Hortentia De Groote** (° Meylegem 28/11/1869, dienstmeid, Bruxelles) × Kornelis Jozef Lauwereyns, Bruxelles, 04/05/1895, n° 591 ; père de l'épouse « Frans Xavier De Groote, landbouwer, Dikkelvenne », mère « Philomena Van Huffel ». ACT_ID `HUVLB_HUBRU_00570646_0` — https://agatha.arch.be/en/data/acts/HUVLB_HUBRU_00570646_0. Trouvé par `arch_be.py "Van Huffel" "Philomena*"`. Acte de décès de Philomena Van Huffel, Gent 04/02/1860, est un homonyme probable (parents Ludovicus / Theresia Van Loo). Julien Oscar 1910 (Gentbrugge ou Nederzwalm-Hermelgem) : aucun acte d'index trouvé (acte de naissance de moins de 100 ans, non publié ou non indexé) ; image : connexion requise.

## Retours terrain
