# Nati in Trentino (`nati-trentino`)

> Fiche tenue par le technicien. Les chercheurs n'y écrivent pas : leurs `apprentissages` arrivent dans « Retours terrain » via `integrer.py`.

## Accès
- URL d'entrée : https://www.natitrentino.mondotrentino.net/ (ancien portail `secure.natitrentino…` : redirige vers le nouveau).
- Sans compte : **oui**. Le formulaire public demande seulement d'accepter l'« Informativa » (bouton « Accetto », sans donnée personnelle ; ne pas toucher à la bannière cookies).
- Mode : **script** (Chrome non requis). Constaté le 2026-12-19 : `curl` sur les pages HTML tombe parfois sur un défi Cloudflare, mais l'endpoint de données ci-dessous répond à un POST avec un User-Agent de navigateur. Chrome ne sert plus qu'en secours (formulaire, tableau lisible avec `javascript_tool` sur `table tr`).

## Couverture
- Naissances/baptêmes dans les paroisses du diocèse de Trente, 1815-1923, environ 1,3 million de personnes (20 951 noms de famille). Relevé fait par l'Archivio Diocesano Tridentino à partir des registres paroissiaux microfilmés. **Niveau B** (relevé, image non vue).
- Lacunes : registres détruits ou perdus pendant la Grande Guerre (section « I registri parrocchiali ») : un échec de recherche peut venir de là. Pas de mariages ni de décès.
- Usage réservé à la recherche historique, personnel et non commercial.

## Trouver un registre
1. Script : `python3 outils/sources/nati_trentino.py Filz --anno-da 1892 --anno-a 1892 --nome Olderico`. Sans filtre d'année : tout le cognome 1815-1923 (ex. 637 fiches « Filz », 13 appels de 50). `--padre`, `--madre`, `--parrocchia` filtrent localement (sous-chaîne, sans accents). `--json` donne toutes les colonnes.
2. Sous le capot : POST `https://www.natitrentino.mondotrentino.net/openpa/data/nascite`, champs `q` (requête opendata), `draw=1`, `start`, `length` (50 par appel en pratique ; paginer). Requête type : `raw[extra_lowercase_cognome_s] = ['"filz"'] and data_nascita range ['1892-01-01 00:00','1892-12-31 00:00']` ; d'autres champs existent (`raw[attr_cognome_madre_t]`, `parrocchia.name`), `--q` permet une requête brute. En-têtes : User-Agent de navigateur, `X-Requested-With: XMLHttpRequest`.
3. Réponse JSON : `data[].data['ita-IT']` = cognome, nome, sesso, data_nascita, nome_padre, cognome_madre, nome_madre, parrocchia, comune, `numero_volume` / `numero_pagina` / `numero_atto` (le plus souvent vides), `id_access` ; `data[].metadata.remoteId` (ex. `nascita_1346123`) identifie la fiche.
4. Chrome (secours) : formulaire « Cerca tra i registri delle Nascite » (Cognome obligatoire, Nome, Sesso, Nome del padre, Cognome et nome della madre, Anno, Parrocchia, Comune) ; champs Da/a pour une fourchette ; `form_input` puis bouton Cerca.
5. Pour l'image du registre, passer par `adt-trento` ou `familysearch`.

## Forme des cotes et URL stables
- **Pas d'URL stable par fiche** (`/read/<id>` donne 404, le tableau HTML ne donne pas de numéro de scheda). Citer : `remoteId` + `id_access` + critères de recherche (cognome, années, paroisse) + date de consultation. Référence de registre (volume, page, acte) : presque toujours absente.

## Outils
- `outils/sources/nati_trentino.py` (Python 3 + `requests`, 1 s de pause entre appels). Test : `python3 -m pytest outils/tests/sources/test_nati_trentino.py -q -m reseau`.

## Pièges
- Orthographes variables (Trojer / Troier / Troyer, Filz / Filzi) ; essayer par père + mère. La recherche par mère (`--madre`) donne la fratrie entière, utile pour l'identification.
- `cognome_madre` n'est pas toujours le nom de jeune fille : plusieurs ménages Francesco Bisoffi à Trambileno ont une mère « Bisoffi » (Maria, Amalia, Corina, Teresa) alors que l'Excel donne Maria Zenker pour la mère d'Amelia. Ne pas le prendre pour acquis.
- Doublons : une même naissance peut figurer sous deux paroisses, avec des orthographes différentes (Serrada et Sacco : Troier/Trojer, père « Cesare » / « Basilio » / « Cesare Basilio ») ; les naissances postérieures à 1907 sont doublées entre Vanza S. Valentino et Trambileno S. Mauro.
- Prénoms variants : Amelia = Amalia ; chercher par nom + fourchette d'années.
- Index d'un seul transcripteur : le vérificateur doit contrôler la cohérence (SKILL.md, « Liens uniquement en B »).
- Les paroisses sont celles de l'Église, pas toujours la commune actuelle (Sacco fait partie de Rovereto).

## Exemple vérifié
`python3 outils/sources/nati_trentino.py Filz --anno-da 1892 --anno-a 1892 --nome Olderico` (2026-12-19) renvoie deux fiches pour la même naissance (niveau B, rien à conclure sur l'arbre) :
- `nascita_1346123` (id_access 150904) : Olderico Filz, né le 14 JUN 1892, père Cesare, mère Giuseppina Troier, paroisse Serrada - S. Cristina (Folgaria) ;
- `nascita_2019508` (id_access 895777) : Olderico Guerrino Filz, né le 14 JUN 1892, père Basilio, mère Giuseppina Trojer, paroisse Sacco - S. Giovanni Battista (Rovereto).
Critères à citer : cognome Filz, années 1892-1892, consulté le 2026-12-19. Test : `test_olderico_filz_1892`.

## Retours terrain
- 2026-12-19 (T0039) : Un balayage par plage de dates (q = data_nascita range ['AAAA-MM-JJ 00:00','AAAA-MM-JJ 00:00'], length 100, start paginé) renvoie toutes les naissances de la période : utile quand le nom de jeune fille est incertain (ici 443 fiches pour 2 semaines de déc 1865, filtrage local par prénom/père/mère). Les femmes mariées qui figurent comme mères sont enregistrées sous leur nom de jeune fille (cognome_madre) : Bisoffi Maria, mère de la fratrie d'Amelia, est donc née Bisoffi, pas Zencher ; Zencher est le nom de SA mère. Les filtres raw[attr_cognome_madre_t] sans guillemets internes renvoient None ; utiliser ['"mot"'].
- 2026-12-19 (T0042) : T0042 : pas de mariage ni décès dans la base ; pour relier Angelo Filz (mari de Teresa Rachele, fille de Giovanni et Maria Pergher, née 1832) à ses parents il faut l'acte de mariage de Serrada 1852 (registres S. Cristina, FamilySearch) ou l'acte de décès.
- 2026-12-19 (T0034) : Olderico Guerrino Filz 14/06/1892 : deux fiches discordantes sur le père (Cesare à Serrada, Basilio à Sacco/Rovereto) ; la fratrie de Sacco indique Cesare Basilio, ce qui suggère une seule personne. Identité avec le père de Claudine non prouvée par les actes.
- 2026-12-19 (T0035) : Filz --madre Bisoffi donne les 3 enfants d'Olderico et Amelia (Sacco 1920, 1922, 1923); pas d'age de la mere; 'Amelia' seul donne 0, utiliser Amalia.
