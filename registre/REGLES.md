# Règles du registre (à lire par Claude avant de modifier une fiche)

Le registre est la référence de l'arbre : une fiche JSON par ancêtre dans `registre/personnes/`,
numérotée par sosa (Clément = 1, père = 2, mère = 3 ; père de N = 2N, mère de N = 2N+1).

## Ne jamais

- éditer un fichier de `registre/personnes/` à la main : toujours passer par `python3 outils/arbre.py maj modif.json` ;
- lire les fiches JSON en entier ou plusieurs à la fois : `python3 outils/arbre.py fiche N` suffit ;
- inventer : on transcrit ce qui est lisible, `[?]` pour le douteux ;
- saisir un identifiant, payer, créer un compte.

## Statuts (calculés automatiquement à partir des sources)

| statut | sens |
|---|---|
| `verifie` | l'image de l'acte de l'événement a été vue (source niveau **A**) |
| `releve` | un index ou un relevé cite l'acte (source niveau **B** : FamilySearch, Geneanet, table décennale…) |
| `famille` | information familiale sûre, papier manquant (niveau **B**, type `famille`), affichée en bleu |
| `arbre` | donnée d'un arbre tiers (FamilySearch, Geneanet…), jamais une preuve (niveau **C**, `type: arbre`), affichée en **rose**. Dès qu'un acte (A) ou un relevé (B) de l'événement est ajouté, le statut repasse tout seul en vert |
| `a_verifier` | date/lieu venant de MyHeritage, sans source |
| `manquant` | rien |

Seul l'acte de l'événement lui-même compte : l'acte de mariage d'un fils qui dit « père décédé » est une mention,
à mettre en `note` ou dans les sources d'un autre événement, pas une preuve du décès.

## Format d'une modification (`modif.json`, un objet ou une liste d'objets)

```json
{
  "sosa": 32,
  "evenement": "naissance",
  "date": "10 JUN 1844",
  "lieu": "Virginy, Marne, France",
  "source": {
    "type": "acte",
    "niveau": "A",
    "depot": "AD Marne",
    "cote": "2 E 723/3",
    "vue": "45",
    "url": "https://archives.marne.fr/ark:/86869/xxxx/yyyy",
    "transcription": "L'an 1844 le 11 juin … est comparu Joseph Alcindor Dupin, 28 ans, cultivateur … fils de lui et de Louise Célestine Vignon, son épouse …",
    "personnes_citees": [{"nom": "Joseph Alcindor Dupin", "role": "père", "age": "28 ans", "metier": "cultivateur"}]
  },
  "metiers": ["cultivateur"],
  "note": "témoin : Jean Vignon, 50 ans, oncle maternel"
}
```

- `evenement` : `naissance`, `bapteme`, `mariage`, `deces`, `inhumation`, `militaire` (fiche matricule).
- Dates au format GEDCOM : `10 JUN 1844`, `ABT 1844`, `BET 1844 AND 1845`, `JUN 1844`.
- `source.type` : `acte`, `releve`, `table_decennale`, `matricule`, `recensement`, `presse`, `famille`, `arbre`, `autre`.
- `source` exige `url` ou `cote`. Niveau `A` seulement si l'image de l'acte a réellement été vue.  Niveau `C` (`type: arbre`) pour une donnée d'arbre tiers.
- Le mariage d'un couple est rangé chez le mari (sosa pair) ; donner le sosa de l'un ou l'autre, l'outil range.
- **Nouvel ancêtre** (parents trouvés dans un acte) : `{"sosa": 64, "personne": {"nom": "Dupin", "prenoms": "Joseph Alcindor", "sexe": "M"}, "evenement": "naissance", "date": "ABT 1816", "note": "âge (28 ans) cité dans l'acte de naissance de son fils sosa 32"}`.
- Corriger un nom : `{"sosa": 39, "personne": {"nom": "Rappeneau"}, "note": "orthographe de l'acte de mariage"}`.
- Une date remplacée est gardée dans les notes ; une source n'est jamais supprimée.
- Acte d'un homonyme rattaché par erreur : `{"sosa": 1406, "evenement": "deces", "detacher": true, "note": "pourquoi"}` ; l'événement redevient inconnu, ses sources vont dans « autres sources ».

