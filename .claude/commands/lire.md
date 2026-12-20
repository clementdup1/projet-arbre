---
description: Transcrire un acte (image, capture ou lien) et proposer la mise à jour du registre
argument-hint: "<chemin d'image ou URL> [sosa]"
---

Acte à lire : **$ARGUMENTS**.

1. Ouvre l'image (Read) ou la page (Chrome, une capture zoomée sur l'acte). Lis `registre/REGLES.md`.
2. Transcris à la lettre les passages utiles (`[?]` pour le douteux) : type d'acte, date, lieu, personne,
   parents, âges, métiers, domiciles, conjoint, témoins, mentions marginales.
3. Identifie l'ancêtre concerné : sosa donné, sinon cherche avec `python3 outils/arbre.py fiche N`
   (les numéros probables d'après le nom) ; en cas de doute, demande à Clément.
4. Propose la modification (format de `registre/REGLES.md`), nouveaux ancêtres compris, et attends son accord.
5. Ensuite : `/tmp/modif.json` puis `python3 outils/arbre.py maj /tmp/modif.json`.
