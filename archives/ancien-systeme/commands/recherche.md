---
description: Lancer une passe du moteur de recherche par index et résumer le résultat
argument-hint: "[--chrome] [--personnes N] [--budget $] [--seulement Pxxxx …]"
allowed-tools: Bash(python3 outils/chercher.py:*)
---

Lance `python3 outils/chercher.py $ARGUMENTS` **en arrière-plan** (run_in_background), puis attends la
notification de fin sans sonder. Ne lis aucun autre fichier, ne fais aucune recherche toi-même.
Ensuite, réponds en 5 lignes au plus : liens trouvés, pauses, conflits, et ce que Clément doit faire
(lignes « ! » de la sortie). S'il y a un échec de l'appel à Claude ou de Chrome, cite le message tel quel.
