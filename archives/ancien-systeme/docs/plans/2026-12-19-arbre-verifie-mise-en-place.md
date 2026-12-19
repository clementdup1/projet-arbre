# Arbre vérifié — plan de mise en place

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Mettre en place l'infrastructure (état JSON, scripts, skill partagé, agents, fiches de sources) qui permet à l'orchestrateur de lancer des vagues de recherche prouvant les liens ascendants de l'arbre de Clément.

**Architecture:**
- L'état vit dans `etat/*.json`, la seule source de vérité.
- Les sous-agents écrivent uniquement dans `travail/Txxxx/`.
- `integrer.py` est le seul point d'écriture de l'état ; il régénère `arbre/arbre_verifie.ged`.
- Les méthodes sont dans le skill de projet `.claude/skills/genealogie/` et ses fiches `sources/*.md`.

**Tech Stack:** Python 3.14 (bibliothèque standard + `requests`), pytest, GEDCOM 5.5.1, Claude Code (skills, agents, commandes), Claude in Chrome.

**Spec:** `docs/specs/2026-12-19-arbre-verifie-design.md`

Racine du projet : `/home/clemdup7/Documents/projet-arbre` (noté `$R`). Ce n'est pas un dépôt git : on ne commite pas tant que Clément ne l'a pas demandé.

## Global Constraints

