# Archives de l'État en Belgique — AGATHA (`arch-be`)

> Fiche tenue par le technicien. Les chercheurs n'y écrivent pas : leurs `apprentissages` arrivent dans « Retours terrain » via `integrer.py`.

## Accès
- URL d'entrée : https://agatha.arch.be/en/ (`search.arch.be` redirige ici ; versions `/fr/`, `/nl/`, `/de/`). Trois moteurs : `/en/search/analyses/` (index de personnes, « Rechercher une personne »), `/en/search/genealogie/` (registres numérisés par commune, paroissiaux avant 1796, état civil 1796-1920), `/en/search/ead/` (inventaires).
- Sans compte : **index de personnes : oui, entièrement** (nom, prénom, rôle, lieu, année ; fiche de chaque acte avec parents, âges, métiers). **Liste des registres par commune : oui** (périodes, types, tables décennales). **Images : non, connexion requise** (« You must be connected to your account to view images » ; compte gratuit avec captcha). **Jamais d'identifiants saisis par un agent** : les images ne se lisent que dans Chrome, quand Clément a ouvert sa session Agatha (constaté le 2026-12-19 : visionneuse alors ouverte sans mot de passe) ; sinon `bloque` avec `debloquer_par: connexion_agatha`.
- Mode : **script** pour l'index et la liste des registres (niveau B) ; **Chrome avec la session de Clément** pour voir l'image (niveau A, pas de script).

