# Refonte : recherche pilotée par les index

Remplace la conception du 2026-12-19 (`2026-12-19-arbre-verifie-design.md`, archivée).

## Pourquoi

L'ancien système (orchestrateur IA + chercheur + vérificateur par lien, captures Chrome) coûtait des
centaines de milliers de tokens par lien et avançait lien par lien : 26 liens prouvés en une journée,
beaucoup de vagues entièrement bloquées. Clément veut une recherche autonome, économe, qui procède
comme un généalogiste : d'abord les index, puis l'image seulement quand c'est utile.

## Décisions de Clément (2026-12-19)

- **On fait confiance aux index.** Un relevé d'index qui nomme les parents, rattaché sans ambiguïté
  à la personne, entre dans l'arbre (niveau B, confiance `moyenne` ; `forte` si deux actes distincts
  concordent). Pas de vérificateur systématique.
- **Sans index, la personne passe en pause.** La lecture intelligente des registres (images) viendra
  plus tard, dans une seconde phase, sur les personnes en pause.
- Une piste qui ne donne rien est laissée : on passe à une autre branche.
- Règles conservées : gratuit uniquement ; `data/` en lecture seule ; branches belge (De Groote) et
  italiennes (Filz, Bisoffi) jamais fondées sur MyHeritage/Excel ; jamais d'identifiants saisis.

## Conception

Un **moteur Python** (`outils/chercher.py`) remplace l'orchestrateur IA. Il tourne seul, borné par
un nombre de personnes et un budget.

Pour chaque personne dont un parent manque (ordre : génération basse d'abord, branches alternées,
pénalité aux échecs) :

1. **Profil** : nom, prénoms, sexe, naissance connue ou fenêtre estimée depuis l'enfant (16-55 ans),
   lieu (le sien, sinon celui de l'enfant), conjoint (l'autre parent de l'enfant), pays.
2. **Index par script** (gratuits, sans IA) : MatchID (décès France depuis 1970 : précise la naissance),
   Nati in Trentino (naissances 1815-1923 avec parents), Agatha (Belgique, actes avec rôles).
3. **Éclaireur Chrome** (option `--chrome`) : un appel `claude -p` court qui lit en texte les index de
   FamilySearch (session de Clément) puis Geneanet (relevés seulement, pas les arbres) et rend du JSON.
4. **Rapprochement** en Python : score nom / prénoms / année / lieu / conjoint. Accepté si net ;
   ambigu → un arbitrage IA court (texte seul, Haiku) ; toujours ambigu → pause « homonymes ».
5. **Intégration** : un acte retenu donne tous ses personnages. Un mariage relie les deux époux à
   leurs quatre parents. Les parents sont créés (ou rapprochés d'une personne existante : implexe),
   avec leur fenêtre de recherche déduite (âge, lieu), et entrent à leur tour dans la file.
6. **Pause** : toutes les sources applicables essayées sans trouver les parents → `pause_sans_index`
   (ce qui a été tenté est noté). Panne réseau / 503 → `a_reessayer`, sans pénalité.

Chaque appel à Claude est minimal (prompt système remplacé, aucun outil sauf ceux de Chrome pour
l'éclaireur, dossier de travail vide, pas de CLAUDE.md, pas de plugins) et son coût est journalisé
(`etat/couts.jsonl`). Le moteur s'arrête au budget.

## Approches considérées

- **Garder les agents, mieux bornés** (plan-amelioration P0/P1) : moins cher, mais garde le coût
  quadratique des boucles d'agent et l'unité « lien ».
- **Moteur Python + appels IA ponctuels** (retenu) : le travail mécanique (requêtes, scores,
  état, file) ne coûte rien ; l'IA ne sert qu'à lire des pages d'index et à trancher les cas ambigus.
- **Tout en script, sans IA** : impossible pour FamilySearch/Geneanet (connexion, anti-robot).

## Fichiers

- `etat/personnes.json`, `etat/preuves.json` : inchangés dans leur forme (le GEDCOM s'exporte comme avant).
- `etat/recherches.json` : une entrée par personne recherchée (statut, sources essayées, notes).
- `travail/index/Pxxxx.json` : cache des réponses d'index (on ne réinterroge pas).
- `rapports/recherche.md` : rapport de la dernière passe ; `etat/couts.jsonl` : coûts.
- `etat/file_attente.json` et `travail/Txxxx/` : historique de l'ancien système, plus utilisés.

## Hors périmètre (phase 2)

Lecture des registres (tables décennales puis acte) pour les personnes en pause.
