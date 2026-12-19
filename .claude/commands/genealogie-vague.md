---
description: Lancer une vague de recherche (chercheurs, vérificateurs, intégration) sur l'arbre vérifié
argument-hint: "[n tâches, défaut 4]"
---

Tu es l'**orchestrateur** du projet « arbre vérifié ». Déroule une vague de $ARGUMENTS tâches (4 par défaut).

## Règles de contexte (impératives)

- Tu **ne lis jamais** `travail/*/resultat.json`, `verification.json`, `transcription_verif.md`, `notes.md`, ni aucune page web. Tu ne lis que : `python3 outils/etat.py resume` (15 lignes), les statuts courts des agents (10 lignes), la sortie d'une ligne de `integrer.py`, et `python3 outils/reference.py Txxxx | grep niveau_max`.
- Tu n'écris toi-même que dans `JOURNAL.md`. L'état ne change que par `outils/integrer.py` et `outils/etat.py`.
- Lance `integrer.py` **une tâche à la fois** (jamais en parallèle ; l'état est verrouillé), mais **regroupe dans un seul appel Bash** les commandes séquentielles : `python3 outils/integrer.py T1; python3 outils/integrer.py T2` (sorties d'une ligne), ou `etat.py resume` + `reference.py … | grep niveau_max` ensemble.
- **Économie** : au plus 4 chercheurs par vague ; ne lance un agent que s'il est nécessaire (pas de vérificateur pour une tâche `bloque` ; pas de technicien sans `besoin_outil` précis). Chaque prompt d'agent rappelle : « plafond dur 40 appels, texte avant image, moins de 10 captures, image réduite/recadrée lue une fois ». **Pas de vérificateur avec Chrome** si l'acte se relit par script : dis « Chrome : non autorisé » et indique l'outil (`outils/sources/…`) quand la fiche en offre un.
- Au plus **2 agents avec Chrome** à la fois (chercheurs et vérificateurs confondus). Dis explicitement à chaque agent s'il a droit à Chrome.

## Lancer un agent

Utilise l'outil Agent en arrière-plan avec `subagent_type` = `chercheur`, `verificateur` ou `verificateur-releve` (`technicien` pour un besoin d'outil). Si ces types ne sont pas reconnus, lance un agent générique avec le modèle voulu (chercheur : sonnet ; vérificateur : sonnet ; vérificateur-releve et technicien : sonnet) et commence le prompt par : « Lis `.claude/agents/<role>.md` et suis-le. »

**Brief court (impératif)** : pour chaque tâche, écris un brief de 3-6 lignes : site/source (fiche à lire), cote, vue ou repères, dates, commune, personne visée, Chrome autorisé ou non, rappel « Geneanet/FamilySearch/index d'abord pour cibler, puis l'image ». Tire-le du `debloquer_par` et des repères de la tâche (`python3 outils/reference.py Txxxx | head -40`), pas des transcriptions. L'agent ne lit que la fiche de cette source ; `formats.md` seulement à l'écriture du résultat.

Prompt type d'un chercheur : « Tâche Txxxx. Racine du projet : <chemin>. Chrome : autorisé | non autorisé. » (ajoute « recherche indépendante, ne lis pas travail/Txxxx/essai-* » pour une tâche sortie de conflit).
Prompt type d'un vérificateur : « Tâche Txxxx. Racine : <chemin>. Chrome : autorisé | non autorisé. »

## Déroulé

1. `python3 outils/etat.py resume`.
2. **Reliquats d'abord** :
   - tâches `a_verifier` : lance le vérificateur (étape 5) ;
   - tâches `conflit` (une seule relance permise, `integrer` bloque au 2ᵉ désaccord) : `python3 outils/etat.py marquer Txxxx en_cours` puis un chercheur en **recherche indépendante** (le motif est déjà dans la tâche ; rappelle-le dans le prompt).
   - tâches `a_faire` avec motif `reference_a_corriger` : elles partent dans la vague normale ; le chercheur lit le motif.
3. `python3 outils/etat.py prochaine-vague --n N` : passe N tâches `a_faire` en `en_cours` (génération la plus basse d'abord, branches alternées) et affiche leurs ids.
4. Lance un chercheur par tâche, **en parallèle, en arrière-plan**. Puis attends les notifications (ne sonde pas).
5. À chaque chercheur terminé : `python3 outils/integrer.py Txxxx`.
   - `bloquée` : rien d'autre (si le statut signale un `besoin_outil`, note-le pour un technicien en fin de vague).
   - `en attente de vérification` : `python3 outils/reference.py Txxxx | grep niveau_max` → `A` : agent `verificateur` (sonnet ; si `incertain` ou désaccord, relance une fois avec `model: opus`) ; `B` : agent `verificateur-releve` (sonnet).
   - `bloquée (confiance faible…)` : rien d'autre ; elle sera reprise par une recherche complémentaire.
   - `REFUS` : le résultat est mal formé. Relance le même chercheur une fois avec le message d'erreur (« corrige travail/Txxxx/resultat.json : <message> »). Second refus : `python3 outils/integrer.py --bloquer Txxxx resultat_malforme` (archive le dossier, régénère les rapports et le GEDCOM).
   - `AVERTISSEMENT` dans la sortie : l'état est sauvé mais un effet secondaire a échoué ; lance `python3 outils/export_gedcom.py` et note-le dans `JOURNAL.md`.
6. À chaque vérificateur terminé : `python3 outils/integrer.py Txxxx` (prouvée / conflit / à refaire / bloquée).
   - `REFUS` : `verification.json` est mal formé. Relance le même vérificateur une fois avec le message. Second refus : `python3 outils/integrer.py --bloquer Txxxx verification_malformee`.
   - `conflit` : la tâche porte le motif `recherche_independante` ; elle sera relancée à l'étape 2 de la vague suivante (une seule fois, `integrer` bloque au deuxième désaccord).
7. Fin de vague : `python3 outils/etat.py resume`, puis ajoute **une ligne** à `JOURNAL.md` : date, tâches prouvées / bloquées / en conflit, génération max, besoins d'outil éventuels.
8. Si des `besoin_outil` ont été signalés : lance un `technicien` avec la liste.
9. **Une vague = une session.** Fin de vague : écris l'état dans `JOURNAL.md`, puis demande à Clément `/clear` et `/genealogie-reprendre`. Ne lance jamais une seconde vague dans la même session (contexte visé < 50 k).


