# Nati in Trentino (`nati-trentino`)

> Fiche tenue par le technicien. Les chercheurs n'y écrivent pas : leurs `apprentissages` arrivent dans « Retours terrain » via `integrer.py`.

## Accès
- URL d'entrée : https://www.natitrentino.mondotrentino.net/ (ancien portail `secure.natitrentino.mondotrentino.net` : redirige vers le nouveau). Connexion : `/user/login`.
- Sans compte : probablement oui pour la recherche (formulaire public après acceptation d'une « Informativa ricerca » sur la vie privée) ; le communiqué de 2020 ne parle pas d'inscription, mais l'ancien portail envoyait un identifiant par courriel, à renouveler tous les 6 mois. **À confirmer dans Chrome.**
- Mode : **Chrome requis**. Constaté le 2026-12-19 : le site répond à `curl` par un défi Cloudflare (« Just a moment… Enable JavaScript and cookies »), donc aucun script possible. Pas de fichier téléchargeable.

## Couverture
- Naissances/baptêmes dans les paroisses du diocèse de Trente, 1815-1923, environ 1,3 million de personnes (20 951 noms de famille). Relevé fait par l'Archivio Diocesano Tridentino à partir des registres paroissiaux microfilmés. **Niveau B** (relevé, image non vue).
- Lacunes : registres détruits ou perdus pendant la Grande Guerre, répertoriés dans la section « I registri parrocchiali » (rubrique registres manquants) : un échec de recherche peut venir de là. Pas de mariages ni de décès.
- Usage réservé à la recherche historique, personnel et non commercial.

## Trouver un registre
1. Ouvrir l'URL d'entrée dans Chrome, accepter l'« Informativa ricerca ».
2. Formulaire « Cerca tra i registri delle Nascite » : Cognome (obligatoire), Nome, Sesso, **Nome del padre**, **Cognome et nome della madre**, Anno di nascita, Parrocchia, Comune. Renseigner père et mère affine les résultats.
3. Chaque résultat est une « Scheda » numérotée (« Stampa scheda », « Segnala un problema »). Champ Parrocchia ; « Neonato/a » = enfant mort-né/sans prénom ; « -- » = donnée absente. Un même enfant enregistré dans deux paroisses donne deux fiches.
4. **À confirmer** : si la fiche affiche les noms des parents et la référence du registre (volume/page/numéro d'acte) ; les pages publiques n'en disent rien. Noter le n° de scheda, les champs lus et capturer le texte.
5. Pour l'image, passer ensuite par `adt-trento` ou `familysearch`.

## Forme des cotes et URL stables
- Cote : numéro de scheda (forme exacte à relever). Référence d'acte : à confirmer.
- URL stable : non constatée ; citer l'URL d'entrée + critères de recherche + n° de scheda + date de consultation.

## Outils
- Aucun : Cloudflare bloque les scripts ; marche manuelle ci-dessus.

## Pièges
- Orthographes variables (Trojer / Troier / Troyer, Filz / Filzi) ; essayer par père + mère.
- Index d'un seul transcripteur : le vérificateur doit contrôler la cohérence (SKILL.md, « Liens uniquement en B »).
- Les paroisses sont celles de l'Église, pas toujours la commune actuelle (Sacco fait partie de Rovereto).

## Exemple vérifié
**Non vérifié en interrogation** (Chrome non autorisé pour l'instant ; Cloudflare). Ce qui est établi : l'existence du formulaire et de ses champs, par lecture des pages publiques. Piste (niveau C, rien à conclure) : Olderico Guerrino Filz, ° 14 JUN 1892 Rovereto (baptisé le 16 juin 1892 à Sacco, S. Giovanni Battista), père Cesare Basilio Filz, mère Giuseppina Trojer. À tester : Cognome « Filz », Nome « Olderico », Anno 1892, Parrocchia Sacco → relever le n° de scheda et les parents affichés.

## Retours terrain
- 2026-12-19 (T0004) : Accessible sans compte avec Chrome le 2026-12-19 (pas de blocage Cloudflare constaté) : cliquer « Accetto » (Informativa) puis remplir Cognome/Nome ; les résultats sont un tableau (Cognome, Nome, date de naissance, sexe, père, cognome et nome de la mère, parrocchia, comune), lisible avec javascript_tool sur 'table tr'. Le tableau ne donne pas de numéro de scheda ni de cote de registre. Chercher par nom + fourchette d'années (champs Da/a) quand le prénom est orthographié autrement (Amelia = Amalia). Un même enfant peut apparaître dans deux paroisses (Sacco et Serrada pour Olderico Filz).
- 2026-12-19 (T0004) : Accessible sans compte avec Chrome le 2026-12-19 (pas de blocage Cloudflare constaté) : cliquer « Accetto » (Informativa) puis remplir Cognome/Nome ; les résultats sont un tableau (Cognome, Nome, date de naissance, sexe, père, cognome et nome de la mère, parrocchia, comune), lisible avec javascript_tool sur 'table tr'. Le tableau ne donne pas de numéro de scheda ni de cote de registre. Chercher par nom + fourchette d'années (champs Da/a) quand le prénom est orthographié autrement (Amelia = Amalia). Un même enfant peut apparaître dans deux paroisses (Sacco et Serrada pour Olderico Filz).
