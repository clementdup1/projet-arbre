# Arbre vérifié — conception (2026-12-19)

## 1. Intention

Clément veut un **nouvel arbre GEDCOM ascendant** où **chaque lien parent→enfant est prouvé par un document en accès libre**. Son arbre MyHeritage actuel (`data/1bb463_4631577p61j24bb2bkhf46_A.ged`, 468 personnes, 334 ancêtres, jusqu'à 13 générations) a été construit à la main et peut contenir des erreurs. On ne recopie pas des morceaux d'arbres trouvés en ligne : on reconstruit, preuve à l'appui, et on remonte le plus loin possible.

Pour l'instant on ne fait que **remonter** l'arbre. La descente (frères, sœurs, cousins) viendra plus tard.

## 2. Objectifs, non-objectifs, anti-objectifs

**Objectifs**
- Un GEDCOM `arbre/arbre_verifie.ged` qui grandit de façon régulière.
- Un fichier de preuves (`etat/preuves.json`) relié au GEDCOM par identifiants : chaque preuve donne l'URL de l'acte, sa cote, la vue et la transcription utile.
- Des méthodes de recherche écrites dans des fiches réutilisables par n'importe quel agent, et enrichies au fil des recherches.
- Des outils (scripts Python) écrits par un agent technicien pour interroger les sites d'archives.
- Un travail qui survit à une coupure (tokens, session fermée) : tout l'état est sur disque et on peut reprendre à tout moment.

**Non-objectifs (pour l'instant)**
- La descente de l'arbre et les collatéraux. Ils ne sont cherchés que s'ils servent à prouver un lien ascendant, par exemple un frère dont l'acte de mariage nomme les parents.
- Télécharger et stocker les images d'actes : on garde l'URL et la transcription (décision de Clément).

**Anti-objectifs : ce qui ferait échouer le projet même si « ça marche »**
- Un lien ajouté sur la seule foi d'un arbre en ligne (Geneanet, MyHeritage, Filae, l'Excel 2021 ou le GEDCOM MyHeritage).
- Une recherche qui bloque tout le reste sur un cul-de-sac.
- Une session principale dont le contexte gonfle jusqu'à dégrader l'orchestration : le principal ne lit jamais de transcriptions ni de pages web.
- Toute option payante (abonnements, API facturée).

## 3. Contraintes

- **Gratuit uniquement.** Accès libre, ou compte gratuit plus tard si Clément en crée.
- **Outils d'accès.** Les agents disposent de la recherche web, d'un agent de lecture de pages (`web-fetch`), de `curl` et de Python. Ils ont aussi **Claude in Chrome**, installé par Clément le 2026-12-19, qui pilote son vrai Chrome. Un agent peut lire une image d'acte, soit téléchargée temporairement dans le scratchpad, soit vue en capture d'écran dans Chrome. Elle n'est pas conservée.
- **Règles Chrome.**
  - Les scripts et les API passent en premier ; Chrome sert quand une visionneuse JavaScript ou une connexion l'impose.
  - Chaque agent travaille dans son propre onglet et le ferme à la fin.
  - Au plus 2 agents utilisent Chrome en même temps.
  - Navigation limitée aux sites d'archives et de généalogie, en lecture seule. Aucun formulaire de compte, aucun paiement, aucune saisie d'identifiants : si une connexion est nécessaire, la tâche passe en `bloque` avec `debloquer_par: connexion_<site>` et Clément se connecte lui-même.
  - Les comptes gratuits (FamilySearch, Archives de l'État en Belgique, Geneanet), si Clément les ouvre dans Chrome, sont utilisés via sa session.
- **Données d'entrée.** `data/1bb463_…_A.ged` est l'arbre MyHeritage de Clément. `data/Arbre_Genealogique_Laurent_DUPIN.ged` est la conversion de l'Excel 2021 de Laurent (2 569 personnes), avec ses 706 liens listés dans `data/ressources_numeriques.txt`. Tous deux sont des **pistes (niveau C)**, jamais des preuves.
- **Point de départ.** Clément, ses parents et ses 4 grands-parents sont **certains** : on les prend comme acquis, marqués `ACQUIS` et sans preuve. Les **8 arrière-grands-parents ne sont pas certains** : le premier lien à prouver est grand-parent → ses parents.
  - Michel Dupin (° 1949 Châlons-sur-Marne)
  - Marie-Cécile De Groote (° 1950 Bourguignon-sous-Montbavin, Aisne)
  - Michel Armand Roch (° 1930 Valentigney, Doubs)
  - Claudine Pierrette Filz (° 1936 Vieux-Charmont, Doubs)
- **En cas de désaccord, l'acte gagne.** Si un acte contredit l'arbre MyHeritage, on suit l'acte et la divergence est consignée dans un rapport pour Clément.
- **Contexte de la session principale.** Les sous-agents écrivent leurs résultats dans des fichiers et ne renvoient qu'un statut court (10 lignes au plus).

## 4. Approches envisagées

1. **Sessions pilotées par l'orchestrateur (retenue).** La session principale lance des vagues de sous-agents. L'état est sur disque et une nouvelle session reprend via une commande. Choisie par Clément : visibilité, correction en route, coût inclus dans l'abonnement.
2. **La même chose en boucle automatique (`/loop`).** Même architecture, déclencheur automatique. Prévue pour plus tard, une fois la méthode rodée.
3. **Orchestrateur Python externe sur l'API Claude.** Écartée : facturée à part, donc payante.

## 5. Règles de preuve

### Niveaux de preuve
- **A — image vue.** L'acte est consulté en image (URL stable ou à défaut cote + vue + URL de la visionneuse). Le chercheur le transcrit, puis un vérificateur le relit sans connaître la conclusion du chercheur.
- **B — relevé.** Un index ou relevé fiable cite un acte précis (date, lieu, cote ou référence) sans que l'image soit vue. Exemples : index des Archives de l'État en Belgique, base des naissances du Trentin, relevés d'associations, MatchID. **Accepté par Clément**, le lien est marqué « relevé, image non vue ». Le vérificateur réinterroge la source de son côté.
- **C — piste.** Arbres en ligne, notre Excel, notre GEDCOM MyHeritage, correspondances MyHeritage. **Jamais suffisant.** Sert seulement à savoir où et quoi chercher.

### Documents qui prouvent une filiation, par ordre de préférence
1. L'acte de naissance ou de baptême de l'enfant, qui nomme les parents.
2. L'acte de mariage de l'enfant. Après 1792 en France, il nomme les parents et donne souvent l'âge et le lieu de naissance. Avant 1792, c'est variable.
3. L'acte de décès de l'enfant, s'il nomme les parents (souvent au XIXᵉ siècle).
4. La fiche matricule militaire (nés vers 1850-1920 en France), qui nomme les parents.
5. Le recensement, quand le ménage indique « fils » ou « fille » du chef. C'est une preuve de moindre force, à croiser.
6. Les tables décennales et les index. Elles valent preuve de niveau B pour un acte précis.

### Règle d'identité
Prouver « l'acte nomme Jean X et Marie Y comme parents d'un Pierre X » ne suffit pas. Il faut que **ce Pierre X soit bien la personne de notre arbre**. Chaque résultat contient donc un **argument d'identification** : âge et lieu de naissance donnés dans un acte déjà prouvé, cohérence des dates, du métier et du conjoint, absence d'homonyme dans la paroisse sur la période. Un homonyme possible non écarté donne une confiance réduite, voire un blocage.

### Règles complémentaires (choix de l'orchestrateur, issus de la relecture)
- **Sources inaccessibles par script.** Une visionneuse JavaScript se consulte via Chrome, ce qui permet le niveau A. Si une connexion est requise et que Clément n'est pas connecté, on cherche un relevé (B). S'il n'y en a pas, la tâche passe en `bloque` avec `debloquer_par: connexion_<site>`. La reconnaissance de la phase 0 établit pour chaque département ce qui est accessible.
- **Liens uniquement en B.** Ils sont acceptés (décision de Clément), sans limite de nombre à la suite. Ils sont visibles dans le GEDCOM (`QUAY 2` pour B, `QUAY 3` pour A) et comptés dans le tableau de bord. Quand le relevé ne peut pas être réinterrogé de façon indépendante (une seule transcription existante), le vérificateur ne fait pas que répéter le chercheur : il contrôle la cohérence (dates, âges, lieux, homonymes, autres actes de la famille). Si cette cohérence n'apporte rien de plus, la confiance reste `moyenne` et c'est noté.
- **Référence inexploitable.** Si le vérificateur ne peut pas ouvrir l'acte cité (URL morte, vue introuvable), ce n'est pas un `conflit`. La tâche revient au chercheur avec le motif `reference_a_corriger`, une seule fois, puis passe en `bloque`.

### Confiance et condition d'entrée dans l'arbre
- **Confiance** : `forte` pour un acte de catégorie 1 ou 2 en niveau A, avec identification solide. `moyenne` pour le niveau B, un recensement ou un acte de décès. `faible` : le lien n'entre pas dans l'arbre et reste en attente.
- **Entrée dans l'arbre** : un lien n'entre dans le GEDCOM que si le **vérificateur confirme**. En cas de désaccord, la tâche passe en `conflit`. Une nouvelle recherche indépendante peut être lancée une fois. Si le désaccord persiste, la tâche est signalée à Clément.

## 6. Architecture des fichiers

```
projet-arbre/
├── CLAUDE.md                     # règles du projet + comment reprendre
├── JOURNAL.md                    # journal des sessions (court, ajouté par l'orchestrateur)
├── data/                         # entrées, LECTURE SEULE
├── etat/                         # source de vérité (JSON)
│   ├── personnes.json            # personnes, faits, parents (+ id de preuve par lien)
│   ├── preuves.json              # une entrée par preuve
│   └── file_attente.json         # tâches et leur statut
├── travail/T0001/                # brouillons d'une tâche (résultat, vérification, notes)
├── arbre/arbre_verifie.ged       # GÉNÉRÉ depuis etat/ (jamais édité à la main)
├── rapports/                     # divergences avec MyHeritage, tâches bloquées, tableau de bord
├── outils/                       # scripts Python (technicien) + tests
└── .claude/
    ├── skills/genealogie/        # le skill partagé
    │   ├── SKILL.md              # règles de preuve, déroulé d'une tâche, formats
    │   └── sources/*.md          # une fiche par site d'archives / base
    ├── agents/                   # chercheur.md, verificateur.md, technicien.md
    └── commands/genealogie-reprendre.md
```

**Le GEDCOM est généré.** La source de vérité est `etat/*.json`. `outils/export_gedcom.py` produit `arbre/arbre_verifie.ged` (GEDCOM 5.5.1, UTF-8) :
- chaque `INDI` porte `1 REFN P0007` ;
- chaque source porte `1 REFN PR0012`, la cote et la vue en `PAGE`, l'URL et le niveau (A/B) ;
- les personnes acquises portent une note `ACQUIS`.

Ces identifiants font le lien avec le JSON. On évite ainsi qu'un agent casse le GEDCOM ou que deux agents écrivent en même temps.

**Un seul point d'écriture.** Les sous-agents n'écrivent que dans leur dossier `travail/Txxxx/`. Seul `outils/integrer.py` modifie `etat/`. Il valide le format, crée les personnes et les preuves, ouvre les nouvelles tâches (une par parent prouvé), régénère le GEDCOM et ajoute les apprentissages aux fiches de méthode.

### Contenu minimal
- **Une preuve** : id, type d'acte, date, lieu, dépôt (archives), cote, vue, URL, extrait transcrit utile (personnes nommées, âges, métiers, domiciles), niveau, chercheur, vérificateur, verdict, date de consultation.
- **Une tâche** : id, personne visée, génération, branche, statut (`a_faire`, `en_cours`, `a_verifier`, `prouve`, `bloque`, `conflit`), tentatives, pistes (extraites des données C), notes, et `debloquer_par` (par exemple « compte FamilySearch », « Chrome », « registre lacunaire »).

## 7. Les agents

| Rôle | Modèle / réflexion | Mission | Renvoie au principal |
|---|---|---|---|
| **Orchestrateur** (session principale) | Opus | Choisit les vagues, lance les agents, appelle `integrer.py`, tient `JOURNAL.md`. Ne lit pas les transcriptions. | — |
| **Chercheur** | Sonnet, réflexion élevée | Une tâche = prouver les parents d'une personne. Suit le skill, cherche, transcrit, écrit `travail/Txxxx/resultat.json`. | Statut + une ligne |
| **Vérificateur** | Opus, réflexion élevée pour lire une image (A) ; Sonnet pour un relevé (B) | Reçoit seulement la référence de l'acte (URL, cote, vue) et la question « qui sont les parents de X selon cet acte ? ». Transcrit de son côté, compare au résultat du chercheur, écrit `verification.json` (confirme / infirme / incertain). | Verdict + une ligne |
| **Technicien** | Sonnet, réflexion élevée | Construit et teste les outils d'accès aux sources, écrit et met à jour les fiches `sources/*.md`. Lancé au démarrage (reconnaissance) puis à la demande quand un chercheur signale un `besoin_outil`. | Liste des outils et fiches créés |

Si les définitions d'agents de `.claude/agents/` ne sont pas reconnues dans la session en cours, l'orchestrateur lance des agents génériques avec le modèle voulu. Le rôle est alors donné par la fiche du rôle à lire en premier.

## 8. Déroulé

### Phase 0 : mise en place (une fois)
1. Créer le squelette : dossiers, schémas JSON, `integrer.py`, `export_gedcom.py`, `etat.py` (tableau de bord et prochaine vague), `pistes.py` (lit les deux GEDCOM de `data/` pour donner des pistes C sur une personne), le skill, les définitions d'agents, `CLAUDE.md` et la commande de reprise.
2. Initialiser `etat/` : Clément, ses parents et ses 4 grands-parents en `ACQUIS`, plus 4 tâches « prouver les parents de [grand-parent] ».
3. **Reconnaissance par les techniciens, en parallèle par zone.** Pour chaque source, il faut établir :
   - ce qui est accessible sans compte ;
   - si les images ou les index sont récupérables par script (IIIF, API, pages HTML), ou seulement via Chrome ;
   - pour Chrome, la marche à suivre pas à pas (URL d'entrée, recherche d'un registre, navigation jusqu'à la vue, zoom), pour que chaque chercheur n'ait pas à la redécouvrir ;
   - les cotes et la couverture par période ;
   - un outil testé, ou sinon la marche manuelle à suivre.

   Zones et sources candidates, à confirmer par le technicien :
   - **France** :
     - archives départementales de la Marne, de l'Aisne, du Pas-de-Calais, du Nord et du Doubs (état civil, registres paroissiaux, recensements, registres matricules) ;
     - MatchID (décès depuis 1970) ;
     - Mémoire des hommes et Grand Mémorial ;
     - relevés gratuits (Geneanet et associations).
   - **Belgique (Flandre-Orientale)** : Archives de l'État (search.arch.be), recherche de personnes ; on vérifiera ce qui est visible sans compte.
   - **Suisse (canton de Berne)** : Archives de l'État de Berne (registres paroissiaux et d'état civil, Villeret).
   - **Trentin** : base des naissances du Trentin (« Nati in Trentino »), Antenati, archives diocésaines de Trente.

### Une vague (répétée)
1. `etat.py prochaine-vague --n 4` choisit les tâches `a_faire`. Priorité aux générations les plus basses, en mélangeant les branches, pour une **progression en largeur**.
2. Les chercheurs sont lancés en parallèle, en arrière-plan.
3. À chaque fin de recherche, si le résultat est `trouve`, un vérificateur est lancé sur cette tâche.
4. Selon le verdict, l'orchestrateur lance `integrer.py Txxxx`. L'état est mis à jour, les nouvelles tâches sont créées et le GEDCOM est régénéré.
5. Une ligne est ajoutée dans `JOURNAL.md`.

### Culs-de-sac
- Chaque chercheur suit une **liste de contrôle bornée** : pistes, acte de naissance, acte de mariage, acte de décès, matricule, recensement, index. Il a un budget indicatif d'une quarantaine d'appels d'outils.
- Une fois la liste épuisée sans preuve, la tâche passe en `bloque`, avec ce qui a été essayé et `debloquer_par`. **On passe immédiatement à la suite.**
- Les tâches bloquées sont listées dans `rapports/bloquees.md`. Elles seront retentées quand un déblocage arrivera (compte gratuit, Chrome, nouvel outil).

### Budget et contexte
- Par défaut, des vagues de 4 tâches, avec 4 chercheurs et au plus 4 vérificateurs en parallèle.
- L'orchestrateur enchaîne les vagues tant que son contexte reste raisonnable. Ensuite, il écrit l'état dans `JOURNAL.md` et propose à Clément de vider la session (`/clear`) puis de lancer `/genealogie-reprendre`.
- Clément peut arrêter à tout moment : l'état est toujours sur disque après chaque intégration.

### Reprise
Après une coupure, `/genealogie-reprendre` :
- lit `JOURNAL.md` et `etat.py resume` ;
- remet en `a_faire` les tâches restées `en_cours` sans résultat ;
- intègre les résultats déjà écrits mais pas intégrés ;
- relance une vague.

## 9. Méthodes partagées

- `SKILL.md` contient les règles de la section 5, le déroulé d'une tâche, les formats JSON et les consignes de transcription. On transcrit à la lettre ce qui est lisible et on marque `[?]` ce qui est douteux, sans inventer.
- `sources/<site>.md` : une fiche par source, avec l'URL de recherche, la manière de trouver un registre, la forme des cotes, les outils disponibles, les pièges et la couverture par période.
- **Apprentissages.** Chaque résultat de chercheur contient un champ `apprentissages`. `integrer.py` les ajoute à la fiche concernée, dans une section « Retours terrain ». Le technicien les nettoie périodiquement. Personne d'autre n'écrit directement dans les fiches, ce qui évite les conflits d'écriture.
- On ajoute aussi des fiches transverses quand le besoin apparaît : paléographie, latin des registres, calendrier républicain, italien et allemand des registres du Trentin.

## 10. Laissé au constructeur

- Le détail des schémas JSON et la numérotation des identifiants.
- La façon exacte d'attacher les citations dans le GEDCOM (événement de naissance de l'enfant et/ou enregistrement `FAM`), tant que tout reste lisible par les logiciels courants.
- Le choix et la conception des outils par source, selon ce que la reconnaissance révèle.
- La taille des vagues (4 par défaut) et le budget d'appels par tâche, à ajuster après les premières vagues.
- Le moment de passer en boucle automatique (option 2), à proposer à Clément après 2 ou 3 vagues propres.
