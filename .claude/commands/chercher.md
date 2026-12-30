---
description: Chercher un acte précis (naissance, mariage, décès, matricule) d'un ancêtre dans les archives en ligne avec Chrome
argument-hint: "<sosa> <naissance|mariage|deces|militaire>"
---

Recherche ciblée : **$ARGUMENTS**. Une seule personne, un seul acte.

1. `python3 outils/arbre.py fiche <sosa>` (ne lis pas le JSON). Note la date, le lieu, le site d'archives
   et les indices MyHeritage (ils donnent souvent la date exacte, parfois la cote ou la page).
   Les données de l'arbre Excel de Laurent (source [C], ou note « Piste Excel ») servent aussi de point de départ :
   va d'abord au registre de cette commune à cette date. Ce ne sont jamais des preuves.
2. Lis `registre/REGLES.md` et, s'il existe, `registre/sites/<fiche du site>` (indiquée par `registre/archives.json`).
3. Dans Chrome (un seul onglet, fermé à la fin, sauf si un site bloque : laisse-le ouvert sur la page qui bloque) :
   - va au registre de la commune et de l'année. Lis les pages de listes en **texte** (get_page_text, find), pas en capture ;
   - si la date exacte est inconnue (ou après 1792 et qu'elle semble fausse), passe par la **table décennale** de la commune pour la décennie ;
   - ouvre la vue de l'acte, fais **une** capture zoomée sur l'acte, transcris-le aussitôt ;
   - plafond : 30 actions de navigateur, 8 captures. Au-delà, arrête-toi et dis où tu en es.
   - si le site demande une connexion ou bloque, arrête-toi et dis-le (ne saisis jamais d'identifiant).
4. Réponds à Clément, court :
   - l'acte trouvé (cote, vue, lien) et une transcription des passages utiles (noms, âges, métiers, domiciles, parents, témoins) ;
   - les écarts avec la fiche (date, orthographe) ;
   - la modification proposée au format de `registre/REGLES.md`, **y compris** les nouveaux ancêtres que l'acte révèle
     (parents nommés → fiches sosa 2N / 2N+1, avec année de naissance estimée d'après l'âge cité).
5. Après son accord : écris le JSON dans `/tmp/modif.json`, lance `python3 outils/arbre.py maj /tmp/modif.json`.
6. Si tu n'as pas trouvé : propose une `note` sur la fiche (ce qui a été vu : cote, vues parcourues) pour ne pas refaire le même chemin.
   Si une astuce de navigation t'a coûté cher, ajoute-la en 1 à 3 lignes dans la fiche du site.
