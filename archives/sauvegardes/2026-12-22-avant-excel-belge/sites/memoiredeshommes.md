# Mémoire des hommes (`memoiredeshommes`)

> Fiche tenue par le technicien. Les chercheurs n'y écrivent pas : leurs `apprentissages` arrivent dans « Retours terrain » via `integrer.py`.

## Accès
- URL d'entrée : **https://www.memoiredeshommes.defense.gouv.fr/** (l'ancien hôte `www.memoiredeshommes.sga.defense.gouv.fr` a un certificat invalide : ne pas l'utiliser).
- Sans compte : oui (le compte « Espace personnel » est facultatif).
- Mode : **Chrome requis** pour la recherche (résultats chargés en JavaScript) ; la page d'accueil répond à curl (200). Niveau **B** pour les listes ; les fiches MPF 14-18 contiennent une image numérisée (niveau A possible).

## Couverture
- Morts pour la France 14-18 (fiches), sépultures de guerre, militaires décédés en 39-45, déportés et résistants, titres et services de résistance, registres de contrôle et matricules (1683-1815), médaillés de la Résistance, etc. Téléchargement des bases : `/conflits-operations/telechargement-des-bases`.
- Ne contient pas les matricules XIXᵉ-XXᵉ siècles des départements (voir `ad51`, `ad02`, `grandmemorial`).

## Trouver un registre
1. Ouvrir `https://www.memoiredeshommes.defense.gouv.fr/recherche-globale/rechercher-dans-les-bases-nominatives`, attendre 4 s le chargement.
2. Champ « Nom » (puis « Prénom(s) », autres filtres : dates, département de naissance…), Entrée.
3. Résultats triés par ordre alphabétique puis par base ; 25/50/100 par page. Cliquer sur le nom pour la fiche, l'icône « permalien » pour l'URL stable.
4. La recherche est floue (Delsaux ramène Delsal, Delsalle…) : filtrer par prénom, date, département.
5. URL de recherche réutilisable : le nom est dans le paramètre `arko_default_66fa612acbc0d--filtreGroupes[groupes][0][arko_default_66fa6290387b6][q][]=NOM` ; `...--from=50` pagine, `...--resultSize=25`.

## Forme des cotes et URL stables
- Cote : numéro de fiche dans la base (ex. MPF) ; permalien par ligne de résultat.

## Outils
- Aucun : marche manuelle ci-dessus.

## Pièges
- Cookies/certificat : se tromper d'hôte (`sga.`) donne une erreur de confidentialité ; ne pas passer outre.
- Ne pas confondre la fiche MPF (mort pour la France : lieu et date de naissance, décès) et la fiche matricule : la première ne nomme pas les parents.

## Exemple vérifié
Recherche réelle du 2026-12-19 (nom « Delsaux », famille De Groote/Delsaux de l'Aisne en piste C, rien à conclure) : 132 résultats flous, dont **DELSALLE Louis Aimable, né le 23/6/1894 (Nord), décédé le 21/1/1918**, présent dans la « Base des Morts pour la France de la Première Guerre mondiale » et dans la « Base des sépultures de Guerre » (homonyme proche, non rattaché à l'arbre). Aucun Delsaux de la famille n'a été isolé : exemple de navigation seulement.

## Retours terrain