- Gratuit uniquement. Aucune API facturée, aucun abonnement.
- `data/` est en lecture seule.
- Seul `outils/integrer.py` écrit dans `etat/` (en plus de `init_etat.py` à l'amorçage et de `etat.py marquer`).
- `arbre/arbre_verifie.ged` est généré, jamais édité à la main. GEDCOM 5.5.1, UTF-8, `REFN Pxxxx` sur chaque INDI, `REFN PRxxxx` sur chaque SOUR, `QUAY 3` pour A et `QUAY 2` pour B.
- Niveaux de preuve : A (image vue), B (relevé), C (piste, jamais une preuve).
- Confiance : `forte` | `moyenne` | `faible`. `faible` n'entre jamais dans l'arbre.
- Statuts de tâche : `a_faire` | `en_cours` | `a_verifier` | `prouve` | `bloque` | `conflit`.
- Verdicts du vérificateur : `confirme` | `infirme` | `incertain` | `reference_a_corriger`.
- Personnes acquises : Clément (sosa 1), Laurent Pierre Dupin (2), Isabelle Alice Amélie Roch (3), Michel Dupin (4), Marie-Cécile Juliette Emma De Groote (5), Michel Armand Roch (6), Claudine Pierrette Filz (7).
- Écriture des JSON atomique (fichier temporaire puis `os.replace`), UTF-8, `ensure_ascii=False`, `indent=2`.
- Lecture des GEDCOM de `data/` avec `encoding='utf-8-sig', errors='replace'` (le fichier MyHeritage contient des octets invalides).

## Schémas (fixés ici, utilisés par toutes les tâches)

**`etat/personnes.json`** : `{ "P0001": Personne }`

```json
{"id":"P0004","nom":"Dupin","prenoms":"Michel","sexe":"M","sosa":4,"generation":2,
 "branche":"Dupin","statut":"acquis|prouve",
 "naissance":{"date":"4 APR 1949","lieu":"Châlons-sur-Marne, Marne, France","preuves":[]},
 "bapteme":null,"deces":null,"metiers":[],"pere":null,"mere":null,
 "filiation_preuves":[],"notes":[]}
```

Les dates sont au format GEDCOM (`ABT 1750`, `12 MAR 1803`). Pour le père, le sosa vaut 2×sosa de l'enfant ; pour la mère, 2×sosa+1. La branche est héritée de l'enfant aux générations 0 à 2. À partir de la génération 3, c'est le nom du sosa 8 à 15 de qui la personne descend.

**`etat/preuves.json`** : `{ "PR0001": Preuve }`

```json
{"id":"PR0001","type_acte":"naissance|bapteme|mariage|deces|matricule|recensement|index",
 "date":"…","lieu":"…","depot":"AD Marne","cote":"2 E 119/12","vue":"34","url":"…",
 "extrait":"transcription utile","personnes_citees":[{"nom":"…","role":"pere","age":"30"}],
 "niveau":"A|B","confiance":"forte|moyenne","tache":"T0001",
 "verification":{"verdict":"confirme","notes":"…","date":"2026-12-19"},"consulte_le":"2026-12-19"}
```

**`etat/file_attente.json`** : `{ "T0001": Tache }`

```json
{"id":"T0001","personne":"P0004","generation":2,"branche":"Dupin","statut":"a_faire",
 "tentatives":0,"pistes":[],"notes":[],"debloquer_par":null,"motif":null,
 "cree_le":"…","maj_le":"…"}
```

**`travail/Txxxx/resultat.json`** (écrit par le chercheur)

```json
{"tache":"T0001","statut":"trouve|bloque","personne":"P0004",
 "parents":{"pere":ParentPropose|null,"mere":ParentPropose|null},
 "preuves":[PreuveSansId + {"ref":"r1"}],"filiation_preuves":["r1"],
 "faits_enfant":{"naissance":{"date":"…","lieu":"…","preuves":["r1"]}},
 "identification":"argument texte","confiance":"forte|moyenne|faible",
 "essais":["AD51 naissances 1910 Châlons : trouvé vue 34"],"debloquer_par":null,
 "besoin_outil":null,"apprentissages":[{"source":"ad51","texte":"…"}],
 "divergences":["MyHeritage donne … ; l'acte donne …"]}
```

`ParentPropose` = `{"nom","prenoms","sexe","naissance":{date,lieu,preuves:[refs]}|null,"deces":…|null,"metiers":[],"existant":"Pxxxx"|null}`. `existant` sert en cas d'implexe : le parent est déjà dans l'arbre et on le relie au lieu de le créer.

**`travail/Txxxx/verification.json`** (écrit par le vérificateur)

```json
{"tache":"T0001","verdict":"confirme|infirme|incertain|reference_a_corriger",
 "transcription_independante":"…","notes":"…","modele":"opus|sonnet"}
```

## Review Focus

1. **Le parent existe déjà dans l'arbre (implexe).** Avec `existant` renseigné, `integrer` relie la personne existante sans en créer une seconde ni ouvrir une nouvelle tâche pour elle.
2. **Un seul parent est connu (enfant naturel).** Un `pere: null` doit être accepté : la mère est créée, une seule nouvelle tâche est ouverte, et le GEDCOM produit une FAM avec seulement WIFE.
3. **Un résultat ou une vérification est mal formé ou incomplet** (champ manquant, référence `r9` inexistante). `integrer` refuse avec un message clair et ne touche pas à l'état.
4. **On intègre deux fois la même tâche.** Le deuxième appel est refusé : pas de doublon de personnes ni de preuves.
5. **Caractères accentués ou noms longs** (`Marie-Cécile Juliette Emma`, `De Groote`, `Trojer`). L'aller-retour JSON → GEDCOM garde l'UTF-8 intact, avec le nom sous la forme `NAME prénoms /Nom/`.

---

### Task 1 : bibliothèque d'état et CLI `etat.py`

**Files:**
- Create: `$R/outils/etat_lib.py`
- Create: `$R/outils/etat.py`
- Test: `$R/outils/tests/test_etat.py` (+ `outils/tests/conftest.py` avec une fixture `racine_tmp` qui crée un `etat/` vide dans `tmp_path`)

**Interfaces:**
- Produces:
  - `charger(racine: Path) -> Etat`, où `Etat` est une dataclass avec `personnes: dict`, `preuves: dict` et `taches: dict`.
  - `sauver(racine: Path, etat: Etat) -> None` : écriture atomique des trois fichiers.
  - `nouvel_id(d: dict, prefixe: str) -> str` : `"P"` donne `P0001`, `"PR"` donne `PR0001`, `"T"` donne `T0001`, en prenant le maximum existant plus 1.
  - `sosa_vers_generation(sosa: int) -> int` : `sosa.bit_length() - 1`.
  - `prochaine_vague(etat, n: int) -> list[str]` : renvoie les tâches `a_faire`, triées par génération, puis en alternant les branches, puis par id.
  - CLI `python3 outils/etat.py --racine $R resume|prochaine-vague --n 4|marquer T0001 en_cours|reinitialiser-en-cours`.
    - `resume` affiche au plus 15 lignes : le nombre de personnes par génération, les tâches par statut, les liens A et B, la génération maximale.
    - `prochaine-vague` passe les tâches choisies en `en_cours` et affiche leurs ids.
    - `reinitialiser-en-cours` remet en `a_faire` les tâches `en_cours` qui n'ont pas de `travail/Txxxx/resultat.json`.

- [ ] **Step 1 : écrire les tests**
  - `test_nouvel_id` : `{}` donne `P0001` ; `{"P0009":…}` donne `P0010`.
  - `test_sosa_generation` : 1 donne 0, 4 donne 2, 15 donne 3, 16 donne 4.
  - `test_aller_retour` : `sauver` puis `charger` renvoie un état égal, avec `"Marie-Cécile"` intact.
  - `test_prochaine_vague_largeur` : avec des tâches de génération 2 (branches Dupin, Dupin, Roch) et 3 (Filz), `n=3` donne d'abord les deux branches différentes de génération 2, puis la deuxième Dupin.
  - `test_reinitialiser` : une tâche `en_cours` sans dossier revient en `a_faire` ; une tâche avec `resultat.json` reste `en_cours`.
- [ ] **Step 2 :** `cd $R && python3 -m pytest outils/tests/test_etat.py -q`. Attendu : FAIL (module absent).
- [ ] **Step 3 :** implémenter `etat_lib.py` et `etat.py` (argparse).
- [ ] **Step 4 :** relancer. Attendu : PASS.

### Task 2 : export GEDCOM

**Files:**
- Create: `$R/outils/export_gedcom.py`
- Test: `$R/outils/tests/test_export.py`

**Interfaces:**
- Consumes: `charger`, `Etat` (Task 1).
- Produces:
  - `exporter(etat: Etat) -> str` : le texte GEDCOM.
  - `ecrire(racine: Path) -> Path` : écrit `arbre/arbre_verifie.ged`.
  - CLI `python3 outils/export_gedcom.py --racine $R`.
- Structure produite :
  - `HEAD` (GEDC 5.5.1, CHAR UTF-8, LANG French, SOUR ArbreVerifie).
  - Un `INDI @Pxxxx@` par personne : NAME, SEX, BIRT/BAPM/DEAT avec DATE, PLAC et `2 SOUR @PRxxxx@` (+ `3 QUAY`), OCCU, `1 REFN Pxxxx`, `1 NOTE ACQUIS` si la personne est acquise, FAMC et FAMS.
  - Une `FAM @Fn@` par couple de parents (ou parent seul). Elle porte HUSB/WIFE/CHIL et `1 SOUR @PR…@` pour chaque preuve de filiation des enfants.
  - Un `SOUR @PRxxxx@` par preuve : TITL (« Acte de {type_acte} — {lieu} {date} »), AUTH = dépôt, PUBL = cote, `NOTE` avec URL, vue, niveau, confiance, verdict et extrait, `REFN PRxxxx`.
  - `TRLR`.
  - Les lignes de plus de 200 caractères sont coupées en CONC.

- [ ] **Step 1 : écrire les tests**, sur un état minimal (Clément et ses parents acquis ; un grand-père prouvé avec une preuve A et une preuve B ; une mère seule pour le Review Focus n° 2).
  - `test_refn_indi` : `"1 REFN P0001"` est présent pour chaque personne.
  - `test_source_quay` : la preuve A donne `QUAY 3`, la B donne `QUAY 2`.
  - `test_fam_mere_seule` : une FAM contient `1 WIFE` et pas de `1 HUSB`.
  - `test_utf8_nom` : `"1 NAME Marie-Cécile Juliette Emma /De Groote/"` est présent.
  - `test_conc` : aucune ligne ne dépasse 255 caractères quand l'extrait fait 1 000 caractères.
  - `test_relecture` : le texte se relit avec l'analyseur de `outils/pistes.py` (Task 4) si disponible. Sinon, on vérifie que chaque pointeur `@X@` référencé est défini.
- [ ] **Step 2 :** lancer. Attendu : FAIL.
- [ ] **Step 3 :** implémenter.
- [ ] **Step 4 :** relancer. Attendu : PASS.

### Task 3 : `integrer.py`

**Files:**
- Create: `$R/outils/integrer.py`
- Test: `$R/outils/tests/test_integrer.py`

**Interfaces:**
- Consumes: Tasks 1 et 2.
- Produces :
  - `integrer(racine: Path, tache_id: str) -> str`, qui renvoie un résumé d'une ligne et lève `ErreurIntegration(message)` en cas de refus, sans toucher à l'état.
  - CLI `python3 outils/integrer.py --racine $R T0001` (code de sortie 1 avec le message en cas de refus).
- Règles :
  - **`statut: bloque`** : la tâche passe en `bloque`, avec `debloquer_par`, les essais ajoutés aux notes et `tentatives` incrémenté.
  - **`statut: trouve` sans `verification.json`** : la tâche passe en `a_verifier`, sans autre effet.
  - **`statut: trouve` avec une vérification** :
    - `confirme` et confiance `forte` ou `moyenne` : on crée les preuves (`r1` devient `PRxxxx`, avec le bloc `verification`) et les parents (ou on relie l'`existant`), avec le sosa, la génération et la branche calculés et le statut `prouve`. On renseigne `pere`/`mere` et `filiation_preuves` de l'enfant, et on fusionne `faits_enfant` (les dates et lieux existants ne sont jamais écrasés : une différence est ajoutée aux notes). Une tâche `a_faire` est ouverte par nouveau parent créé, avec ses pistes vides. La tâche passe en `prouve`.
    - `confirme` avec confiance `faible` : refus (`ErreurIntegration`).
    - `infirme` ou `incertain` : la tâche passe en `conflit` à la première fois, en `bloque` (motif `conflit_persistant`) si `tentatives` vaut déjà au moins 1.
    - `reference_a_corriger` : la tâche repasse en `a_faire` (motif `reference_a_corriger`) à la première fois, en `bloque` ensuite.
  - **Après chaque intégration** :
    - chaque `apprentissages[i]` est ajouté à `.claude/skills/genealogie/sources/{source}.md`, sous `## Retours terrain`, en créant le fichier s'il manque ;
    - les `divergences` sont ajoutées à `rapports/divergences.md`, avec l'id de tâche et de personne ;
    - `rapports/bloquees.md` est régénéré depuis les tâches `bloque` ;
    - on appelle `export_gedcom.ecrire`.
  - **Refus** : tâche déjà `prouve`, champ obligatoire manquant, référence de preuve inconnue, `niveau` hors A/B.

- [ ] **Step 1 : écrire les tests.**
  - `test_confirme_cree_parents_et_taches` : 2 personnes, 1 preuve et 2 nouvelles tâches ; le sosa du père vaut 2×s et celui de la mère 2×s+1.
  - `test_mere_seule` : une seule nouvelle tâche.
  - `test_existant_implexe` : aucune nouvelle personne, aucune nouvelle tâche pour l'existant, et le lien est posé.
  - `test_double_integration_refusee`.
  - `test_resultat_malforme_etat_intact` : on compare les octets de `etat/*.json` avant et après.
  - `test_infirme_puis_bloque` : `conflit`, puis `bloque` au deuxième passage.
  - `test_reference_a_corriger`.
  - `test_bloque_note_debloquer`.
  - `test_apprentissage_ajoute_a_fiche`.
  - `test_faits_enfant_ne_pas_ecraser`.
- [ ] **Step 2 :** lancer. Attendu : FAIL.
- [ ] **Step 3 :** implémenter.
- [ ] **Step 4 :** relancer. Attendu : PASS. Puis `python3 -m pytest outils/tests -q` : tout passe.

### Task 4 : `pistes.py` (lecture des GEDCOM de `data/`, niveau C)

**Files:**
- Create: `$R/outils/pistes.py`
- Test: `$R/outils/tests/test_pistes.py` (sur les vrais fichiers de `data/`)

**Interfaces:**
- Produces :
  - `lire_gedcom(chemin: Path) -> dict` : `{id: {"nom","prenoms","sexe","naissance":(date,lieu),"deces":(date,lieu),"pere_id","mere_id","notes_urls":[...]}}`.
  - `chercher(nom: str, prenoms: str, annee: int|None) -> list[dict]` : renvoie, dans les deux fichiers de `data/`, les personnes correspondantes avec leurs parents et grands-parents supposés, le fichier source, et les URL citées dans les notes et sources (MyHeritage) ou listées dans `data/ressources_numeriques.txt` pour ce nom (Excel). La comparaison se fait sans accents ni casse, à ±2 ans.
  - CLI `python3 outils/pistes.py "Dupin" "Michel" 1949`, qui affiche au plus 30 lignes, préfixées « PISTE (niveau C, non prouvé) ».

- [ ] **Step 1 : écrire les tests.**
  - `test_michel_dupin` : on trouve un résultat dont le père supposé est « Pierre Fernand Dupin » et la mère « Albertine Yvonne Lefevre », venant du fichier MyHeritage.
  - `test_accents` : `chercher("de groote", "marie cecile", 1950)` trouve Marie-Cécile.
  - `test_encodage` : `lire_gedcom` sur le fichier MyHeritage ne lève pas d'exception et renvoie au moins 460 personnes.
- [ ] **Step 2 :** lancer. Attendu : FAIL.
- [ ] **Step 3 :** implémenter.
- [ ] **Step 4 :** relancer. Attendu : PASS.

### Task 5 : amorçage de l'état

**Files:**
- Create: `$R/outils/init_etat.py`
- Test: `$R/outils/tests/test_init.py`

**Interfaces:**
- Consumes : Tasks 1, 2 et 4.
- Produces : `initialiser(racine: Path) -> None`, qui refuse si `etat/personnes.json` existe déjà. CLI `python3 outils/init_etat.py --racine $R`.
- Contenu créé :
  - les 7 personnes acquises (Global Constraints), avec les faits repris du GEDCOM MyHeritage via `pistes.lire_gedcom` et une note « acquis — source : arbre MyHeritage de Clément, non prouvé » ;
  - les liens parent → enfant entre elles ;
  - les branches : Dupin pour les sosa 4 et 2 et De Groote pour le sosa 5 (le 2 hérite de Dupin), Roch pour les sosa 6 et 3, Filz pour le sosa 7, Dupin pour Clément ;
  - 4 tâches `a_faire`, une par grand-parent (sosa 4 à 7), dont les `pistes` sont remplies par `pistes.chercher` ;
  - les dossiers `travail/`, `arbre/` et `rapports/` ;
  - un export GEDCOM ;
  - une première ligne dans `JOURNAL.md`.

- [ ] **Step 1 : écrire les tests.**
  - `test_init` : 7 personnes, 4 tâches de génération 2 pour les sosa 4 à 7, toutes les personnes au statut `acquis`, le GEDCOM existe.
  - `test_refus_si_existe`.
- [ ] **Step 2 :** lancer. Attendu : FAIL.
- [ ] **Step 3 :** implémenter.
- [ ] **Step 4 :** relancer. Attendu : PASS. Puis lancer pour de vrai : `python3 outils/init_etat.py --racine $R && python3 outils/etat.py --racine $R resume`. Attendu : 7 personnes et 4 tâches `a_faire`.

### Task 6 : skill, agents, commande, CLAUDE.md

**Files:**
- Create: `$R/.claude/skills/genealogie/SKILL.md`, contenant :
  - les règles de preuve (spec §5, mot pour mot sur les niveaux, la confiance, l'identité et les règles complémentaires) ;
  - le déroulé d'une tâche de chercheur, avec sa liste de contrôle bornée : pistes → naissance/baptême → mariage → décès → matricule → recensement → index, budget d'environ 40 appels ;
  - le schéma de `resultat.json` et de `verification.json` (copié de ce plan) ;
  - les consignes de transcription (à la lettre, `[?]` pour ce qui est douteux, jamais inventer) ;
  - les règles Chrome de la spec §3 ;
  - la consigne « lis la fiche de la source avant d'y chercher ; renvoie au principal 10 lignes au plus ».
- Create: `$R/.claude/skills/genealogie/sources/_modele.md`, le modèle d'une fiche : Accès, Couverture, Trouver un registre, Forme des cotes et URL stables, Outils, Pièges, Retours terrain.
- Create: `$R/.claude/skills/genealogie/methodes/` avec les fiches transverses `paleographie.md`, `calendrier-republicain.md`, `latin-registres.md`, `registres-trentin.md`. Chacune est courte au départ (ce qu'il faut savoir pour lire un acte) et sera enrichie ensuite.
- Create: `$R/.claude/agents/chercheur.md` (`model: sonnet`, `effort: high`, outils : tous).
- Create: `$R/.claude/agents/verificateur.md` (`model: opus`, `effort: high`). La consigne du vérificateur :
  - lire uniquement l'acte référencé ;
  - ne pas lire `resultat.json` avant d'avoir écrit sa propre transcription ;
  - comparer ensuite, puis écrire `verification.json`.
- Create: `$R/.claude/agents/verificateur-releve.md` (`model: sonnet`, `effort: high`), même consigne pour le niveau B : réinterroger la source de son côté, et faire un contrôle de cohérence si ce n'est pas possible.
- Create: `$R/.claude/agents/technicien.md` (`model: sonnet`, `effort: high`) : construire et tester les outils dans `outils/sources/`, écrire les fiches, ne jamais toucher à `etat/`.
- Create: `$R/.claude/commands/genealogie-reprendre.md` : le déroulé de reprise de la spec §8 (lire `JOURNAL.md`, `etat.py resume`, `reinitialiser-en-cours`, intégrer les `travail/*/` restés non intégrés, puis faire une vague).
- Create: `$R/.claude/commands/genealogie-vague.md` : le déroulé d'une vague (spec §8), avec les règles de contexte de l'orchestrateur.
- Create: `$R/CLAUDE.md` : le but du projet en 5 lignes, la carte des dossiers, les règles absolues (Global Constraints) et « pour continuer : `/genealogie-reprendre` ».

- [ ] **Step 1 :** écrire les fichiers.
- [ ] **Step 2 : vérifier.** `head -6` de chaque `.claude/agents/*.md` montre le frontmatter avec `name`, `description` et `model`. `grep -c "QUAY\|niveau" .claude/skills/genealogie/SKILL.md` est supérieur à 0.

### Task 7 : reconnaissance des sources (techniciens, en parallèle par zone)

L'orchestrateur lance 4 techniciens (agent `technicien`), en parallèle, avec Chrome si disponible (au plus 2 à la fois sur Chrome) :
1. **France Nord-Est** : AD Marne, AD Aisne, registres matricules et recensements de ces départements, MatchID, Mémoire des hommes et Grand Mémorial.
2. **France Nord et Doubs** : AD Pas-de-Calais, AD Nord, AD Doubs.
3. **Belgique et Suisse** : Archives de l'État en Belgique (search.arch.be), Archives de l'État de Berne.
4. **Trentin** : Nati in Trentino, Antenati, archives diocésaines de Trente, FamilySearch (ce qui est visible sans compte).

**Livrable par source :**
- une fiche `sources/<code>.md` remplie selon le modèle, avec au moins un exemple réel d'acte trouvé (URL, cote, vue) qui prouve que la marche décrite fonctionne ;
- si l'accès par script est possible, un outil `outils/sources/<code>.py` avec un test réseau marqué `@pytest.mark.reseau` ;
- le cas échéant, la mention « Chrome requis » ou « connexion requise ».

Chaque technicien renvoie au principal au plus 10 lignes : sources couvertes, accès (script / Chrome / connexion / inaccessible), outils créés.

- [ ] **Step 1 :** lancer les 4 techniciens.
- [ ] **Step 2 : vérifier.** `ls .claude/skills/genealogie/sources/` liste au moins 10 fiches. Chaque fiche a une section « Exemple vérifié » non vide (`grep -L "Exemple vérifié" sources/*.md` ne renvoie rien d'autre que `_modele.md`).
- [ ] **Step 3 :** `python3 -m pytest outils/tests -q -m "not reseau"` passe ; les tests `reseau` sont lancés une fois et leur résultat est noté dans `JOURNAL.md`.

### Task 8 : vague d'essai

- [ ] **Step 1 :** dérouler `/genealogie-vague` sur les 4 tâches de génération 2.
- [ ] **Step 2 : vérifier.**
  - `etat.py resume` montre chaque tâche en `prouve`, `bloque` ou `conflit`, aucune en `en_cours`.
  - `arbre/arbre_verifie.ged` contient de nouvelles personnes avec `REFN`.
  - Chaque nouvelle preuve a une URL et un verdict `confirme`.
- [ ] **Step 3 :** faire le bilan à Clément : liens prouvés, bloqués et pourquoi, divergences avec MyHeritage. Ajuster la taille des vagues et le budget si besoin.
