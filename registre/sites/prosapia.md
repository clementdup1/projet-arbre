# Prosapia — généalogie belge (`prosapia`)

> Fiche tenue par le technicien. Les chercheurs n'y écrivent pas : leurs `apprentissages` arrivent dans « Retours terrain » via `integrer.py`.

## Accès
- URL d'entrée : https://www.prosapia.be/ ; fiches : `https://www.prosapia.be/codigav2.php?p=<n°>` (97 liens dans les ressources de la famille).
- Sans compte : oui. Mode : **Chrome requis** (jeu de cadres/JavaScript chargé après coup ; `curl` ne renvoie qu'un squelette de frames).

## Couverture
Arbre en ligne de généalogie belge (Flandre) : les fiches sont des pistes (C), mais **chaque événement lié à un acte renvoie à un relevé transcrit (B) avec le lien vers la photo de l'acte** (Agatha/arch.be ou FamilySearch). Voir « Méthode complète » ci-dessous.

## Trouver un registre
Sans objet (pas de registres). Ouvrir une fiche `codigav2.php?p=N` dans Chrome, lire dates et lieux, puis chercher l'acte dans `arch-be`.

## Forme des cotes et URL stables
`https://www.prosapia.be/codigav2.php?p=141206` (numéro de personne).

## Outils
Aucun.

## Pièges
Les fiches ne citent pas toujours leurs sources. Ne jamais copier : utiliser pour trouver commune et année.

## Exemple vérifié
`https://www.prosapia.be/codigav2.php?p=141206` répond 200 mais le contenu est chargé par JavaScript dans des cadres : **contenu non lu, Chrome requis** pour l'afficher (à confirmer).

## Retours terrain

## Accès direct aux relevés (appris le 2026-12-20)
- Couvre ~50 communes au sud de Gand (Dikkelvenne, Meilegem, Nederzwalm-Hermelgem, Baaigem, Mater…). Le site est en frames : ne pas lire la page principale, aller aux pages statiques ci-dessous.
- Fiche famille d'une personne d'id N : `https://www.prosapia.be/Ra_famview8/s<N÷20 arrondi bas>.htm#p<N>` (ex. Isidore De Groote id 164251 → s8212.htm#p164251). Les ids des parents et conjoints y figurent dans `dispFv(<id>)`, les actes dans `dispImg('H<Commune>=<type>j<année>#<ancre>')` (type g = naissance, t = mariage, o = décès).
- Relevé d'un acte : `https://www.prosapia.be/Ra_ftxt_<Commune>8/<type>j<année>.htm#<ancre>` (ex. `Ra_ftxt_Meilegem8/tj1902.htm#j6`). Le bloc contient la transcription (noms, âges, métiers, parents) et un lien vers la photo de l'acte sur FamilySearch ou Agatha (connexion requise pour voir l'image).
- Lecture fiable par le navigateur : `fetch` de la page statique, décodage windows-1252, texte entre l'ancre et l'ancre suivante.

## Méthode complète : remonter une ascendance (apprise le 2026-12-20, sans Chrome)
Dans le navigateur : `codigav2.php?p=N` → fiche à droite (parents, conjoints, enfants ; un clic ne change que ce cadre) → « info uit bronnen » ouvre en haut à gauche la liste des actes de la personne → clic sur un acte = relevé + raccourci vers la photo (Agatha / FamilySearch). Tout cela existe en pages statiques lisibles par `curl` (décoder en windows-1252) :
1. **Fiche famille** `Ra_famview8/s<N÷20>.htm`, bloc `<a name="pN">` : `tpN` + `v`/`m` = père/mère (`dispFv(id)`), `vv vm mv mm` = grands-parents ; `°` / `+` = date, lieu et `dispImg('H<Commune>=<page>#<ancre>')` ; conjoints dans `<ol>` avec `X(date lieu)` = mariage. Choisir le conjoint dont l'id est l'autre parent.
2. **Sources d'une personne** `Ra_srcview8/s<N÷20>.htm#pN` (pas `Ra_srcview/`) : tous les actes qui la citent (baptême, rôle de témoin, etc.).
3. **Relevé** `Ra_ftxt_<Commune>8/<page>.htm#<ancre>` : transcription (noms, âges, parents, témoins). Pages `gjAAAA/tjAAAA/ojAAAA` = état civil naissances/mariages/décès (ancre `jN` ou `jAAAA-nN` = n° d'acte) ; `b1-pNNN`, `b2a-pNNN`… = registres paroissiaux (avant 1796) ; `Hrest=sNNN#dNNN` = divers (`Ra_ftxt_rest8/sNNN.htm`).
4. **Photo de l'acte** : lien `href` direct dans le bloc, sinon `newWindow(<dir>,'<vue>')` : l'URL s'obtient avec le tableau `rUrl[<dir>]` de `Ra_applic/diomega_parm2_*.js` (le `qqqq` ou la fin de l'URL reçoit le n° de vue sur 4 chiffres). Le résultat est `https://genealogie.arch.be/514/…/0_NNNN` ou `agatha.arch.be/…` ; connexion Agatha requise pour voir l'image (Chrome de Clément).
5. Dates Prosapia : `-//1808-` = vers 1808 ; `//1` = inconnue ; les prénoms sont normalisés (l'acte peut différer : noter l'écart dans `a_trancher.md`).
Un script jetable a parcouru ainsi les sosa 20 et 21 vers le haut (≈ 100 ancêtres jusqu'au sosa 5511, vers 1650) et produit un `modif.json` appliqué avec `arbre.py maj` (sources niveau B = relevé + lien image). **Niveau A** seulement après avoir regardé l'image dans le Chrome connecté à Agatha.
- Piège (2026-12-20) : le lien image d'un relevé d'état civil (ex. `Ra_ftxt_Dikkelvenne8/oj1901`) peut renvoyer à la page-début du registre ou à un mois voisin, pas à la page de l'acte : avec la flèche « Suivant » d'Agatha, avancer jusqu'au bon mois (ici 2 vues plus loin pour juillet 1901). Dans la visionneuse Agatha, faire défiler la molette vers le haut pour zoomer, puis `zoom` sur la marge (nom, n°, mois).
- 2026-12-24 : **Chrome n'est pas nécessaire**. Les pages sont statiques et se lisent par script (1 requête par seconde) : famille `Ra_famview8/s<N//20>.htm#p<N>`, actes qui citent la personne `Ra_srcview8/s<N//20>.htm#p<N>`, transcription `Ra_ftxt_<Commune>8/<page>.htm#<ancre>` (ou `Ra_ftxt_rest8/sNNN.htm#dNNN`). Script : `outils/sources/prosapia.py` ; relevés déjà parcourus : `archives/salve_2026-12/`. Niveau B (transcriptions).
