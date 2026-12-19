# Tâches bloquées

Régénéré par integrer.py. Elles seront retentées quand le déblocage arrivera.

## T0001 — Michel Dupin (P0004, sosa 4)
- débloquer par : acte_naissance_michel_1949_demande_mairie_ou_copie_integrale_par_Clement (Michel Dupin est son grand-père/ascendant : demande d'extrait avec filiation à la mairie de Châlons-en-Champagne, ou livret de famille / acte de mariage de Michel ou de Laurent en possession de la famille)
- motif : recherche_epuisee
- Essai : AD51 etat civil Châlons, recherche année 1949 : aucun résultat
- Essai : AD51 Châlons 1935-1960 : seuls mariages (jusqu'à ~1941-1950) et décès sont en ligne ; aucune série de naissances après les années 1930 ; la naissance 1949 n'est pas consultable
- Essai : MatchID : ne nomme pas les parents ; Michel vivant selon les pistes, donc absent du fichier des décès
- Essai : Pistes MyHeritage et Excel concordent (père Pierre Fernand Dupin 29/01/1910 Châlons, mère Albertine Yvonne Lefevre 19/02/1912 Fresnes-en-Tardenois) mais restent de niveau C
- Essai : Le mariage des parents (années 1930-40, AD51 2 E 119, mariages 1935-1941 en ligne) ne nommerait pas Michel et ne prouverait pas sa filiation

## T0002 — Marie-Cécile Juliette Emma De Groote (P0005, sosa 5)
- débloquer par : chrome_ad02
- motif : recherche_epuisee
- Essai : pistes.py : MyHeritage (Julien Oscar De Groote x Fernande Juliette Jeanne Azélie Delsaux) et Excel de Laurent concordent sur les parents mais divergent sur la naissance du père (2 AUG 1910 Gentbrugge vs 26 MAY 1910 Nederzwalm-Hermelgem) : niveau C seulement.
- Essai : MatchID : décès de Marie Cécile Juliette Emma De Groote, née 30/03/1950 Bourguignon-sous-Montbavin (02), décédée 23/09/2013 Seloncourt (25), acte n° 35 (https://deces.matchid.io/id/g8EsocJGKXFI), niveau B pour l'état civil de la personne, mais aucun parent nommé. Julien De Groote (1910) et Fernande Delsaux (1920) : pas de décès 1970+ trouvé par matchid.py (le père serait mort en 1989 à Charmes ; la recherche par prénom/année seul n'a rien rendu de fiable).
- Essai : arch_be.py De Groote Julien* 1910 : 0 résultat (naissance de plus de 100 ans non indexée ; image sur compte requis).
- Essai : etat.py chercher : aucun des parents supposés déjà dans l'arbre.
- Essai : AD02 (archives.aisne.fr) : curl bloqué par la protection anti-robot (Anubis), Chrome requis et non autorisé pour cette tâche. L'acte de naissance 1950 de Bourguignon-sous-Montbavin (acte récent, communicable depuis 2026, versement en ligne incertain) et l'acte de mariage des parents (vers 1946-49) ne se consultent que là.
- Essai : Recherche web (WebSearch) : aucun relevé libre du mariage De Groote x Delsaux ni de la naissance de 1950.

## T0003 — Michel Armand Roch (P0006, sosa 6)
- débloquer par : copie_acte_naissance_1930_mairie_Valentigney (Clement, petit-fils, peut demander la copie integrale a la mairie de Valentigney ; acte communicable aux descendants directs) ou livret de famille / acte de mariage de Michel fournis par la famille
- motif : recherche_epuisee
- Essai : Pistes (C) : MyHeritage et Excel donnent Georges Gaston Arsene Roch (Charquemont 26 JUN 1895) et Marie Alice Mercier (Charquemont 31 JAN 1897) ; non prouve.
- Essai : Naissance 12 FEB 1930 a Valentigney : acte de moins de 100 ans, hors numerisation AD25 (registres en ligne 1737-1912, jusqu'a 1922 pour certaines communes) ; non accessible en ligne.
- Essai : MatchID (matchid.py Roch Michel 12/02/1930) : releve INSEE du deces trouve (05/11/2007 Montbeliard, acte n. 806, id 1YEReT1UC-g_), mais la base ne nomme pas les parents : ne prouve pas la filiation.
- Essai : Mariage de Michel (probablement apres 1950) et deces des parents (Georges 1959, Marie Alice 1973 a Montbeliard) : actes recents, non en ligne ; Montbeliard hors AD25 (site de la ville).
- Essai : Fiche matricule du pere (classe 1915) : concerne Georges, ne nomme pas Michel ; ne prouve pas la filiation de Michel.
- Essai : data/ressources_numeriques.txt : uniquement des arbres Geneanet (niveau C).
- Essai : Chrome non utilise : aucune source en ligne libre ne couvre un acte de 1930 pour cette personne.

## T0004 — Claudine Pierrette Filz (P0007, sosa 7)
- débloquer par : acte_papier : extrait d'acte de naissance avec filiation de Claudine Pierrette Filz (née le 28/06/1936 à Vieux-Charmont), à demander à la mairie de Vieux-Charmont (acte de plus de 75 ans, communicable) ; ou acte de mariage Roch-Filz / livret de famille détenu par la famille de Clément, ou copie intégrale de l'acte de naissance de Michel Roch/Claudine Filz fournie par Clément.
- motif : recherche_epuisee
- Essai : MatchID (matchid.py) : Filz Claudine 28/06/1936, Roch Claudine 28/06/1936, Filz Olderico 1892, Bisoffi/Filz Amelia 1896 : aucun résultat (Claudine probablement vivante ; le père est mort en 1964, avant le fichier INSEE 1970 ; la mère morte en 1989 n'apparaît pas sous ces graphies). MatchID ne nomme de toute façon pas les parents.
- Essai : AD25 (ad25.py Vieux-Charmont) : registres N/M/D numérisés seulement jusqu'en 1912 (N 1871-1912, M 1875-1912, D 1873-1912) ; la naissance de 1936 n'est pas en ligne (règle CNIL des 100 ans ; AD25 ne met en ligne que 1737-1912, parfois jusqu'en 1922/1932).
- Essai : Recensement : Claudine est née le 28 juin 1936, après le recensement de mars 1936 et après celui de 1931 ; elle n'y figure donc pas. Listes AD25 en ligne seulement jusqu'à 1936.
- Essai : Fiche matricule : sans objet (femme).
- Essai : Recherche web (nom des deux parents + Vieux-Charmont) : aucun relevé en accès libre. Relevés Geneanet/CEGFC du Doubs = Premium (masqués), interdits au projet.
- Essai : Mariage de Claudine Filz avec Michel Armand Roch (vers 1950-1960) : postérieur à 1912, non numérisé en ligne.
- Essai : Chrome non autorisé pour cette tâche ; il n'aurait rien changé (aucun acte de cette époque en ligne gratuitement).