## Couverture
- Index : plus de 42 millions de noms, 13 millions d'actes, saisis par des bénévoles et projets (champ `PROJECT_ID` : GEWVL = naissances Flandre-Occidentale, OVWVL = décès F.-Occ., HUVLB = mariages Brabant/Bruxelles, GENTBRUG = Gentbrugge, VISU = « DemoGen Visu » état civil 1796-… d'une partie de la Flandre-Orientale, GSU = relevés FamilySearch…). La couverture est **inégale selon la commune et le type d'acte** : Dikkelvenne et Baaigem sont indexés surtout en décès/actes de la période 1796-1850 (VISU) ; Meilegem et Nederzwalm-Hermelgem donnent 0 résultat pour « De Groote » ; pas de naissance Dikkelvenne 1880 ni Gentbrugge 1910 trouvées. Un 0 résultat ne prouve rien : aller voir le registre (images).
- Registres : plus de 28 000 registres paroissiaux (jusqu'en 1796) et 36 000 d'état civil (1796-1920) en ligne ; les actes de moins de 100 ans (naissance) / 75 ans (mariage) / 50 ans (décès) ne sont pas publiés.

## Trouver un registre
1. Script : `python3 outils/sources/arch_be.py --lieux Dikkelvenne` donne le libellé exact de la commune pour l'index de personnes.
2. Volumes numérisés d'une commune (script, sans compte) : `python3 outils/sources/arch_be.py --registres "Gentbrugge (Gent)" --type 1` (1 naissances, 2 mariages, 3 décès ; le libellé avec la commune-mère entre parenthèses, comme l'autocomplétion de `/search/genealogie/`). Sortie : `BOOKPART_ID | années | description [table] | URL`. Sous le capot : POST `https://agatha.arch.be/en/search/genealogie/ajax.php` `method=getMunicipalities&term=…&type=CS` (donne `PLACEPOINT_ID`), POST `/en/search/genealogie/results/` (`PLACE_CS`, `PLACEPOINT_ID_CS`, `CURRENT_NAME_CS`, `WHICH_TAB=CS`, `TYPEACTES_CS[]`, `TYPEINDEX_CS[]=1`), puis `ajax.php` `method=getResults&pageNumber=1&pageSize=50` dans la même session. Exemples : Gentbrugge (Gent) id 1175 ; Dikkelvenne (Gavere) id 1169 ; Nederzwalm-Hermelgem (Zwalm) id 1311, registre mixte 1901-1910 = BOOKPART 86470.
3. **Tables décennales** : les volumes marqués `[table]` (« Ten-year index of birth certificates », `ISINDEX=1`) donnent par ordre alphabétique le nom, l'année et le n° d'acte : à lire d'abord pour retrouver l'acte dans le registre annuel. Les noms en « De » sont classés sous « De » (De Groote : vue 31 de la table 1901-1910 de Gentbrugge). La commune peut s'écrire autrement dans l'acte (Gentbrugge s'écrit « Gendbrugge »).
4. **Image (Chrome, session de Clément ouverte)** : ouvrir `https://agatha.arch.be/en/search/genealogie/<BOOKPART_ID>` (redirige vers la vue 1, URL de la forme `https://agatha.arch.be/en/data/images/514/514_9997_997_44020_038/0_0001`), puis **changer le dernier segment** `0_00NN` pour aller à la vue NN (la navigation par URL marche ; attendre 4-5 s le chargement). Dans le registre annuel : 3 actes par vue, numérotation continue dans l'année. Zoom : bouton « + » puis glisser l'image, puis capture « zoom ». Les naissances de 1910 sont en ligne (plus de 100 ans).

## Forme des cotes et URL stables
- Index : `ACT_ID` (ex. `HUVLB_HUBRU_00570646_0`, `Visu-514_9999_999_761594_000_A_5123-00000013`, `GEWVL_GEBWVL_00998762`) ; permalien d'acte : `https://agatha.arch.be/en/data/acts/<ACT_ID>` (public, stable). Cote de l'acte = numéro d'acte du registre (`ACT_NUMBER`) + commune + date.
- Registre : `https://agatha.arch.be/en/search/genealogie/<BOOKPART_ID>` ; vue : `https://agatha.arch.be/en/data/images/<…>/0_00NN` (NN = n° de vue). Citer BOOKPART_ID + n° de vue + n° d'acte.

## Outils
- `outils/sources/arch_be.py` (Python 3 + `requests`, 1 s de pause entre appels) :
  - `python3 outils/sources/arch_be.py "De Groote" "Isidor*" --lieu Dikkelvenne --annee 1880 --max 20` (JSON par ligne : type, lieu, date, n°, personnes avec code de rôle, URL) ;
  - `python3 outils/sources/arch_be.py --acte HUVLB_HUBRU_00570646_0` (texte de la fiche) ;
  - `python3 outils/sources/arch_be.py --lieux Zwalm` (libellés de lieux acceptés) ;
  - `python3 outils/sources/arch_be.py --registres "Nederzwalm-Hermelgem (Zwalm)" --type 1` (volumes et tables décennales).
- Rôles utiles (`--role`) : 1 épouse, 2 époux, 3/4 père/mère de l'époux, 5/6 père/mère de l'épouse, 20 enfant, 21/22 père/mère, 30 défunt, 31/32 père/mère du défunt, 1000 déclarant, 7 témoin. L'API est celle du site (`/en/search/analyses/results/` en POST pour fixer la recherche dans la session, puis `/en/search/analyses/ajax.php` `method=getResults`). Test : `python3 -m pytest outils/tests/sources/test_arch_be.py -q -m reseau`.

## Pièges
- Le filtre lieu exige le libellé exact (« Dikkelvenne », « Nederzwalm », pas « Dikkelvenne (Gavere) » ni « Nederzwalm-Hermelgem » ici : ce dernier a rendu des résultats hors lieu). Vérifier toujours `lieu` dans chaque résultat.
- `exactYear` : `CHOOSE_DATE_PERIODE` 0 = année exacte, 1 = à partir de, 2 = avant, 3 = après. Sans lui, résultats triés par pertinence, toutes années.
- Orthographes variables (De Groote / DeGroote / Degroote ; Meylegem / Meilegem ; Dickelvenne / Dikkelvenne) ; utiliser `*` et `?`. Les prénoms latinisés en paroissial (Franciscus Xaverius) diffèrent des formes françaises/néerlandaises.
- La requête `getResults` sans POST préalable de `/results/` donne une erreur 500 (état en session).
- Le site de recherche affiche parfois `Link` vide : pas de lien vers l'image dans l'index ; l'image se retrouve via le registre (commune, volume, n° d'acte).
- Un index est un **relevé (niveau B)** ; ne pas le citer comme image vue.

