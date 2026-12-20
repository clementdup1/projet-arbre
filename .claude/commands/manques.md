---
description: Lister les actes à trouver, les plus faciles d'abord
argument-hint: "[--gen-max N] [--dep 51] [--evenement naissance] [--limite 30]"
allowed-tools: Bash(python3 outils/arbre.py:*)
---

Lance `python3 outils/arbre.py manques $ARGUMENTS` et affiche la sortie telle quelle.
Puis, en une ligne, propose les 3 recherches les plus prometteuses sous la forme `/chercher <sosa> <evenement>`.
Ne lis aucun autre fichier.