Toujours **montrer la modification à Clément et attendre son accord** avant de lancer `arbre.py maj`.

## Repérer avant d'ouvrir les registres (Geneanet Premium)

Depuis le 2026-12-20, Clément a **Geneanet Premium** et il est **connecté dans son Chrome**.
- Avant d'ouvrir un registre, cherche la personne dans les **relevés et index Geneanet** (pas les arbres) :
  ils donnent souvent la date exacte, la commune, parfois la cote et la vue. Lis les pages en texte.
- Un relevé Geneanet = source niveau **B** (`type: releve`, `depot: Geneanet (relevé <association>)`, `url` de la fiche).
  L'acte devient `verifie` (niveau A) seulement quand l'image de l'acte a été vue sur le site d'archives.
- Les arbres Geneanet d'autres membres restent des pistes : jamais une source.
- Utilise la session ouverte de Clément ; ne saisis jamais d'identifiant. Si la session est déconnectée, dis-le et continue sans Geneanet.

## Même personne à deux numéros sosa (croisement de branches)

Quand un acte prouve que deux sosas sont la même personne : garder les deux fiches, puis
`python3 outils/arbre.py croisement 306 310 --raison "mariage de …"` (`--statut probable` tant que ce n'est pas prouvé).
Un couple = deux déclarations (l'homme, la femme). Leurs ascendants suivent tout seuls. La vue Croisements et la carte en dépendent.

## Recherche bloquée (vue Blocages)

Quand la recherche d'un acte s'arrête, noter pourquoi dans `registre/blocages.json`, toujours par l'outil :
`python3 outils/arbre.py blocage 105 naissance --raison hors_ligne --detail "Aucun registre de Goumois en ligne." --action "Charmauvillers 1791-1792"`.
Dans un `modif.json` : `"blocage": {"raison": …, "detail": …, "action": …, "toi": true}` à côté de `sosa` et `evenement`.

| raison | sens |
|---|---|
| `site` | site en panne, contrôle anti-robot, connexion demandée |
| `hors_ligne` | le registre existe peut-être, mais n'est pas en ligne |
| `lacune` | années perdues ou manquantes dans le registre |
| `illisible` | acte ou nom illisible |
| `reserve` | acte trop récent ou accès réservé |
| `doute` | acte trouvé, personne incertaine (les fichiers de `registre/propositions/` sont repris tout seuls) |
| `introuvable` | registres lus, acte absent |

- `detail` : ce qui a été vérifié ; `action` : ce qui débloquerait ; `--toi` : seul Clément peut le faire.
- Raison `site` : `--url` obligatoire, l'adresse exacte de la page où l'on voit le blocage, constaté le jour même (la vue affiche le lien et la date du dernier essai). Laisser l'onglet ouvert pour Clément.
- Site entier bloqué : `--zone 62` (département ou pays) vaut pour tous ses actes manquants. Site rouvert : `blocage --zone 62 --retirer`.
- Un acte trouvé se débloque tout seul. Une recherche seulement en cours n'est pas un blocage.

## Lieux

Les lieux sont normalisés (`registre/lieux.json`) : on écrit le lieu en clair (« Virginy, Marne, France »),
l'outil le rattache à la commune connue. Un libellé mal reconnu se corrige dans `registre/lieux_alias.json`
(`"libellé": "identifiant-du-lieu"`, ex. `"Chalon sur marne": "chalons-en-champagne-51"`).

## Sites d'archives

`registre/archives.json` donne le site par département ; `registre/sites/adXX.md` le mode d'emploi du site
(accès aux registres, tables décennales, astuces). Quand une astuce de navigation t'a coûté cher à trouver,
ajoute-la en 1 à 3 lignes dans la fiche du site (crée-la si elle n'existe pas) pour que la prochaine recherche
aille droit au but.
