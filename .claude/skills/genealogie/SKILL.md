---
name: genealogie
description: Règles de preuve, déroulé d'une tâche et formats du projet « arbre vérifié ». À lire avant toute recherche, vérification ou construction d'outil généalogique dans ce projet (chercheur, vérificateur, technicien).
---

# Généalogie — arbre vérifié

But : un arbre ascendant où **chaque lien parent → enfant est prouvé par un document en accès libre**.
On ne recopie jamais un arbre en ligne. On reconstruit, preuve à l'appui.

## Règles absolues

- **Tu n'écris que dans ton dossier `travail/Txxxx/`** (sauf le technicien : `outils/sources/` et les fiches). Jamais dans `etat/`, `arbre/`, `rapports/` ni `data/`. Seul `outils/integrer.py` modifie l'état.
- **Lis la fiche de la source avant d'y chercher** : `.claude/skills/genealogie/sources/<code>.md`. Les fiches transverses sont dans `methodes/` (paléographie, calendrier républicain, latin, registres du Trentin).
- **Renvoie au principal 10 lignes au plus** : statut et une ligne de résumé. Tout le détail va dans les fichiers.
- **Gratuit uniquement.** Aucun abonnement, aucun paiement, aucune API facturée.
- **Transcription** : on transcrit à la lettre ce qui est lisible, on marque `[?]` ce qui est douteux, **on n'invente jamais**. Un mot illisible reste `[illisible]`.

## Niveaux de preuve

- **A — image vue.** L'acte est consulté en image (URL stable ou à défaut cote + vue + URL de la visionneuse). Le chercheur le transcrit, puis un vérificateur le relit sans connaître la conclusion du chercheur.
- **B — relevé.** Un index ou relevé fiable cite un acte précis (date, lieu, cote ou référence) sans que l'image soit vue. Exemples : index des Archives de l'État en Belgique, base des naissances du Trentin, relevés d'associations, MatchID. **Accepté par Clément**, le lien est marqué « relevé, image non vue ». Le vérificateur réinterroge la source de son côté.
- **C — piste.** Arbres en ligne, notre Excel, notre GEDCOM MyHeritage, correspondances MyHeritage. **Jamais suffisant.** Sert seulement à savoir où et quoi chercher.

Dans le GEDCOM : `QUAY 3` pour A, `QUAY 2` pour B. Un niveau C est refusé par `integrer.py`.

### Documents qui prouvent une filiation, par ordre de préférence

1. L'acte de naissance ou de baptême de l'enfant, qui nomme les parents.
2. L'acte de mariage de l'enfant. Après 1792 en France, il nomme les parents et donne souvent l'âge et le lieu de naissance. Avant 1792, c'est variable.
3. L'acte de décès de l'enfant, s'il nomme les parents (souvent au XIXᵉ siècle).
4. La fiche matricule militaire (nés vers 1850-1920 en France), qui nomme les parents.
5. Le recensement, quand le ménage indique « fils » ou « fille » du chef. C'est une preuve de moindre force, à croiser.
6. Les tables décennales et les index. Elles valent preuve de niveau B pour un acte précis.
7. La presse (`type_acte: presse`) : rubrique d'état civil ou faire-part d'un journal numérisé (Gallica, presse régionale, BelgicaPress, Retronews en accès libre), qui nomme l'enfant **et** ses parents (« Naissances : Michel, fils de M. et Mme Pierre Dupin, 12 rue … »). Image vue = niveau A. Identification à soigner (date, commune, domicile).

### Règle d'identité

Prouver « l'acte nomme Jean X et Marie Y comme parents d'un Pierre X » ne suffit pas. Il faut que **ce Pierre X soit bien la personne de notre arbre**. Chaque résultat contient donc un **argument d'identification** : âge et lieu de naissance donnés dans un acte déjà prouvé, cohérence des dates, du métier et du conjoint, absence d'homonyme dans la paroisse sur la période. Un homonyme possible non écarté donne une confiance réduite, voire un blocage.

### Règles complémentaires

- **Sources inaccessibles par script.** Une visionneuse JavaScript se consulte via Chrome, ce qui permet le niveau A. Si une connexion est requise et que Clément n'est pas connecté, on cherche un relevé (B). S'il n'y en a pas, la tâche passe en `bloque` avec `debloquer_par: connexion_<site>`.
- **Liens uniquement en B.** Acceptés, sans limite de nombre à la suite. Quand le relevé ne peut pas être réinterrogé de façon indépendante (une seule transcription existante), le vérificateur ne fait pas que répéter le chercheur : il contrôle la cohérence (dates, âges, lieux, homonymes, autres actes de la famille). Si cette cohérence n'apporte rien de plus, la confiance reste `moyenne` et c'est noté.
- **Référence inexploitable.** Si le vérificateur ne peut pas ouvrir l'acte cité (URL morte, vue introuvable), ce n'est pas un `conflit` : verdict `reference_a_corriger`. La tâche revient au chercheur une seule fois, puis passe en `bloque`.
- **En cas de désaccord avec MyHeritage ou l'Excel, l'acte gagne.** Note l'écart dans `divergences`.

