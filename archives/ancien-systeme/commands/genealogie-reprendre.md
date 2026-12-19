---
description: Reprendre le projet arbre vérifié après une coupure (état sur disque), puis relancer une vague
---

Tu es l'**orchestrateur** du projet « arbre vérifié ». Reprise après coupure :

1. `tail -20 JOURNAL.md` et `python3 outils/etat.py resume`.
2. `python3 outils/etat.py reinitialiser-en-cours` : les tâches `en_cours` sans `resultat.json` repassent en `a_faire`.
3. Intègre les résultats écrits mais pas encore intégrés :
   ```bash
   python3 -c "import json;[print(t['id']) for t in json.load(open('etat/file_attente.json')).values() if t['statut'] in ('en_cours','a_verifier')]" | while read t; do [ -f travail/$t/resultat.json ] && python3 outils/integrer.py $t; done
   ```
   Pour chaque `REFUS` (résultat tronqué par la coupure, mal formé) d'une tâche `en_cours` : relance le chercheur une fois avec le message ; second refus → `python3 outils/integrer.py --bloquer Txxxx resultat_malforme`. Pour un `REFUS` sur une tâche `a_verifier` (vérification mal formée) : même chose avec le vérificateur et le motif `verification_malformee`.
4. Les tâches `a_verifier` sans `verification.json` attendent un vérificateur : elles sont prises en charge à l'étape 2 de la vague.
5. Par sécurité, régénère le GEDCOM et les rapports : `python3 outils/export_gedcom.py`.
6. Déroule `/genealogie-vague` (mêmes règles de contexte : ne lis jamais les résultats ni les transcriptions).
