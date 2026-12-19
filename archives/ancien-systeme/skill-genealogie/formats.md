# Formats (resultat.json)

### Format de `travail/Txxxx/resultat.json`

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

- `ParentPropose` = `{"nom","prenoms","sexe","naissance":{"date","lieu","preuves":["r1"]}|null,"deces":…|null,"metiers":[],"existant":"Pxxxx"|null,"homonyme_ecarte":false}`. `existant` sert en cas d'implexe : le parent est déjà dans l'arbre, on le relie au lieu de le créer. `sexe` vaut `M` pour le père, `F` pour la mère.
- **Types stricts** (sinon refus) : `essais`, `divergences`, `metiers`, `filiation_preuves` et les `preuves` d'un événement sont des **listes de chaînes** (jamais une chaîne seule, jamais `null` : liste vide `[]`) ; `apprentissages` est une liste d'objets `{"source": "ad51", "texte": "…"}` ; `nom` et `prenoms` d'un nouveau parent sont des chaînes non vides.
- Une preuve trouvée mais de confiance `faible` : écris quand même `statut: trouve` et `confiance: faible`. La tâche sera bloquée (motif `confiance_faible`) sans passer par le vérificateur, et ce que tu as trouvé reste archivé pour une recherche complémentaire.
- **Faits de l'enfant** : `faits_enfant` donne ce que l'acte dit de la personne (naissance, baptême, décès, métiers). L'acte gagne sur une valeur non prouvée (MyHeritage) ou approximative (`ABT 1919` → `12 MAR 1919`) ; un écart avec une valeur déjà prouvée par un autre acte est seulement noté.
- Vérifie ton fichier avant de rendre la main : `python3 -m json.tool travail/Txxxx/resultat.json > /dev/null`.
- `PreuveSansId` = `{"type_acte":"naissance|bapteme|mariage|deces|matricule|recensement|index|presse","date","lieu","depot","cote","vue","url","extrait","personnes_citees":[{"nom","role","age"}],"niveau":"A|B","consulte_le":"AAAA-MM-JJ"}`. `extrait` = la transcription utile (personnes nommées, âges, métiers, domiciles). **N'y écris que ce que tu as lu sur l'image** : un mot incertain se note `[?]`, un passage non lu `[…]`. Ne complète jamais de mémoire ni d'après les pistes (les vérificateurs ont déjà trouvé des témoins et des fratries inventés). Chaque preuve a une URL (ou à défaut une cote).
- Les dates sont au format GEDCOM : `12 MAR 1803`, `ABT 1750`, `BEF 1700`, `BET 1750 AND 1755`. Calendrier républicain : convertis et garde la date d'origine dans l'extrait.
- Les lieux : `Commune, Département, Pays` (ou `Commune, Province, Belgique`, etc.).
- `apprentissages` : ce que tu as appris sur une source (piège, astuce, URL utile). `source` = le code de la fiche (`ad51`, `matchid`…). Ils sont versés automatiquement dans la fiche.
- Pour un `bloque`, `parents` vaut `{"pere":null,"mere":null}`, `preuves` vaut `[]` et `confiance` vaut `faible`.