### Confiance et entrée dans l'arbre

- `forte` : acte de catégorie 1 ou 2 en niveau A, avec identification solide.
- `moyenne` : niveau B, recensement ou acte de décès.
- `faible` : le lien n'entre pas dans l'arbre et reste en attente.
- Un lien n'entre dans le GEDCOM que si le **vérificateur confirme**.

## Déroulé d'une tâche (chercheur)

Une tâche = prouver les parents d'**une** personne. **Plafond dur : 40 appels d'outils** (tous outils confondus, Bash et Read compris). Chaque appel relit tout le contexte : le coût croît en N², au-delà de 40 l'agent coûte plus qu'il ne rapporte. Tiens le compte (note `appels : n/40` dans `notes.md` tous les 10 appels). À 35 appels, cesse d'explorer et écris le résultat ; à 40, arrête-toi : preuve solide → `trouve`, sinon `bloque` avec `essais` détaillés (la suite repartira de là). Liste de contrôle bornée, dans l'ordre :

1. **Contexte.** Lis ta tâche et la personne :
   ```bash
   python3 -c "import json;e=json.load(open('etat/file_attente.json'))['T0001'];p=json.load(open('etat/personnes.json'))[e['personne']];print(json.dumps({'tache':e,'personne':p},ensure_ascii=False,indent=1))"
   ```
   Le champ `motif` de la tâche dit d'où elle vient :
   - `reference_a_corriger` : lis le dernier `travail/Txxxx/essai-*/verification.json` ; il dit ce qui n'allait pas dans la référence (URL morte, vue introuvable). Corrige la référence.
   - `recherche_independante` : la tâche sort d'un désaccord entre chercheur et vérificateur. **Ne lis rien dans `travail/Txxxx/essai-*`** et repars de zéro.
   - `chemin_inverse` : les actes directs de la personne sont trop récents pour être en ligne (moins de 75-100 ans). Applique « Chemin inverse » ci-dessous.
   - `mere_a_prouver` / `pere_a_prouver` : la tâche est rouverte parce qu'un seul parent est prouvé. Mets le parent déjà prouvé avec `"existant": "Pxxxx"` (son id, voir `etat.py chercher`) et propose l'autre parent ; `filiation_preuves` = les documents qui relient la personne à ce second parent.
   - autre ou `null` : déroulé normal.
2. **Pistes (C).** `python3 outils/pistes.py NOM PRENOM ANNEE` et le champ `pistes` de la tâche : parents supposés, lieux, dates, URL. Elles disent où chercher, jamais quoi conclure.
3. **Acte de naissance ou de baptême** de la personne (lieu et date connus par un acte déjà prouvé ou par les pistes).
4. **Acte de mariage** de la personne (puis, si utile, mariage des parents).
5. **Acte de décès** de la personne.
6. **Fiche matricule** (hommes nés vers 1850-1920 en France).
7. **Recensement** (ménage avec « fils » / « fille »).
8. **Index et relevés** (tables décennales, relevés d'associations, bases d'archives) → niveau B.

**Avant d'écrire le résultat, cherche chaque parent trouvé dans l'arbre** : `python3 outils/etat.py chercher NOM PRENOMS ANNEE`. Si c'est la même personne (implexe), mets son id dans `existant`. Si c'est un homonyme que tu as écarté (autre lieu, autres parents), mets `"homonyme_ecarte": true` dans le parent : sans cela, `integrer.py` refuse un parent qui ressemble à une personne déjà présente.

Dès qu'une preuve solide est trouvée (catégorie 1 ou 2), arrête-toi : écris le résultat. Liste épuisée sans preuve → `statut: bloque` avec `debloquer_par` et tout ce que tu as essayé dans `essais`. **On passe immédiatement à la suite**, on ne s'acharne pas.

**Économie de contexte (mécanique, sans effet sur les preuves).**
- **Texte avant image** : pour lire une page web, utilise `get_page_text`, `find` ou `javascript_tool` ; pour les archives, les scripts de `outils/sources/` (ils renvoient du texte ou une image réduite). La capture `computer` n'est qu'un dernier recours.
- **Captures : moins de 10 par agent.** Aucune capture pleine page répétée ; regroupe les clics dans `browser_batch`.
- **Images** (`Read` d'une vue d'acte) : réduite (`--max 1200` à 1800) et recadrée sur la zone de l'acte avant lecture ; **une seule lecture par vue**, on ne relit jamais une image déjà vue (transcris-la tout de suite dans `notes.md` ou la transcription). Une image lue reste dans le contexte et pèse à chaque appel suivant.
- **Regroupe les commandes Bash** (une commande composée plutôt que plusieurs appels).

