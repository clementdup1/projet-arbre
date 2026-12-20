# Prosapia — généalogie belge (`prosapia`)

> Fiche tenue par le technicien. Les chercheurs n'y écrivent pas : leurs `apprentissages` arrivent dans « Retours terrain » via `integrer.py`.

## Accès
- URL d'entrée : https://www.prosapia.be/ ; fiches : `https://www.prosapia.be/codigav2.php?p=<n°>` (97 liens dans les ressources de la famille).
- Sans compte : oui. Mode : **Chrome requis** (jeu de cadres/JavaScript chargé après coup ; `curl` ne renvoie qu'un squelette de frames).

## Couverture
Arbre en ligne de généalogie belge (Flandre) : **niveau C, piste seulement**, jamais une preuve. Ce n'est pas un relevé d'actes (B).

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
