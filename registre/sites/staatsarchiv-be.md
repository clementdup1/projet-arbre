# Archives de l'État de Berne — registres paroissiaux numérisés (`staatsarchiv-be`)

> Fiche tenue par le technicien. Les chercheurs n'y écrivent pas : leurs `apprentissages` arrivent dans « Retours terrain » via `integrer.py`.

## Accès
- URL d'entrée : https://dls.sta.be.ch/records/hierarchy/37?context=/records/37 (« Registres paroissiaux au format numérique », Digitaler Lesesaal) ; présentation : https://www.staatsarchiv.sta.be.ch/fr/start/fuer-private/familienforschung.html (aussi `/de/`).
- Sans compte : oui d'après la page officielle (« consultation en ligne », gratuite, depuis février 2017). Je n'ai pas pu entrer : `dls.sta.be.ch` répond d'abord par une page « Lädt… » avec un défi anti-robot (altcha, preuve de travail JavaScript) avant tout contenu. Je ne le contourne pas.
- Mode : **Chrome requis** (anti-robot + visionneuse JavaScript). Pas d'outil script.

## Couverture
- Registres paroissiaux (baptêmes, mariages, décès) de toutes les paroisses bernoises conservées aux Archives (177 paroisses, ~3 577 volumes), de la Réforme jusqu'à 1875 (loi fédérale sur l'état civil de 1876). Non disponibles : Frutigen, Guttannen, Saanen (et Lenk). Microfilms noir et blanc des années 1980-90. Le Jura bernois (Villeret, paroisse de l'Erguël) est dans le canton de Berne : à confirmer dans l'arborescence.
- **Après 1876** : état civil fédéral, pas en ligne ; demande à l'office de l'état civil compétent (autorisation payante pour la généalogie, sur place). Pour Villeret après 1876 : office d'état civil du Jura bernois.
- Écriture : cursive gothique allemande ; au Jura bernois, registres en français.

## Trouver un registre
Marche probable, à confirmer avec Chrome (onglet propre, lecture seule) :
1. Ouvrir l'URL d'entrée ; attendre la fin du défi altcha (quelques secondes, formulaire auto-soumis).
2. Dans l'arborescence « Registres paroissiaux » (hierarchy/37), descendre : district (Amtsbezirk, ex. Courtelary) → paroisse (Villeret) → type et période de registre (Taufrodel/baptêmes, Eherodel/mariages, Totenrodel/décès, volumes par années).
3. Double-cliquer sur « Visionneuse » (selon la page officielle) pour ouvrir les vues ; les fichiers sont lourds, attendre le chargement. Zoom et navigation par n° de vue.
4. Pas d'index nominatif : parcourir les volumes à la main. Noter cote du volume, n° de vue, URL.

## Forme des cotes et URL stables
- URL de niveau : `https://dls.sta.be.ch/records/hierarchy/37` et `https://dls.sta.be.ch/records/<id>` (id interne). Cotes des volumes de type « K Villeret 1 » (forme à confirmer). À défaut de permalien d'image : cote du volume + n° de vue + URL de la visionneuse.

## Outils
Aucun : marche manuelle ci-dessus (défi anti-robot, visionneuse JavaScript).

## Pièges
- Avant 1876 seulement. Les pistes familiales à Villeret (Jeanneret, naissance 17 SEP 1875) tombent juste avant la coupure : le baptême peut être dans le registre en ligne ; un décès ou mariage ultérieur non.
- Recherche de généalogie par le personnel : refusée ; pas de recherche payante à tenter.
- Registres parfois classés par paroisse d'origine, pas par commune actuelle.

## Exemple vérifié
**Pas d'acte vu (Chrome requis).** Établi : l'adresse et la couverture ci-dessus, vérifiées sur la page officielle des Archives de l'État de Berne (consultée le 2026-12-19) ; l'accès direct est bloqué par un défi anti-robot. Piste C pour la première ouverture (rien à conclure) : Marie Alice Jeanneret ° 17 SEP 1875 Villeret ; Philippe Henry Jeanneret ° 23 SEP 1786 Le Locle † 8 OCT 1847 Villeret → chercher dans la paroisse de Villeret (district Courtelary), volumes 1875 (baptêmes) et 1847 (décès).

## Retours terrain
- 2026-12-19 (T0014) : 2026-12-19 : dls.sta.be.ch s'ouvre dans Chrome sans défi anti-robot visible (seulement un bandeau de cookies : « J'accepte le nécessaire »). Le plan de classement charge 25 paroisses à la fois ; le bouton « chevron double bas » en bas de la liste charge la suite (en JS : document.querySelector('.mdi-chevron-double-down').closest('button').click(), ~7 fois pour les 178 paroisses). Il n'y a PAS de paroisse « Villeret » : voisines K St-Imier (baptêmes 13 = 1874-1875, naissances 16 = 1874-1875), K Sonvilier, K Courtelary (1674-1876), K Corgémont, K Renan, K Court, K Tavannes.

## Neuchâtel (Travers, Le Locle…) — Archives de l'État de Neuchâtel
- 2026-12-20 (sosa 880) : registres paroissiaux/état civil avant 1876 en ligne gratuitement dans Flora (`floraweb.ne.ch`), via https://www.archivesne.ch « Accès aux inventaires » → Archives de l'État → Etat civil et recensements → dossier « ECC Registres paroissiaux et état civil cantonal (1562-1875) » → commune → registre → onglet « Documents » (téléchargement). Travers : 1615-1875.
- Non testé avec succès : `floraweb.ne.ch` en direct = 403 ; le bouton du portail ouvre un onglet `blob:` illisible par l'outil Chrome. À reprendre en ouvrant Flora à la main, ou via FamilySearch « Suisse, Registres paroissiaux ».
- 2026-12-20 (sosa 27) : dans la fiche d'un registre, le bouton « Visionneuse » (colonne de droite) ouvre l'image (~10 s de chargement). Le panneau de vignettes (icône en haut à gauche) s'ouvre, mais le défilement par la molette y a été capricieux : essayer le champ de page ou les touches.
- 2026-12-20 (sosa 27) : dans la visionneuse, le bouton « page suivante » et le clic sur une vignette marchent ; le panneau de vignettes se déplace en faisant glisser sa barre de défilement (193, y). Baptêmes K St-Imier 13 : 1875 commence vers la vue 13 ; septembre 1875 = vue 24, octobre = vue 26 (76 vues). Naissances K St-Imier 16 (36 vues, formulaires, 2 actes par vue) : juin 1875 = vue 26, début octobre = vue 32 ; paroisse de St-Imier seulement (St-Imier, Sonvillier, Cortébert), pas Villeret.
- 2026-12-24 : dls.sta.be.ch, staatsarchiv.sta.be.ch et be.ch injoignables (délai de connexion dépassé, sans contrôle anti-robot) ; tester avec `curl -m 20` avant d'ouvrir Chrome. Volumes à viser pour les Jeanneret : « K St-Imier » et « K Corgémont ».