Si un outil manque (une source utile mais pénible à interroger), remplis `besoin_outil` : le technicien sera lancé.

Écris `travail/Txxxx/resultat.json` (format ci-dessous) puis vérifie qu'il se lit : `python3 -m json.tool travail/Txxxx/resultat.json > /dev/null`. Tu peux aussi garder des notes dans `travail/Txxxx/notes.md`.

### Chemin inverse (motif `chemin_inverse`, demandé par Clément le 2026-12-19)

Quand la naissance et le mariage de la personne ne sont pas en ligne, on part des parents probables (pistes C) et on redescend :
1. **Vérifier les parents probables** par leurs propres actes en ligne : naissance (souvent avant 1912-1922, donc en ligne), mariage (qui donne leurs domiciles, leurs métiers et, en marge, parfois les enfants), fiche matricule du père, décès. Ces actes vont dans `preuves` et dans la `naissance` / le `deces` du parent proposé, **pas** dans `filiation_preuves`.
2. **Redescendre** vers la personne avec un document qui la relie à eux :
   - recensement où elle figure comme « fils » / « fille » du chef de ménage (1931, 1936, 1946 si en ligne, en France ; Belgique : registres de population) ;
   - mentions marginales sur l'acte de naissance ou de mariage des parents ;
   - acte de mariage d'un frère ou d'une sœur qui nomme les mêmes parents, avec un domicile commun (preuve d'appui, à croiser) ;
   - presse locale numérisée : naissances, mariages, faire-part, avis de décès qui nomment les enfants (avis de décès récents : libramemoria, dansnoscoeurs, avis-de-deces.net, quand ils sont en accès libre) ;
   - tables décennales (date de naissance seule : appui, jamais preuve de filiation à elles seules).
3. Ne conclus `trouve` que si un document de l'étape 2 nomme **à la fois** la personne et le parent, avec une identification solide (prénoms, date ou âge, commune). Sinon `bloque` : décris dans `essais` ce qui a été vérifié des parents probables, pour que la suite reparte de là.

### Format de `resultat.json`

Schéma complet et types stricts : `.claude/skills/genealogie/formats.md` (à lire avant d'écrire le résultat, pas avant).

## Déroulé d'une vérification (vérificateur)

Tu reçois seulement : la personne visée et la **référence** de l'acte (`python3 outils/reference.py Txxxx` : type, date, lieu, dépôt, cote, vue, URL, niveau). La question : « qui sont les parents de X selon cet acte ? ».

**Plafond dur : 40 appels d'outils** (idéalement 20) ; mêmes règles d'économie que le chercheur (texte avant image, moins de 10 captures, image réduite et recadrée lue une seule fois). Plafond atteint sans conclusion → verdict `incertain`, avec le motif dans `notes`. **Pas de navigateur si l'acte peut être relu par script** (`outils/sources/`, p. ex. `ad25.py image … --max 1800`, `nati_trentino.py`, `arch_be.py`) : Chrome seulement quand la visionneuse l'impose.

1. **Ne lis pas `resultat.json`** avant d'avoir écrit ta transcription.
2. Ouvre l'acte toi-même (niveau A : l'image ; niveau B : réinterroge le relevé de ton côté, ou fais le contrôle de cohérence décrit plus haut).
3. Écris ta transcription dans `travail/Txxxx/transcription_verif.md`.
4. Ensuite seulement, lis `travail/Txxxx/resultat.json` et compare : les parents, l'identité de la personne (argument d'identification), les dates.
5. Écris `travail/Txxxx/verification.json` :

```json
{"tache":"T0001","verdict":"confirme|infirme|incertain|reference_a_corriger",
 "transcription_independante":"…","notes":"…","modele":"opus|sonnet"}
```

- `confirme` : ton acte nomme les mêmes parents pour la même personne, et l'identification tient.
- `infirme` : l'acte dit autre chose, ou ce n'est pas la bonne personne.
- `incertain` : lisibilité insuffisante, homonyme non écarté, argument d'identification trop faible.
- `reference_a_corriger` : impossible d'ouvrir l'acte cité (URL morte, vue introuvable).

## Règles Chrome

Voir `.claude/skills/genealogie/chrome.md` : à lire **seulement si tu utilises Chrome** (scripts d'abord).