## Exemple vérifié
Piste C (rien à conclure) : père supposé de Julien Oscar De Groote = Isidore De Groote né 1880 Dickelvenne, grands-parents Franciscus Xaverius De Groote et Philomena Van Huffel (Meilegem/Dikkelvenne). Index trouvé (niveau B, consulté le 2026-12-19) : acte de mariage **Hortentia De Groote** (° Meylegem 28/11/1869, dienstmeid, Bruxelles) × Kornelis Jozef Lauwereyns, Bruxelles, 04/05/1895, n° 591 ; père de l'épouse « Frans Xavier De Groote, landbouwer, Dikkelvenne », mère « Philomena Van Huffel ». ACT_ID `HUVLB_HUBRU_00570646_0` — https://agatha.arch.be/en/data/acts/HUVLB_HUBRU_00570646_0. Trouvé par `arch_be.py "Van Huffel" "Philomena*"`. Acte de décès de Philomena Van Huffel, Gent 04/02/1860, est un homonyme probable (parents Ludovicus / Theresia Van Loo). Julien Oscar 1910 (Gentbrugge ou Nederzwalm-Hermelgem) : aucun acte d'index trouvé (acte de naissance de moins de 100 ans, non publié ou non indexé) ; image : connexion requise.

Volumes et tables par script (2026-12-19) : `--registres "Gentbrugge (Gent)" --type 1` liste BOOKPART 60201 (naissances 1900), 60202 (table décennale 1891-1900), 60362-60365 (naissances 1901-1910) ; `--registres "Nederzwalm-Hermelgem (Zwalm)"` donne 86470 (registre mixte 1901-1910). Vue d'un registre : `…/search/genealogie/60365` puis `/0_00NN` (Chrome, session de Clément).

## Retours terrain
- 2026-12-19 (T0056) : BOOKPART 60365 (Gentbrugge naissances 1901-1910) : URL visionneuse https://agatha.arch.be/en/data/images/514/514_9997_997_44021_229/0_00NN ; acte n° 201 de 1910 attendu vue 183 (indice orchestrateur). Constaté 2026-12-19 : session Agatha non ouverte dans le Chrome de l'agent, images refusées.
- 2026-12-19 (T0056) : BOOKPART 60365 (Gentbrugge naissances 1901-1910) : URL visionneuse https://agatha.arch.be/en/data/images/514/514_9997_997_44021_229/0_00NN ; acte n° 201 de 1910 attendu vue 183 (indice orchestrateur). Constaté 2026-12-19 : session Agatha non ouverte dans le Chrome de l'agent, images refusées.
- 2026-12-19 (T0056) : 2026-12-19 session Agatha ouverte dans Chrome : navigation directe vers .../514_9997_997_44021_229/0_0183 fonctionne ; zoom via le bouton + (3 clics trop fort, 2 suffisent), puis glisser pour déplacer ; la capture 'zoom' d'une région suffit à lire. Vue 183 = actes 199-201 de 1910 (n° 201 en bas de page). Commune écrite Gendbrugge dans l'acte.
- 2026-12-19 (T0056) : Gentbrugge vue 183 de 60365 : acte n° 201 de 1910 (Julien Oscar De Groote) en bas de page ; marge date '2 Augusti'; pas de mention marginale de mariage. Fernande Gabrielle Delsaux : naissance Saint-Josse BSJOSSE_00009973 (n° 159, 29/04/1908), indexée sans lien de mariage.
- 2026-12-24 : **le script `arch_be.py` ne rend plus rien** (0 résultat même pour « Dupont ») : l'appel `getResults` du site répond `{"response":{"docs":[]}}`. Non réparé. Les lieux s'écrivent désormais sans parenthèses (« Sint-Maria-Horebeke »). Passer par Chrome ou par Prosapia.
- 2026-12-24 : l'index de personnes est en panne côté serveur (0 résultat pour toute recherche ; erreur 500 sur la fiche d'un acte connu, HUVLB_HUBRU_00570646_0). Le script envoie bien le formulaire attendu ; la liste des registres (`--registres`) marche. À réessayer plus tard avant de toucher au script.
