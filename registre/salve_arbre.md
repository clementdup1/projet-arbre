# Salve : tout l'arbre (naissance, mariage, décès)

Commencée le 2026-12-24. Suite de `salve_129-159.md`. Après un résumé de contexte, reprendre d'ici.

Méthode : orchestrateur = seul à écrire (`arbre.py maj`). Doubs : lu par script (`outils/sources/ad25.py`), sans Chrome.
Le reste : un sous-agent Sonnet à la fois (un seul Chrome), un acte par agent. Consigne : `.claude/skills/salve/consigne-agent.md`. Méthode complète : `/salve`.
Sûr = appliqué ; ambigu = JSON dans `registre/propositions/` ; écart de nom = `a_trancher.md`.
Bloqué : AD Pas-de-Calais (Épinoy, 38 actes) : ne pas essayer.
Ordre : génération par génération, proches d'abord. Belgique et Italie : actes seuls, jamais l'arbre comme appui.

## File Chrome
1. Haynecourt (Nord) : mariage 94x95 ; mariage 92x93 ; décès 92, 90, 95, 94, 93, 46, 47 ; naissances 94, 95, 92 ; puis 184-191
2. Aisne : décès 77, 78, 72, 73, 74, 75, 79 ; naissance 74 ; puis 289, 296, 297, 302, 304, 309, 316, 317
3. Suisse : 110x111 (Corgémont 1846), 110, 55, 104 ; Belgique : 80, 82 et suivants ; Haute-Savoie : 280-282 ; Ardennes

## File Doubs (script)
105, 107, 192 à 207, puis 384 à 415, puis 768 et au-delà

## Fait
- 2026-12-24, Doubs : décès 105, 107, 192, 193, 194, 195, 204, 205, 388 ; naissances 192, 193, 195 ; mariage 204x205. Nord : mariage 94x95.
- Outils : `outils/salve/` (planches et zoom AD25, application d'un lot, actes manquants, utilisation).

- 2026-12-24, lot b3 (Doubs, actes vus) : 194x195, 198x199, 198 d, 200 b+d, 201 b+d, 202 b+m+d, 203 b+d, 207 b+d, 384 m+d, 385 d, 386 m+d, 387 d, 390 m+d, 391 b+d, 396x397, 397 b, 401 d, 404 b+m+d, 405 b+d, 406 b+m+d, 407 d, 408 b+m, 409 b, 414 b+m+d, 415 b, 769 d, 774x775, 780 d, 828 b+m, 829 d, 831 d. Nouveaux : 398-403, 802, 803, 808-815, 818, 819, 1656, 1657.
- 2026-12-24, Épinoy (relevés Geneanet, niveau B) : 22 b, 44 b+m, 45 b+d, 88 b+m+d, 89 b+d, 90 b+m+d, 91 b+d, 176 m+d, 177 d, 182 m+d, 183 d, 353 d, 354 d, 355 d. Nouveaux : 352-355, 364-367.

- 2026-12-24, Doubs, lots b4-b20 (actes vus) : 194 b, 204 b, 386 b, 387 b, 388x389, 389 b, 390 b, 402 d, 772-774 d, 774 b, 775 b+d, 776 d, 778x779, 780x781, 781 b+d, 782 b+d, 782x783, 793 d, 794 b+m+d, 795 b+d, 816 d, 817 d, 828 d, 829 b, 1544 d, 1548 b+m+d, 1560 d, 1587 b+d, 1590 d, 1591 d, 1658 d, 1659 d, 3096 d. Nouveaux : 778, 779, 1563-1565, 1588, 1589, 3174, 3175.
- 2026-12-24, Aisne (actes vus) : 77 d, 78 d, 75 d (3 avril 1897), 74 d (16 mai 1893). Nord : 92 d, 95 d.
- 2026-12-24, Trentin (relevés) : 14 b, 15 b ; candidats notés pour 29, 30, 31 ; père et grands-parents Filz en proposition.

## Cherché sans succès
- Mariage 200x201 : absent de la table de Chamesol 1793-1802 ; BMS 1785-1790 à parcourir.
- Naissance 194 : Les Hôpitaux 1766 entier, rien ; père « de Jougne » en 1766 : voir BMS Jougne.
- Décès 199 : tables de Dampjoux 1833-1852, rien. Naissance 386 : pas de registre de Sancey pour 1724.
- Naissance 105 : aucun registre paroissial de Goumois aux AD25. À tester : Charmauvillers 1791-1792.
- Naissance 199 : aucun registre de Noirefontaine en ligne avant 1793.
- Doubs : 199 b+d, 192x193, 412x413 (Grand'Combe), 408 d et 409 d (Courtefontaine, Trévillers, Fessevillers), 830 d, 780 b (Damprichard 1685-92), 769 b, 831 b, 1586x1587, 792x793, 1584x1585, 1658 b, 783 b, 388 b (lacune), 776 b+m. Épinoy : 352 d (1793-1844).
- AD Nord : images protégées contre les scripts, Chrome seulement.

## En attente

## À trancher par Clément
- `propositions/sosa_779_naissance.json` (Anne Huguette / Anne Agathe Gresset) ; `propositions/italie_filz_bisoffi.json` (28, 56, 57).
- Parents de 89 et 90 : `propositions/sosa_178-181.md`. Naissance de 407 : `propositions/sosa_407_naissance.json`.
Repris de la salve précédente : 129 (mère de 64), naissance 141, implexe 306-307 = 310-311, naissance 131, jour du décès de 144.

## Point d'arrêt du 2026-12-24 (limite d'utilisation atteinte)
Lots appliqués : b1 à b61. Relevés belges parcourus : `archives/salve_2026-12/scan_prosapia.txt`.
- Derniers actes : 792 b+m et 1584x1585 m (Dampjoux), 296 b+m+d, 297 b, 592x593 m, 593 d, 302 d (Beuvardes), 82 b, 164 d, 165 d, 334 d (Prosapia, B). Nouveaux : 326, 327, 594, 595, 604, 605, 664, 665, 1186, 1187.
- Belgique : Prosapia se lit par script, sans Chrome. `scan_prosapia.txt` liste les relevés citant chaque ancêtre : à dépouiller (parents et décès cités dans les mariages et décès).
- Aisne : agent Sergy/Fresnes arrêté en route, à relancer : 304 d (Fresnes 18 JAN 1831), 304 b, 608x609 m, 1218 d, 609 b (Sergy), 309 d (Fresnes 9 DEC 1788). Puis 1er mariage Cellier x Moutonnet et sépulture de Jacques Cellier (Beuvardes 1722-1753), Fère, Cierges, Villers-sur-Fère, Mont-Saint-Père, Reuilly-Sauvigny, 79 d.
- Ensuite, un agent Chrome à la fois : Haute-Savoie (Talloires), Ardennes (Prez, Blombay, Gruyères), Marne (Arcis-le-Ponsart, Aougny, Sainte-Gemme), Nord (Haynecourt tables 1899-1906 pour 46, 47, 93, 94 ; 380 d an XI ; 383 ; Abancourt ; Aubencheul), Suisse (110x111, 110, 55, 104).
- Doubs : 426 d non trouvé au Bizot (1778-mars 1788 lus) ; reste 1773-77 en grand et 1788-92. 424 d : Maîche BMS 1770-90 après août 1773.
- À demander aux AD Doubs : page non photographiée de la Grand'Combe-des-Bois (avril-juin 1774, mariage 412x413) ; Dampjoux BMS 1758-1790 en panne.

## Reprise du 2026-12-24 (lots b62 à b74)
- Doubs (actes vus) : 424 d, 425 d, 856 b+d, 860 d, 862 d, 863 d (Maîche) ; 769 b (21 SEP 1700), 1538 b, 1539 b+d (Vaucluse, désormais lisible). Nouveaux : 1712, 1713, 3078, 3079.
- Aisne (actes vus) : 304 b+d, 608x609 m (16 FEB 1745), 609 b, 1218 d (Sergy) ; 309 d (Fresnes 28 DEC 1788) ; 592 b, 302 b (Beuvardes).
- En proposition : `propositions/sosa_1184-1185.json`.
- Sans succès : baptêmes de 857, 860, 861, 862, 863 à Maîche (parents inconnus ; vues 4-51 du BS 1676-1717 `sf2trch9dvlb` parcourues en planche, écriture trop serrée pour conclure) ; 3076 et 3077 à Vaucluse.
- Agatha : index de personnes en panne côté serveur (voir `sites/arch-be.md`) ; la liste des registres marche.
- En cours : Haute-Savoie, Talloires (280x281, 562, 563, 1124x1125).
- Lots b75 à b80, Haute-Savoie (actes vus) : 280 b, 280x281 m, 281 b, 562 b, 562x563 m (28 NOV 1747), 1124 d, 1124x1125 m. Nouveaux : 2248, 2250. Ardennes (actes vus) : 275 d, 531 b, 1060 d, 1062x1063 m, 1062 d. Nouveaux : 2126, 2127.
- Sans succès : 282 d (Saint-Jorioz 1787-89), 563 b (1722-23 en partie), 265 b et d (Prez), 531 d (Prez 1763-64), 530x531 m (Prez 1732), 1060x1061 m (Prez 1695-96).
- En cours : 265 d (Thin), 530x531 m et 1062 b (Blombay), 551 d (Gruyères). Ensuite : Marne, Aisne, Nord, Suisse ; reste de Haute-Savoie (282x283 à Bluffy, 560x561 à Saint-Jorioz, 563 b).
- Lots b81 à b83. Ardennes : 1062 b (8 FEB 1665), 551 d (11 APR 1805), 2124 d, 2125 d ; nouveaux 2124, 2125. Marne : 608 b, 1216x1217 m, 1216 d, 319 d (16 JUL 1782) ; nouveaux 2432-2435.
- Sans succès : 530x531 m (Blombay 1732-févr. 1735), 265 d (Thin janv. 1806 et 1807). 1063 b : pas de registre en ligne (Marby avant 1677).
- En cours : Marne (318x319 m, 1216 b, 1217 b, 2434 d). Ensuite : Aisne, Nord, Suisse.
- Lots b84 et b85. Marne : 1217 b (16 NOV 1688), 2434 d (févr. 1705). Aisne : 318x319 m (Cierges 10 JAN 1774), 317 d, 636x637 m (Sergy 23 NOV 1751) ; nouveaux 636-639, 1272-1275.
- Sans succès : 1216 b (Arcis-le-Ponsart 1678-1683 en partie), 318 b (Sergy juin-oct. 1753).
- En cours : Cierges 1676-1752 (319 b, 638x639 m, 317 b, 636 b). Ensuite : Fère (316 d), Villers-sur-Fère (289 b), Ronchères (1218 b), Beuvardes 1754-70 (302x303, 594x595), Nord, Suisse.
- Lots b86 et b87, Aisne : 319 b, 317 b, 316 d, 316x317 m, 634x635 m, 638x639 m ; nouveaux 632-635, 1268-1271, 1278, 1279. 638 = 634 (implexe).
- En cours : Cierges (316 b, 634 b+d, 632x633 m, 632 d, 633 d, 1268 d).
- Lot b88, Cierges : 316 b, 634 b+d, 632x633 m, 633 d ; nouveaux 1264-1267. Reste 632 d (1785, vues 47-50 de 1779-an XI).
- En cours : Fresnes, Sergy, Villers (79 d, 304x305 m, 318 b, 289 b). Ensuite : Nord (Haynecourt tables 1899-1906 pour 46, 47, 93, 94), Suisse, reste de Haute-Savoie.
- Lot b89 : 304x305 m (Fresnes 13 DEC 1779) ; nouveaux 610, 611. 79 d : absente de Fresnes 1869-1902. Reste 318 b (Sergy fin 1753 et 1754-75), 289 b (Villers-sur-Fère 1742), 305 b (Fresnes vers 1751).
- En cours : Haynecourt, tables 1899-1914 (46, 47, 93, 94).
- Lot b90, Nord : 93 d (Haynecourt 28 JAN 1902) ; nouveaux 186, 187. 46 et 47 vivants le 23 OCT 1911 : lire les tables 1911-1914 (3 E 6784, dès la vue 164). 94 d : absent de Haynecourt 1885-1910.
- En cours : Suisse (110x111, 110 b, 221 b, 220x221, 220 d). Ensuite : Nord (46, 47, 380), Aisne (318 b, 289 b, 305 b, 632 d), Haute-Savoie (282x283, 560x561, 563 b), Ardennes (530x531, 1060x1061).
- Suisse : site des Archives de Berne injoignable le 2026-12-24 au soir ; 110x111 m, 110 b, 221 b, 220x221 m, 220 d en attente (à réessayer en fin de passe).
- En cours : Aisne (318 b, 289 b, 305 b, 632 d).
- Lot b91 : 632 d (28 DEC 1785), 289 b ; nouveaux 578, 579. Reste 318 b (Sergy 1755), 305 b (Fresnes 1747-1770).
- En cours : Nord (46, 47, 380, 376x377, 184 b).
- Lot b92 : 380 d (5 MAY 1803). 46, 47 d : absents de Haynecourt jusqu'à fin 1914, plus rien en ligne ensuite. 376x377 m : reste vues 225-248, 250-252, 254, 256-258.
- En cours : Haynecourt, mariage 376x377 et baptême 184.
- Lot b93 : 370x371 m (14 FEB 1774) ; nouveaux 740-743 (740 sans doute = 736). 376x377 m : avant le 12 JUN 1770.
- En cours : Haynecourt 1766-1779 (376x377, 368x369, 184 b, 378).
- Lot b94 : 376x377 m (18 JUL 1769), 368x369 m (24 OCT 1780) ; nouveaux 738, 739, 754, 755 ; 736 = 740, 737 = 741. 184 b et 378x379 m : reste BMS 1781-92.
- En cours : Haynecourt, 184 b, 378x379 m, 754 d, 191 (fratrie).
- Lot b95 : 371 d (9 FEB 1836), 379 d (22 OCT 1833), 754 d (25 JUL 1777).
- En cours : Haynecourt/Abancourt : 378 d (vues ~418 et ~438), 378x379 m (après SEP 1781), 184 b (fin 1780), 376 b (Abancourt 1747).
- Lot b96 : 378 d (21 NOV 1837), 376 b (Abancourt 29 JAN 1747) ; nouveaux 756, 757. 184 b : absent de Haynecourt OCT 1780-OCT 1781.
- En cours : 752x753 (Abancourt), 378x379 m (BMS 1781-92, vues 7-33), 756x757 m, 378 b.
- Lot b97 : 378 b (24 NOV 1761) ; premier mariage de 378 (8 JAN 1785, Anne Marie Boutrouille). 752x753 : reste Abancourt vues 1-62. 378x379 : vues 35-46 à relire.
- En cours : Haute-Savoie (282x283, 560x561, 563 b, 141).
- Haute-Savoie : 560x561 vu en petit (Saint-Jorioz GG 8 vue 66, 12 FEB 1756) : à relire au zoom avant d'inscrire, avec le remariage de 1760 (vue 75). 282x283 : absent de Bluffy 1765-1776 ; reste vues 74, 76, 82-85.
- Lot b98 : 560x561 m (12 FEB 1756) ; nouveaux 1120, 1122. 282x283 : absent de Bluffy 1765-1785.
- En cours : Ardennes (264 d, 265 d+b, 530x531 m). Ensuite : Talloires, sépultures 4 E 206 (562, 563 d) ; 561 d (GG 8, vues 106-108 et 115-121).
- Lot b99 : 264 d (9 SEP 1798). 265 d : absent des tables ; reste an VII, IX, X. 530x531 : piste Blombay E 2 vue 134.
- En cours : Blombay vue 134, Prez E 5 et E 6 (530x531 m, 265 b), Thin an VII-X (265 d).
- b100 (notes) : Alexise Pailla femme de Sarazin jusqu'en avril 1740 ; 530x531 après cette date ou homonyme.
- En cours : Prez E 6 (baptêmes Garot, 265 b), Blombay E 2 dès 159, Thin an VII-X (265 d).
- b101 (note) : Prez E 5/E 6 en partie lus, aucun Garot Arnoult. Ardennes en pause (530x531, 265).
- Lot b102 : 288x289 m (8 JAN 1770), 289 d (28 MAY 1818), 305 b (4 FEB 1752) ; nouveaux 576, 577.
- En cours : 288 b et 576x577 m (Fère-en-Tardenois), 578x579 m (Villers 1728-42), 610x611 m (Fresnes 1747-50).
- Lot b103 : 578x579 m (14 NOV 1741), 610x611 m (28 OCT 1749) ; nouveaux 1156-1159, 1220-1223.
- En cours : 288 b et 576x577 m (Fère-en-Tardenois 5Mi1154), 318 b (Sergy 1755).
- b104 (notes) : 288 b et 576x577 m non repérés (Fère 1747 survolé). 318 b : 1754 épuisé.
- En cours : actes datés de l'Aisne : 592 d (Mont-Saint-Père 1763), 593 b (Reuilly 1722), 1218 b (Ronchères 1690), 595 d, 594x595 m (Beuvardes).
- Lot b105 : 592 d, 593 b, 1218 b, 1184 d ; nouveau 2436. 1185 d : pas au 31 DEC 1750.
- En cours : 1186x1187 m (Reuilly, avant 1722), 594x595 et 302x303 (Beuvardes), 1218x1219 m (Sergy).
- b106 (notes) : 1186x1187 et 1218x1219 non vus. Reste 604x605, 302x303 (Beuvardes), 1218x1219 (Sergy vues 66-73).
- En cours : Beuvardes et Sergy.
- b107 (notes) : 604x605 avant MAY 1750 ; 302x303 non vu 1774-mai 1776 ; 594x595 non vu. Aisne en pause.
- En cours : Nord, 752x753 (Abancourt vues 1-62), 378x379 (Haynecourt BMS 1781-92, vues 35-46).
- b108 (notes) : 378x379 absent de Haynecourt ; 752x753 absent d'Abancourt 1733-40 et 1744-46.
- En cours : balayage Geneanet (relevés) des couples dont la paroisse est inconnue.
- Pistes Geneanet du 2026-12-24 (niveau C, actes à voir) :
  - 378x379 : 24 FEB 1789 Raillencourt ; 379 née 26 NOV 1765 Raillencourt, fille de Jean Pierre Hocquet et Marie Béatrix Bizet (arbre mimie83).
  - 752x753 : 29 (ou 24) NOV 1744 Sains-lès-Marquion (62, bloqué) ; relevé Geneanet à ouvrir. 752 = Albert François, 12 AUG 1720 - 18 DEC 1751 Abancourt, fils de Simon Lefebvre et Marie Dehez ; 753 : 3 APR 1703 Sains - 21 APR 1758 Abancourt, fille de Jean Antoine Plateau et Marie Barbe Mayeux.
  - 302x303 : 14 DEC 1772 Beuvardes (1771-87, vue 25 ?) ; 303 née 1749, morte 1831.
  - 604x605 : 26 NOV 1749 Beuvardes ; 604 : 27 AUG 1723 - 17 DEC 1793, fils d'Antoine Louvet et Antoinette Charpentier ; 605 : 1727-1771.
  - 594x595 : 23 FEB 1740 Beuvardes (1722-53, vue 145 ?) ; 594 : 11 MAY 1714 (1669-1721, vue 267 ?) - 11 SEP 1791 (1788-an IX, vue 61 ?), fils de François Ferand et Marie Madeleine Richard ; 595 : 1719-1772.
  - 576x577 : 2 ou 10 JUL 1743 Villers-sur-Fère ; 576 : 27 MAY 1708 Beuvardes - 17 AUG 1784 Fère, fils de Barthélémy et Marie Madeleine Levelon ; 577 : vers 1713 - 1800 Fère.
  - 1218x1219 : 11 JAN 1718 Sergy (relevé B, colgnecac02m/1368071) ; Nicolas Crapart et Marie Flippon ; Marie Priolet, fille de Charles Priolet et Jeanne Jobert.
  - 283 : décès Marion Basin, Bluffy, 23 pluviôse an VIII ou IX (relevé B, colgnecac73d/293832), 60 ans, conjoint Joseph Berget.
- En cours : Beuvardes (594, 595, 302, 303, 604, 605).
- Lot b109 : 594x595 m, 594 b+d, 302x303 m, 604x605 m ; nouveaux 606, 607, 1188-1191, 1208-1211.
- En cours : 1218x1219 (Sergy 11 JAN 1718), 576x577 (Villers JUL 1743), 604 d, 605 d, 595 d (Beuvardes).
- Lot b110 : 1218x1219 m, 576x577 m, 604 d ; nouveaux 1154, 1155, 2437-2439.
- En cours : Raillencourt (378x379 m, 379 b), Abancourt (752 b+d, 753 d).
- Lot b111 : 378x379 m, 379 b, 752 b+d, 753 d ; nouveaux 758, 759, 1504, 1505. 752x753 m : Sains-lès-Marquion (62, bloqué).
- En cours : 2e balayage Geneanet des couples restants (gén. 7-8).
- Pistes Geneanet, 2e balayage du 2026-12-24 (niveau C sauf mention, actes à voir) :
  - 298x299 : 9 JAN 1786 Beuvardes ; 298 : 12 JUL 1754 Sergy - 13 DEC 1828 Beuvardes, fils de Jean Baptiste Mansard (1715-1797) et Marie Magdeleine Germain (1720-1790) ; 299 : 1760-1802.
  - 300x301 : 5 FEB 1782 Beuvardes (1771-87, vue 176) ; 300 fils de Martin Lourdez et Françoise Brasle, mort en 1806 ; 301 fille d'Antoine Turlure et Marie Anne Le Roux.
  - 306x307 : 13 JUN 1774 Fresnes (1771-an IV) ; 306 fils de Nicolas Midocq et Marie Jouan, veuf de Marie Thérèse Roussy, mort en 1813 à Fresnes.
  - 290x291 : 14 FEB 1786 Villers-sur-Fère ; 290 : 9 JAN 1757 - 19 AUG 1794 Villers, fils d'Antoine Joseph et Marie Thérèse Viellet ; 291 : 1762 - vers 1795.
  - 294x295 : 19 NOV 1782 Fère (5Mi1155 1775-1789) ; 294 : 28 APR 1757 - 10 JUL 1846 Fère, fils de Rémi et Nicole Lapique ; 295 : 1757-1840. 292x293 : rien (293 vers 1742-1824).
  - 308 : mort le 15 JUN 1813 Fresnes (5Mi1175 1810-24, vue 37) ; baptisé le 1 OCT 1749 Saint-Gilles, Marne (2E573/1, vue 148).
  - 274x275 : 1782 Gruyères ; 274 : 25 MAR 1757 Auboncourt (EDEPOT/AUBONCOURT-VAUZELLES/E 2, vue 32), fils de Thomas et Jeanne Nicole Guillaume.
  - 312x313 : 29 JAN 1760 Quarré-les-Tombes (AD89 4E318/E5, vue 76/152) ; 312 : mort le 6 APR 1770 Saint-André-en-Morvan (AD58 4E229 art. 3, vue 99/155), fils d'Antoine et Marie Royé/Rosier ; 313 : 1739-1806.
  - 314x315 : 9 JUN 1744 Island (AD89 2E203/1, vue 266/268) ; 314 : 3 FEB 1724 Saint-André-en-Terre-Plaine (4E333/1, vue 110/268) - 19 NOV 1793 Island (2E203/5, vue 57-58/166), fils de Claude et Françoise Soilly ; 315 : 1729-1790.
  - 138x139 : 1806 ; 138 mort le 10 FEB 1835 (ou 1810) Guincourt.
  - 284x285 : 23 APR 1781 Les Hautes-Rivières (08) ; 284 : 9 MAR 1753 Cornimont - 17 JAN 1828 Gros-Fays, fils de Nicolas et Elisabeth Diseur ; 285 : 1757-1837, fille de Jean Jacques Colas et Marie Migot.
- En cours : Aisne (300x301, 298x299, 306x307, 308 d, 306 d, 290x291).
- Lot b112 : 300x301 m, 298x299 m, 306x307 (=310x311) m, 306=310 d, 308 d ; nouveaux 596-603, 612-615.
- En cours : 290x291 (Villers), 294x295 (Fère), 298 d, 299 d, 300 d (Beuvardes).
- À voir : 307 d (Fresnes 1805-1813), 298 b et 596/597 (Sergy).
- Lot b113 : 290x291 m, 290 d, 294x295 m ; nouveaux 581, 582, 588-591 (590 = 576, 591 = 577 très probable, implexe).
- En cours : 298 d, 299 d, 300 d, 294 d, 295 d, 307 d.
- Lot b114 : 298 d, 299 d, 300 d (Beuvardes). Restent 294 d (Fère 1846, vues 279-282 ou table), 295 d (Fère ~1840), 307 d (Fresnes 1805-1813).
- En cours : Yonne et Nièvre (312x313 m, 312 d, 314x315 m, 314 b+d).
- Lot b115 : 312x313 m, 312 d, 314x315 m, 314 b+d ; nouveaux 624-631.
- En cours : 315 d+b, 313 d+b, 312 b (Yonne, Nièvre).
- Lot b116 : 315 b+d, 313 b+d, 630x631 m ; nouveaux 1262, 1263. Reste 312 b (Saint-André 4 E 229/1, vers 1731), 630 d (8 APR 1741, Island 2 E 203/1 vue 249), 626x627 m (Marigny-l'Église, 30 JUN 1738).
- En cours : Ardennes (284x285 Hautes-Rivières, 274 b Auboncourt, 138 d Guincourt).
- Lot b117 : 284x285 m, 274 b ; nouveaux 568-571. FamilySearch demande une connexion (284 d 1828, 285 d 1837, Gros-Fays).
- Pistes Geneanet, 3e série du 2026-12-24 (niveau C, actes à voir) :
  - 258x259 (ne rien changer sans Clément) : 5 FEB 1742 La Férée (E 10, vue 62/344) ; 258 : 27 SEP 1714 - 27 FEB 1784 Liart (E 10, vue 9/73), fils de Pierre Dupin (1677-1756) et Jeanne Lequeux ; 259 : Nicolle Bonnomet, 11 NOV 1722 La Férée (E 9, vue 14/44). Arbre daynohan.
  - 262x263 : 27 JAN 1777 Virginy (Marne) ; 262 : vers 1750 - 24 SEP 1813 Virginy, fils de Jean Baptiste Étienne et Marguerite Chausson ; 263 morte avant 1781.
  - 548x549 : 17 NOV 1756 Auboncourt (E 2, vue 25) ; Thomas fils de Jean Macquart et Marion Lambin ; Jeanne Nicole Guillaume, fille de Pierre et Simone Richard.
  - 550 : 1724 Launois - 5 FEB 1800 Gruyères (5Mi 28R 17, vue 54), fils de Jean Baptiste Blanchet et Marie Garot ; 551 née en 1728 à Gruyères.
  - 530x531 : 531 : morte le 24 MAR 1754 à Prez ; 530 : vers 1700 - 17 JUL 1781 Prez. Mariage « avant 1732 » ou 1742 (La Cerleau).
  - 265 : Marie Catherine Garot, 27 MAY 1741 Prez - 17 JAN 1810 Prez ; 264 fils de Jean Lassaux et Marie Caradet.
  - 303 : 6 SEP 1749 (Beuvardes 1722-53, vue 255) - 8 APR 1831 (1825-35, vue 159) ; 301 : 15 MAR 1757 - 24 JAN 1815 (1813-24 ?, vue 53/337) ; 291 : 23 AUG 1762 - 4 JUN 1795 Villers, père Charles Augustin.
  - 606x607 : 14 JAN 1744 Fresnes (vue 258/271) ; 607 : 17 FEB 1713 Fresnes (151/271) - 14 SEP 1783 Beuvardes (1771-87, vue 200) ; 606 : 1719-1784.
  - 602x603 : 11 JAN 1745 Beuvardes (vue 203/303) ; 603 : 6 MAR 1719 Fère - 2 NOV 1794, fille d'Antoine et Marie Anne Ferrand ; 602 : 1721-1790, fils de Charles et Catherine Foulon.
  - 598x599 : 13 JAN 1756 Beuvardes ; 598 : 12 JUN 1735 - 15 NOV 1807, fils de Louis et Marie Catherine Boucher ; 599 : vers 1732-1765.
  - 596 : vers 1713 - 13 JAN 1797 Sergy, fils de Jacques et Marguerite Catherine Leclerc.
  - 283 : nom « Maistre-Basin » [?], relevé Savoie de 1765 (Maître Basin Marie x Joseph Berger) à ouvrir.
- En cours : Beuvardes et Fresnes (303, 301, 602x603, 606x607, 607 d).
- Lot b118 : 602x603 m, 606x607 m, 607 b+d, 606 d, 303 b+d, 301 b+d ; nouveaux 1204-1207, 1212-1215.
- En cours : 598x599 m, 598 b+d, 291 b+d, 307 d, 294 d.
- Lot b119 : 598x599 m, 598 b+d, 291 b+d ; nouveaux 1196-1199.
- En cours : Marne et Ardennes (262x263 m, 262 d, 548x549 m, 550 d, 265 d, 531 d).
- Lot b120 : 262x263 m, 262 d, 131 b (1778, réglé), 548x549 m, 550 d ; nouveaux 524-527, 1096-1101.
- En cours : 4e série Geneanet (gén. 9 et couples à parents connus).
- Lot b121 : pistes Épinoy en notes (352-355, 360, 364-367), site 62 bloqué.
- Pistes Haynecourt (arbre mimie83, niveau C, actes à voir) : 368 b 7 JAN 1750 ; 369 b 17 MAR 1748, d 18 SEP 1788 ; 370 b 10 MAR 1747 ; 371 b 25 NOV 1751 ; 377 b 13 JUN 1742 ; 754 b 5 FEB 1703 ; 755 b 28 JAN 1700 Abancourt, d 23 JAN 1772 ; 756 b 1 DEC 1719, m NOV 1752 avec 757 ; 736 1713-1781 ; 737 morte en 1757 ; 738 vers 1711-avant 1772 ; 739 1715-1782 ; 742 1716-1753 ; 743 1716-1784 ; 382 b 14 OCT 1759 ; 383 fille d'André Leroy et Marie Hélène Demy, née vers 1766 ; 1476-1479, 1484-1487, 1508-1513 (parents) dans le rapport.
  - 1472 Jean Copin (1683-1753) x 1473 Marie Anne Catherine Wargnier ; 1474 Gratien Boubay x Anne Barbe Tartar ; 1476 Hubert Boutrouille (1679-1742) x Justine Brisville (1683-1757) ; 1478 = 1484 = 1528 Pierre Antoine Noël (1672-1731) x Marie Catherine Cuvilier ; 1486 Valentin Herbert (1685-1765) x Jeanne François ; 1508 Philippe Bleusez x Scholastique Crespin ; 1510 Jean Chatelain x Anne Colaux ; 1512 Jean Charles Delsaux (1685-1769) x Marie Catherine Copin.
- En cours : Haynecourt (369 b+d, 368 b, 370 b, 371 b, 377 b, 755 d, 756x757 m).
- Lot b122 : 369 b+d, 368 b, 370 b, 371 b, 377 b, 755 d, 742 d, 737/741 d. 756x757 m : lacune 1749-52.
- En cours : Haute-Savoie (283 d, 282x283 m, 562 d, 563 d).
- Lot b123 : notes 282, 283, 562. À voir : 283 d (Bluffy 4 E 500, 12 FEB 1801), 282x283 m (Bluffy GG 4), 562/563 d (4 E 206).
- En cours : 283 d, 282x283 m, 563 d, 562 d, 2e essai.
- Lot b124 : 283 d, 562 d. 283 née aux Villards-sur-Thônes vers 1741.
- En cours : 282x283 m et 283 b (Villards-sur-Thônes), 563 d.
- Lot b125 : 282x283 m (12 JUL 1763), 563 d ; nouveaux 564-567. Reste 283 b (GG 1, vues 143-147, 156-161).
- En cours : Prez (265 d, 531 d, 530 d) puis Aisne (307 d, 295 d, 294 d).
- Lot b126 : notes 265, 530, 531 (dates Geneanet absentes de Prez). 307 : table « 6 août 1812 » ; 294 : table « 10 juillet 1846 » (acte vers la vue 281).
- En cours : actes 307 d, 294 d, 295 d+b, 576 d, 577 d, 293 d.
- Lot b127 : 294 d, 307 (=311) d, 295 d, 576 (=590) d.
- En cours : 295 b (Fère 28 APR 1757), 288 b, 577 d, 293 d, 294 b (Saponay 1757), 576 b.
- Lot b128 : 295 b, 293 d. 576 b vu (27 MAY 1708 Beuvardes) mais à confirmer par le mariage de 1737 à Fère.
- En cours : 576 m1 (Fère 1737), 290 b (Villers 1757), 298 b (Sergy 1754), 299 b et 300 b (Beuvardes ~1758, ~1760), 307 b (Fresnes ~1750).
- **LIMITE demandée par Clément (2026-12-25) : ne pas dépasser 85 % d'utilisation hebdomadaire.** Avant chaque nouvel agent, lancer `python3 outils/salve/utilisation.py`. À partir de 81 %, ne plus lancer d'agent : contrôles finaux et compte rendu.
- Lot b129 : 290 b, 298 b, 307 (=311) b. Restent 299 b, 300 b (Beuvardes 1756-61), 576 m1 (Fère 1737), 294 b (Saponay), 288 b, 577 d.
- Lot b130 : 300 b, 576 (=590) b ; nouveaux 1152, 1153.
- En cours : Beuvardes, dates Geneanet (299 b, 604 b, 595 d, 605 d, 602 d, 603 d) puis Sergy (596 d).
- Lot b131 : 604 b, 602 d, 603 d. Restent 595 d, 605 d (sép. 1771, vues 8-24), 299 b, 596 d.
- En cours : 4e série Geneanet (gén. 9 de l'Aisne et de la Marne).
- Lot b132 : pistes Geneanet (4e série) en notes sur 580, 581, 596, 599-601, 309, 612-619, 1152, 1198, 1204, 1212. Rien sur 582/583, 586/587, 588/589.
- En cours : Fresnes et Cierges (309 b, 618 b+d+m, 619 b+d, 614 d, 612 d).
- Lot b133 : 618x619 m, 309 b, 618 d, 619 d, 612 d ; nouveaux 1236-1239. 619 b vu, année à contrôler.
- En cours : 619 b (année), 614 d (Fresnes an III, 192-205), 612x613 m (Courmont 1729), 600x601 m (Beuvardes 1741), 601 b, 618 b.
- Lot b134 : 600x601 m, 612x613 m, 619 b, 614 d, 601 b ; nouveaux 1200-1203.
- En cours : Marne, Saint-Gilles (616x617 m 1747, 308 b 1749), et 580x581 m (Épieds 1747), 618 b (Fresnes 1725 vue 189).
- Lot b135 : 308 b, 616x617 m, 617 b, 618 b, 580x581 m ; nouveaux 1160-1163, 1232-1235.
- En cours : Épieds et Villers (581 b, 1162 d, 1163 d, 580 b+d, 581 d).
- Lot b136 : 581 d, 1162 d, 1163 d, 617 d.
- En cours : 616 d (Saint-Gilles 1769, vues 44-52), 580 b (Villers 5Mi1188) et d (1787-an IV), 1160 d, 1161 d (Villers 1747-51), 290 : fait.
- b137 : 616 d et 580 b non trouvés (vues en note). Feuilleter sans date précise rend peu : revenir aux actes datés.
- En cours : Nord, actes datés d'Abancourt et Haynecourt (755 b, 754 b, 756 b).
- Lot b138 : 755 b, 743 d ; nouveaux 1510, 1511. 754 b et 756 b vus mais non inscrits (à confirmer par mariage ou âge).
- En cours : Haynecourt, mariages 1725-1748 (754x755, 742x743, 738x739, 736x737) et sépultures 1785-1806 (756, 757, 736).
- Lot b139 : 742x743 m, 754x755 m, 738x739 m, 736x737 (=740x741) m, 756 b+d, 757 d (table) ; nouveaux 1484-1487, 1512, 1513. 1484/1485 = 1528/1529 (implexe).
- En cours : Haynecourt, baptêmes 1711-1717 (736, 738, 739, 742, 743), décès 1512, 736, 739.
- Lot b140 : 742 b, 743 b, 1486x1487 m, 1512x1513 m ; 1487 = Jeanne François. 739 b et 736 b vus, non inscrits (à confirmer par sépulture). 738 b : 1711 manque.
- En cours : Haynecourt, sépultures 1782-1792 (736, 739), 757 d (1793), 1512 d (1769), 1513, 1486, 1487.
- Lot b141 : 1512 d. 736 d, 739 d : restent vues 27-59 du BMS 1781-92.
- En cours : Haynecourt BMS 1781-92, vues 27-59 (736, 739).
- 736 d repéré (Haynecourt BMS 1781-92 vue 56, 30 JUL 1791, 41w2rgsk8lnx/9368a2d8-043c-470e-a869-3190af76163a) : prénoms et âge à relire au zoom. 739 d : absente des vues 28-57 (lecture rapide).
- En cours : zoom vue 56, vues 58-62 et 12 ; puis Yonne (630 d) et Nièvre/Yonne (626x627 m), Haute-Savoie (563 b).
- Lot b142 : 739 b+d, 630 d, 626x627 m ; nouveaux 1252-1255, 1478, 1479 (= 1484/1485 = 1528/1529). 736 d en proposition (prénom Jean Louis).
- Lot b143 : 596 d, 605 d. 595 d : 1772 faux. Agatha (index) et Berne : retestés le 25, toujours en panne.
- En cours : 603 b (Fère 1719), 597 d (Sergy 1790), 299 b (Beuvardes 1759-60), 599 d (Beuvardes fin 1771, vue 8 ?), 595 d.
- Lot b144 : 299 b. 599 d entre 1760 et 1771 (remariage Liégé). 603 b : date de l'arbre fausse.
- En cours : 5e série Geneanet (gén. 10 et 11 du Tardenois).
- b145 : pistes Geneanet datées (5e série) en notes sur 595, 597, 599-603, 606, 1196-1213, 1236-1239, avec vues de levistrejp. Registres de Beuvardes par nombre de vues : 314 = 1669-1721, 303 = 1722-1753, 227 = 1754-1770, 274 = 1771-1787, 250 = 1788-an IX ; Fresnes 271 = 1668-1746 ; Cierges 258 = 1676-1752.
- En cours, 1er lot (registre 1669-1721) : 1204 m (292), 1212 m (295), 606 b (299), 602 b (313), 1198 m (~299), 1202 m (274).
- Ensuite, 2e lot : 1203 d (165), 1213 d (246), 1202 d (63), 1212 d (40/227), 599 d, 1198 d, 600 d, 601 d (135/250) ; 3e lot, Fresnes 603 b (164), 1207 b (89) et d (170), Sergy 597 d, Cierges 1238 d, 1239 b et d.
- Lot b146 : 1204x1205 m, 1212x1213 m, 1198x1199 m, 1202x1203 m, 606 b, 602 b ; nouveaux 2396-2399, 2404-2411, 2424, 2425.
- En cours : 2e lot (Beuvardes, décès 1730-1795).
- Lot b147 : 1203 d, 1213 d, 1212 d, 601 d, 1202 d, 599 d, 1198 d.
- En cours : 3e lot : Fresnes (603 b, 1207 b+d), Sergy (597 d), Cierges (1238 d, 1239 b+d), Beuvardes (600 d).
- Lot b148 : 603 b, 1207 b+d, 597 d, 600 d, 1239 b+d, 1238 d ; nouveaux 2414, 2415, 2478, 2479. Les arbres levistrejp et genea12018 donnent des vues exactes : les suivre en priorité.
- En cours : 6e série Geneanet (levistrejp : parents de la gén. 11-12 et trous restants).
- b149 : pistes levistrejp datées avec vues sur 1199-1201, 1212, 2396-2398, 2404-2411, 2414, 2415, 2424, 2425. Non fait : 577, 1152x1153, 594x595.
- En cours, lot A (Beuvardes 1669-1721) : 1200 m (275), 2424 m (101), 2406 m (132), 2404 m (109), 2408 m (68), 2410 m (65), 1201 b (122), 2396 d (281), 2404 d et 2410 d (128).
- Ensuite, lot B : 2407 b (34), 2405 b (25), puis 1722-1753 : 2424 d (67), 2425 d (44), 2409 d (114), 2406 d (80), 2407 d (130), 1201 d (82), 1204 d, 1205 d, 1200 d.
- Lot b150 : 1200x1201 m, 2424x2425 m, 2406x2407 m, 2404x2405 m, 2408x2409 m, 2410x2411 m, 1201 b, 2404 d ; nouveaux 2402, 2403, 4810, 4823, 4848. 2410 d et 2396 d vus, non inscrits.
- En cours : lot B (Beuvardes 1722-1753 et 34, 25, 109).
- Lot b151 : 1205 b, 2424 d, 1201 d, 2406 d, 2407 b+d, 2409 d, 2405 b ; nouveaux 4811, 4814, 4815. 2425 d vu, à trancher.
- Lot b152 : 1266 d, 1267 b+d (implexe avec 1238/1239), 590 m. Hypothèse forte : 1185 = 2405.
- En cours : 7e série Geneanet. Ensuite : Beuvardes 1669-1721, vues 128-145 (1694-1698) : Sellier x Levasseur (1184x1185), Levasseur x Blanzy (2396x2397), 1202 b (10 SEP 1694), 1198 b (5 MAY 1696), 1199 b (30 SEP 1696), 1203 b (1696), 1212 b (7 OCT 1697).
- b153 : 7e série Geneanet notée (577, 288, 1152, 1153, 595, 578, 610, 611, 305, 632, 633, 635-637, 1268-1274, 318, 609, 613), vues dans les notes.
- Lots à voir : C = Cierges 1676-1752 (633 b 99, 635 d 236, 635 b 114, 1270x1271 m 110, 1268 d 174, 1268x1269 m 80, 636 b 122, 1271 d) ; D = Sergy, Seringes, Fresnes (632 b, 636 d, 637 b+d, 611 b+d, 610 d, 1268 b) ; E = Beuvardes 1694-1698 + 595 b+d + 1153 d ; F = Villers, Fère, Goussancourt, Oise (578 d, 609 d, 1152x1153 m, 613 d, 318 d, 305 d).
- En cours : lot E.
- Lot b154 : 595 b+d, 1202 b, 1198 b, 1199 b. Sellier x Levasseur et 1212 b : années perdues (1695, 1697-1699). 1203 b non trouvé.
- En cours : lot C (Cierges).
- Lot b155 (Cierges) : 633 b, 635 b+d, 1268 m+d, 1270 m+d, 636 b, 1271 d ; nouveaux 2536-2543. 1270 b (1692) non trouvé.
- En cours : lot D (Sergy, Seringes, Fresnes).
- Lot b156 : 611 b+d, 610 d, 613 d, 1268 b, 636 d, 637 b+d, 632 b.
- En cours : lot F (Villers 578 d, Fère 609 d et 1152x1153 m, Goussancourt 305 d, Oise 318 d, Beuvardes 1153 d).
- Lot b157 : 578 d, 579 d, 609 d, 1153 d, 1152x1153 m ; nouveaux 2304-2307. 305 d : date prouvée par mention, commune à lire (Goussancourt vue 115). 318 d : AD Oise demande d'accepter des conditions (Clément).
- En cours : 8e série Geneanet.
- b158 : 8e série Geneanet notée (1220-1223, 1236, 1237, 1269, 1272-1275, 639, 2538-2543). Lots : G Fresnes 1668-1746 (en cours) ; H Fresnes 1747-1781 + Cierges 26, 38, 77, 138 ; I Cierges 24, 106, 153, 168, 1758, 1807 ; J Fère 1688, Sergy 1738, Seringes 1783, Trélou 1727, Champvoisy (Marne).
- Lot b159 : 1236x1237 m, 1220x1221 m, 1222x1223 m, 305 d (Fresnes), 1236 d, 1223 d ; nouveaux 2440-2447, 2472-2475, 4882. Implexe prouvé 2440/2441 = 2474/2475.
- En cours : lot H (Fresnes 66, 94, 127 ; 1747-1781 ; Cierges 26, 38, 77, 138).
- Lot b160 : 1222 b+d, 1223 b, 1236 b, 1221 d, 1220 d, 1237 d, 1273 d, 1272 b, 1269 b ; nouveaux 2544, 2545.
- En cours : lot I (Cierges, le reste).
- Lot b161 (Cierges) : 1237 b, 2542x2543 m, 2540 d, 2541 d, 2543 d, 1272 d, 639 d ; nouveaux 5084-5087. 2542 d : années 1710-1711 perdues. 1270 b non cherché.
- En cours : lot J (Fère, Sergy, Seringes, Trélou, Champvoisy).
- Lot b162 : 1274 b+m+d, 1275 b+d, 1273 b, 639 b ; nouveaux 2546-2551. Reste 1272x1273 m (Champvoisy).
- Lot b163 : 306 = 310 b (Fresnes, 22 JUN 1739). 294 b et 288 b feuilletés sans succès (vues dans les notes).
- b164 : 9e série Geneanet notée (Morvan 626-631, 1254, 1255, 1262, 1263 ; Haute-Savoie 282, 561, 564, 565, 567). Ardennes et Marne (264, 274, 524, 526, 530, 550) pas encore faits.
- En cours : lot Haute-Savoie. Ensuite lot Morvan.
- Lot b165 (Morvan) : 627 d, 631 b+d, 1254 b+d, 1255 b+d, 1262 m+d, 1263 d ; nouveaux 2508-2511, 2524-2527.
- En cours : lot Haute-Savoie (282, 561, 564, 565).
- Lot b166 (Haute-Savoie) : 282 b, 561 b+d, 564 b+m, 565 d ; nouveaux 1123, 1128-1131.
- En cours : Les Villards-sur-Thônes et Bluffy (283 b, 282 d, 566, 567).
- Lot b167 : 282 d (Bluffy, 24 DEC 1796). 283 b et 567 d en propositions. 566 d : GG 2 vues 235 et suivantes.
- En cours : 10e série Geneanet (Ardennes, Marne, Nord).
- b168 : 10e série Geneanet notée. Lots : L Montcornet, Thin, Virginy (526, 527, 263, 528) en cours ; M Fresnes 1668-1746, vues 64, 66, 73, 86, 91, 180, 204, 214, 215, 236, 256, 261 (2440-2447, 2472, 2473, 4882) ; N Fresnes 5Mi1190, vues 20, 35, 37, 39, 44, + Beuvardes 11, Cierges 88, Gland 233. Nord (758, 1504, 1510) pas cherché.
- Lot b169 : 263 b+d, 524 d, 526 m+d, 528 d ; nouveaux 528, 1052-1055. Restent : 527 d (Montcornet E 3, 105-111), 525 d (Virginy 380-392), 262 b (Virginy 179-180, 183, 189-198).
- En cours : lot M (Fresnes 1668-1746).
- Lot b170 (Fresnes) : 4882x4883 m, 2446x2447 m, 2442x2443 m, 2472 b, 2441=2475 b, 4882 d, 2442 d, 2443 d, 2447 d, 2440=2474 d ; nouveaux 4883, 4884, 4886, 4892-4895, 4944, 4945, 9764. Implexe 2536/2537 = 4894/4895.
- En cours : lot N (Fresnes vues 204 et 256, 5Mi1190, Beuvardes 11, Cierges 88, Gland 233).
- Lot b171 : 2446 b+d, 2473 b+d, 2447 b, 2443 b, 2442 b, 2536=4894 b+d, 2472 d ; nouveaux 4885, 4887, 4946, 4947, 5072, 5073.
- En cours : lot O (Beuvardes avant 1669). Ensuite lot P : 527 d, 525 d, 262 b.
- Lot b172 (Beuvardes 5Mi1235) : naissances 2404, 2406, 2409, 2410, 2411, 2424 ; nouveaux 4808, 4809, 4812, 4813, 4818-4822, 4849.
- En cours : lot P (527 d, 525 d, 262 b).
- Lot b173 : 527 d, 262 b. 525 d : médias 387-388 à lire.
- En cours : 11e série Geneanet (gén. 11 du Tardenois). Ensuite Nord.
- b174 : 11e série Geneanet notée. Lots : Q Beuvardes 1669-1721 (en cours) ; R Beuvardes 1722-1787 (1188 d 132, 1191 d 3, 1196x1197 m 32, 1210x1211 m 28 APR 1722, 1210 d SEP 1733, 1208 d et 1209 d 1754-70 vues 46 et 212, 1197 d 235, 1211 d JUN 1772) ; S Sergy (1219 b 49, d 74 ; 1264 d 1754, 1265 d 1763), Fresnes (1206 d 42).
- Lot b175 (lot Q) : 1188x1189 m, 1190x1191 m, 1189 b+d, 1190 b, 1191 b, 1197 b, 1208 b, 1210 b, 1211 b ; nouveaux 2378-2383, 2394, 2395, 2416, 2417, 2420-2423. Implexes 2416/2417 = 2398/2399 et 2420/2421 = 2396/2397.
- En cours : lot R (Beuvardes 1722-1787).
- Lot b176 (lot R) : 1196x1197 m, 1210x1211 m, 1191 d, 1188 d, 1208 d, 1209 d, 1197 d, 2423 d ; nouveaux 2392, 2393. Proposition : 1210 d. 1211 d non trouvé.
- En cours : lot S (Sergy, Fresnes). Ensuite série Geneanet 12 (gén. 12 de Beuvardes : 2378-2383, 2392-2399, 2422).
- Lot b177 (lot S) : 1206 d, 1264 d. Proposition : 1219 b et d. 1265 d et 1264x1265 m non trouvés.
- En cours : 12e série Geneanet (gén. 12 Beuvardes, 2438, 1265 ; Nord 758, 1504, 1510).
- b178 : 12e série Geneanet notée. Proposition : 2396 d. En cours : lot T (Beuvardes 1669-1721 : 2378, 2381-2383, 2394, 2398). Ensuite lot U (Beuvardes 5Mi1235 : 2398 b 218, 2379 b ~208, 2397 b ~224 ; 1722-53 : 2399 d 25, 2397 d ~79 ; 1754-70 : 2422 d, 2395 d ; Fossoy 146 : 2392x2393 m), puis lot V (Nord : 1504x1505 m, 1510x1511 m).
- Lot b179 (lot T) : 2378x2379 m, 2394x2395 m, 2381 d, 2382 d, 2383 d, 2398=2416 d, 2394 d, 2379 d, 2378 d ; nouveaux 4788-4791. En cours : lot U.
- Lot b180 (lot U) : 2398=2416 b, 2397=2421 b+d, 2399=2417 d, 2379 b, 2422 d, 2395 d, 2392x2393 m ; nouveaux 4758, 4759, 4794-4797. Implexe 4796/4797 = 4946/4947. En cours : lot V (Nord).
- Lot b181 (lot V) : 1510x1511 m, 1510 b, 1511 b, 1504x1505 m, 1505 b ; nouveaux 3010, 3011, 3020-3023. 758 d vu, à confirmer.
- En cours : lot W (Raillencourt : 758x759 m, 759 d ; Abancourt sépultures : 1505, 1510, 1511, 1504).
- Lot b182 (lot W) : 1505 d, 1511 d. En cours : lot X (759 d déc. 1811, 758x759 m 1748-52, 1504 d 1740-43).
- Lot b183 (lot X) : 759 d ; nouveaux 1518, 1519. En cours : lot Y (Sailly-lez-Cambrai 758x759 m, 759 b ; Abancourt 1504 d vues 33-56).
- Lot b184 (lot Y) : 1504 d. Sailly-lez-Cambrai sans registre avant 1812 : 758x759 m, 759 b en impasse.
- En cours : lot Z (Morvan 628x629 m, 629 d, 628 b, 624). Ensuite lot AA : Beuvardes 1718-1730 (600 b, 599 b, 605 b, 1186x1187).
- Lot b185 (lot Z) : 628x629 m, 629 d, 624 d ; nouveaux 1256-1259. 628 b en lacune. En cours : lot AA (Beuvardes 1717-1741).
- Lot b186 (lot AA) : 605 b. 600 b et 599 b non trouvés. En cours : 13e série Geneanet (gén. 13, Beuvardes).
- b187 : 13e série Geneanet notée. En cours : lot BB (Beuvardes 1669-1721, décès gén. 13). Ensuite lot CC (5Mi1235 : 4812x4813 m 190, 4822x4823 m 251, 4797 b 102, 4822 b 115, 4848 b 100, 4821, 4794, 4795, 4759 b vers 97-100).
- Lot b188 (lot BB) : décès 4758, 4759, 4794, 4795, 4796=4946, 4797=4947, 4809, 4812, 4813, 4821, 4849. Proposition : 4819 d. 4818 d non trouvé. En cours : lot CC (5Mi1235) et relecture de l'âge de 2410.
- Lot b189 (lot CC) : 4812x4813 m ; propositions beuvardes_1632-1659.json. En cours : lot DD (625 d, 525 d, 4790x4791 m, 4790 d, 4788x4789 m), sans doute le dernier ou l'avant-dernier.
- Lot b190 (lot DD) : 625 d, 525 d, 4790x4791 m ; nouveau 9583. En cours : lot EE, dernier (Coulonges 4788x4789 m, 2394 b, 4788 b, 4823 b).
- Lot b191 (lot EE) : 4788x4789 m, 2394 b. Proposition : 4788 b.
- En cours : 14e série Geneanet (Morvan, Savoie, Ardennes).
- b192 : 14e série notée. En cours : lot FF (Morvan : 2510x2511 m, 2509 d, 2526 b+d, 2527 d, 2524 d, 2511 d). Ensuite, si < 81 % : Haute-Savoie (1130x1131 m, 1128x1129 m, 1128 d, 1129 d) et Montcornet (1052 d, 1053 d, 1055 d).
- Lot b193 (lot FF) : 2510x2511 m, 2509 d, 2526 d, 2527 d ; nouveaux 5022, 5023. 2524 d à relire.
- 80 % hebdo. En cours : lot GG, DERNIER (1130x1131 m, 1128x1129 m, 1128 d, 1129 d, relecture 2524). Ensuite : vérifications finales et compte rendu.
- Lot b194 (lot GG, dernier) : 1130x1131 m, 1128x1129 m, 1129 d, 1128 d, 2524 d ; nouveaux 2256-2260, 2262. PASSE ARRÊTÉE au seuil d'utilisation (81 %). Reprise : pistes « Piste Geneanet » des fiches ; Montcornet 1052 d, 1053 d, 1055 d ; Saint-André-en-Morvan 4 E 229/1 vue 18 (2526 b) ; Quarré 5 Mi 693/6 vue 90 (2511 d) ; Beuvardes 599 b (vues 67-68, 72-80), 600 b (299+), 1200 d ; Coulonges 4823 b (vues 39, 45-47).
- 2026-12-25 : Clément autorise l'accès aux sites web demandés, dont l'acceptation des conditions de réutilisation non commerciale de l'Oise (décès de 318, Mareuil-sur-Ourcq NMD 1812-1825 vue 30/120). À faire à la prochaine passe : il a demandé de ne PAS relancer la recherche pour l'instant.
- 2026-12-25 : outil web refait (éventail, arbre entier, croisements, carte animée) ; croisements déclarés dans `registre/croisements.json`. Croisement possible repéré, à vérifier : Hubert Boutrouille x Prudence Mallet = sosa 12208/12209 et 12242/12243.
- 2026-12-25, consigne de Clément : piste Godoncourt (Vosges, autrefois en Franche-Comté). C'est le sosa 196 François Poncot, douanier (branche de 3, pas de 2 : 196 > 98 > 49 > 24 > 12 > 6 > 3). PASSE ARRÊTÉE avant tout agent : 83 % hebdo (seuil 81 %), rien cherché.
- À lancer EN PREMIER à la prochaine passe : reconnaissance du site des AD Vosges (ni entrée 88 dans archives.json, ni sites/ad88.md : à créer), puis baptême de François Poncot (Ponsot, Ponçot) à Godoncourt, 1772-1783 (âges dits : 48 ans en 1821, 54 en 1836, 70 en 1849). Avant : relevés Geneanet Poncot/Ponsot à Godoncourt et communes voisines. Le lieu n'est qu'une origine déclarée (« Gaudoncourt, Vosges ») et ses parents sont inconnus : plusieurs François possibles, ne rien inscrire sans confirmation. L'acte qui tranche : mariage Poncot x Simonnin, Besançon, 10 OCT 1809 (memoirevive.besancon.fr, contrôle anti-robot : Clément).
- 2026-12-25 : mariage 196x197 lu sur captures de Clément (Besançon, 10 OCT 1809, 1E587). 196 né à Godoncourt le 7 JUN 1780, 197 née à Besançon le 23 FEB 1791 ; nouveaux 392 Charles Ponsot, 393 Jeanne Robert, 394 Jean Antoine Simonin, 395 Marie Monvoisin, 790 Charles Louis Monvoisin. Remplace la fourchette 1772-1783 : à Godoncourt, chercher PONSOT, baptême juin 1780, puis mariage Ponsot x Robert avant 1780. À Besançon : baptême 197 (fév. 1791), mariage Simonin x Monvoisin, décès 395 avant 1809.
- 2026-12-25, branche Ponsot (Opus seul, à la demande de Clément ; arrêt à 84 %, limite 85 %) : 392 d et 393 d (Godoncourt, A) ; 394x395 m et 790x791 m (relevés CEGFC, B) ; nouveaux 788, 789, 791, 1580-1583. 196 b et 392x393 m : mai-déc. 1780 absent en ligne ; si le mariage est du 13 MAR 1780, voir GG_10-35542 vues 12-14 (12 et 13 non lues).
- Suite : relevés CEGFC à ouvrir (index Geneanet, Besançon Ste-Madeleine) : Simonin x Bataillard 1765, naissances 1766-1767, décès 1787 ; Nicole/Laude, décès 1763. Puis AD Haute-Saône, Grattery : 392 b (20 FEB 1748), Ponsot x Alexandre (16 JAN 1736). Godoncourt : 393 b (4 APR 1757). Arras : 790 b (~1735).
- 2026-12-28, consigne de Clément : reprendre la branche de sosa 20-21 sur actes belges (mariage « posthume » de 42). Contrôle des 105 fiches (noms des relevés, chronologie) : une seule impossibilité, 42. Cause : l'import Prosapia avait pris le remariage de la veuve (Meilegem, 21 MAY 1902, Verbeken x Blauwaert).
- Lot b195 (Opus) : 42x43 m corrigé, 1 DEC 1870, Scheldewindeke n° 18, image vue. Session Agatha ouverte dans Chrome.
- Plan : voir en image les relevés des gén. 5-7 (lot 1 Baaigem/Schelderode ; lot 2 Dikkelvenne ; lot 3 paroissiaux). Douteux : date de décès de 85 (31 JAN 1858 à l'acte n° 3, DEC 1858 dans le mariage de 42), nom de 688 (Uvin/Verbeken), 324 d (° Bevere, épouse De Rycke), 344 d (épouses Beekman, Lampens), 1406 d (68 ans en 1800, marié en 1745).
- Lot b196 : notes de contrôle (324, 325, 344, 688, 1406, 86, 80). Lot b197 (agent 1) : 42 b+d, 86 b+m, 173 b, 43 b, images vues.
- En cours : agent 2 (84 d, 173 d, 172 d, 87 b+d, 85 d ; puis Dikkelvenne 166 m+d, 172 b).
- Lot b198 (agent 2) : 84 d, 173 d, 172 d, 87 b+d, 166x167 m, 160 b, images vues. En cours : agent 3 (85 d, 166 d, 172 b, 84 b, 85 b, 170x171 m, 168x169 m, 169 b, 168 b, 166 b, 1406 d).
- Lot b199 (agent 3) : 85 b+d, 166 b+d, 84 b, 170x171 m, 168x169 m, 169 b (nom corrigé en Van der Meersch), 174 b, 168 b, images vues ; 172 b = formulaire vide. Prochain : agent 4 (gén. 5-7 restantes, 320x321 m, 1406 d).
- En cours : agent 4 (81 b+d, 82 d, 83 b+d, 80 m+d, 160 d, 161 b+d, 163 d, 1406 d, 320x321 m).
- Lot b200 (agent 4) : 160 d, 161 b+d, 81 b, 163 d, 320x321 m, images vues ; 1406 d lu, homonyme probable, non appliqué.
- En cours : agent 5, DERNIER (utilisation inconnue, plafond de 5 agents) : 81 d, 82 d, 83 b+d, 80 m, 167 d, 168 d, 169 d, 162 b.
- Lot b201 (agent 5 + Opus) : 80 b+m (né Joannes Baptiste, 22 DEC 1803), 167 d, 168 d, 169 d, images vues.
- PASSE ARRÊTÉE le 2026-12-28 : 5 agents, utilisation hebdomadaire inconnue. À reprendre, registres repérés : 82 d (60086, 1876 n° 36), 83 d (60087, 1883 n° 4), 83 b (61570, 1819 n° 8), 81 d (88377, 1844 n° 2), 162 b (517/517_0900_000_00267_000/0_0720_r), 43 d (tables Meilegem 284615 et 495619, après mai 1902), 86 d (Munte ou Baaigem après avril 1894), 338 d (Zingem après 1810). FamilySearch : 41 b, 80 d, 82 m, 84 m, 171 d, 172 m, 174 m. Attente de Clément : 1406.
- Lot b202 : accord de Clément : 1406 b+d détachés, 80 « Joannes Baptiste dit Martin », 335 « Vanderdonckt ». Clément demande de continuer : reprise, 5 agents au plus de nouveau (utilisation inconnue). En cours : agent 6 (82 d, 83 b+d, 81 d, 162 b, 43 d).
- Lot b203 (agent 6) : 82 d, 83 b+d, 81 d, 162 b, images vues ; 43 d absent des tables de Meilegem 1901-1920. En cours : agent 7, FamilySearch (41 b, 80 d, 82 m, 84 m, 171 d, 172 m, 174 m+d, 175 d).
- Lot b204 (agent 7, FamilySearch) : 82x83 m (légitimation de 41), 41 b, 84x85 m, 172x173 m, 174x175 m, 160x161 m, 80 d, images vues ; 175 corrigée en Van Volsem.
- PAUSE demandée par Clément le 2026-12-28. Ne rien relancer sans son feu vert. À reprendre d'abord (FamilySearch, cc=2138513, liens complets par les relevés Prosapia) : 174 d (Baaigem 1844 n° 6), 175 d (Baaigem 1865 n° 23), 171 d (Gavere 1817 n° 7), 170 d (Gavere 1816 n° 5), 162 d (Vlierzele 1822 n° 13). Puis 175 b (Dikkelvenne mars 1794), 171 b (Gavere 25 MAR 1753), 345 b/m/d (Arcus ?), 43 d (Nederzwalm-Hermelgem et communes voisines), 86 d (Munte/Baaigem après 1894), 338 d (Zingem après oct. 1822), puis gén. 8 et plus.
- 2026-12-28, REPRISE à la demande de Clément : (a) suite de la branche belge par agents dans Chrome ; (b) branche de 790 (Monvoisin, Nicole, Simonin) par Opus sans Chrome (tables décennales de Besançon, AD25 : décès 1793-1802 `rfb6cn9sjxg2`, 1803-12 `xmp7kdf2bqvr`, 1813-22 `t0vjqnlk4rwg`), puis relevés CEGFC sur Geneanet et Arras (AD62) par agent. Utilisation inconnue : 5 agents au plus.
- En cours : agent 1 (décès 162, 170, 171, 174, 175 ; 345, 344, 171 b, 320 d, 321 d).
- Lot b205 (Opus, tables décennales de Besançon) : 790 d 24 DEC 1810 et 395 d 9 prairial an 2 (28 MAY 1794), relevés B ; piste 791 d 16 frimaire an 2 ; 394 et 789 absents. Repères : `xmp7kdf2bqvr` 455 = M 1808, 458 = M fin 1809, 460 = M 1810, 466 = début N, 514 = S 1809, 517 = fin S ; `rfb6cn9sjxg2` alphabétique (7 = Bataillard, 93 = Monvoisin, 98 = Nicole, 124 = Simonin) ; `t0vjqnlk4rwg` 225-233 = S. Tables 1823-32 à voir pour 394.
- Lot b206 : piste 394 d 4 JAN 1825 (`f0s2dz417jc3`, 189-196 = S). AD62 toujours en maintenance (503, 2026-12-28) : baptême de 790 à Arras bloqué. Actes de Besançon à lire sur Mémoire Vive (contrôle anti-robot, donc par Clément) : 790 d 24 DEC 1810, 395 d 9 prairial an 2 (St-Pierre), 791 d ? 16 frimaire an 2 (St-Pierre), 394 d ? 4 JAN 1825.
- Suite prévue : agent 2 sur Geneanet, relevés CEGFC de Besançon (Monvoisin, Nicole x Laude, Simonin x Bataillard).
- Lot b207 (agent 1) : 345 d, 344 m+d, 320 d, 321 d, 174 d, 171 d, images vues ; 345 corrigée en Arcus. Non lus : 170 d, 171 b, images de 162 d et 175 d. En cours : agent 2 (Geneanet CEGFC Besançon ; 170 d, 175 d, 162 d).
- Lot b208 : doute sur 171 b levé par les relevés des frères et sœurs (Prosapia).
- Lot b209 (agent 2) : relevés CEGFC : 788x789 m (parents : nouveaux 1576-1579), 788 d, 394 b, 197 b, 395 b, 1577 d, 1578 d, 1582 d, 1583 d ; images vues : 170 d, 175 d, 162 d. Pistes AD62 sur 790, 1580, 1581 (vues exactes, site en maintenance). Pas de relevé : 791 b, 1582x1583 m.
- À faire sur Geneanet : 1576x1577 m (~1740), 1578x1579 m (~1745), baptêmes 1577 (~1717), 1578 (~1716), 1583 (13 NOV 1701, GG 59), 1582, 791.
- En cours : agent 3 (Agatha, génération 8 : 324, 171, 332, 333, 343, 344, 346, 347, 348, 349).
- Lot b210 (agent 3) : 347 b, 346 b+m, 324 b+m+d, 332 m, 344 b, 349 b, 171 b, images vues. Restent : 333 b (01586, A_0565), 348 d (02206, B_0334 : mauvaise page lue, mai-juin ; chercher 14 JAN 1799), 343 d (01686 : page de gauche de 0_0139_r ou 0_0138 ; 24 AUG 1782).
- En cours : agent 4 (Geneanet, Besançon : 1576-1579, 1582, 1583, 791).
- Flandre, actes encore en relevé seulement (vue du relevé ; base Agatha `/fr/data/images/514/<dossier>/<vue>`), à lire au prochain lot, Dikkelvenne d'abord (un seul dossier, 514_1075_000_01586_000) : 333 b A_0565, 345 b B_0605, 343 b A_0474, 666 b A_0484, 666 m C_0667, 687 d C_0728, 690 m C_0675, 691 d C_0761, 702 b A_0563. Puis 01587 : 666 d 0_1107 ; 01589 : 667 d B_0965 ; 01584 : 686 b 0_0209, m 0_0346. Gavere : 342 m 01684/0_0027_r, 686 d 01684/0_0078_r, 343 d 01686/0_0139_r (gauche), 703 d 01686/0_0133_r. Merelbeke 02007 : 698 m 0_0371, d 0_0469 ; 348 m 02009/0_0025. Oosterzele : 692 b 02169/0_0458, m 02170/0_0145, 693 b 02169/0_0452, d 02175/0_0008. Mater (517_0900_000_…) : 325 b 00266/0_0500, 648 m 0_0623_r, 650 m 0_0612_r, 648 b 00265/0_0428_r.
- Lot b211 (agent 4, Geneanet) : 1579 d ; fratries notées. Échec : mariages 1576x1577, 1578x1579, 1582x1583 et baptêmes 791, 788, 789, 1577, 1578, 1582, 1583 : absents des relevés (Ste-Madeleine : mariages ~1761-91, naissances ~1762-91, décès ~1738-91). Il faut les registres de Besançon (Mémoire Vive, contrôle anti-robot) ou les contrats de mariage (AD25 3 E ; relevés `colgnecmcegfcdiv`). Pistes sans lien établi : Bataillard de Vyt-lès-Belvoir (contrat 1737, cdiv/11803), Simonin de Randevillers x Battaillard (1710, cdiv/9298).
- En cours : agent 5, dernier de la passe (Agatha, Dikkelvenne 01586 et voisins : 333, 343, 345, 666, 667, 687, 690, 691, 702).
- Lot b212 (agent 5) : 333 b, 345 b, 343 b+d, 348 d, 666 b+m+d, 667 d, 687 d, 690 m, 691 d, 702 b, images vues.
- PASSE ARRÊTÉE le 2026-12-28 : 5 agents, maximum sans chiffre d'utilisation. Reprendre par la liste « Flandre, actes encore en relevé seulement » ci-dessus, moins les actes de b212 : 686, 342, 703, 698, 348 m, 692, 693, 325, 648, 650. Puis Besançon : actes à télécharger par Clément sur Mémoire Vive ; Arras : vues AD62 notées sur 790 et 1580, quand le site rouvrira.
- 2026-12-29, nouvelle passe (`/salve`, « reprends la recherche de manière générale »), utilisation inconnue : 5 agents au plus. AD62 toujours en 503 (racine testée) : Épinoy, Bourlon, Arras bloqués. Plan : (1) Flandre, actes en relevé avec vue ; (2) Ardennes ; (3) Aisne ; (4) Morvan ou Haute-Savoie ; (5) selon les résultats ; Opus sur le Doubs sans Chrome.
- Lots b213-b215 (Opus, sans Chrome ; Dampjoux) : 198 b, 199 b, 396 d, 792 d, 398 b+m, 796 b+m, 797 d, 799 b+d, 1592 m, 1598 m, 1599 d, images vues ; nouveaux 796-799, 1592, 1593, 1598, 1599. Le BMS 1758-1790 est lu par la visionneuse (astuce dans ad25.md).
- Suite à Dampjoux : 798 d et 796 d (BMS 1737-1757 `07nr2fhpd8k5` vues 45-196 ; 1758-1762 `pcnsg1q5wzk0` vues 2-51), 397, 398, 399 d (`pcnsg1q5wzk0` vues 136-274, D 1793-1912 `m72z4gd8xlnr`), 798x799 m et 798 b (Liebvillers), 1598/1599 b (B 1659-1684 `zxsdg6217v9f`, BMS 1660-1680 `ml5vdg3f1pjw`), 1592 d, 1593 d, 1598 d (BS 1680-1726 après vue 46, S 1680-1712 `29tx3sjnv6ql`). Repères `hfrpc52qm7bg` : 15 = janv. 1693, 23 = 1697, 28 = 1699, 34 = 1701, 36 = 1702, 41 = fin 1703, 46 = début 1706.
- Lot b216 (Opus, Dampjoux) : 798 d, 1593 d, images vues. 796 d : `07nr2fhpd8k5` lu jusqu'à la vue 140 (avril 1751) sans succès ; reprendre 141-196, puis `pcnsg1q5wzk0` 2-51. Repères `07nr2fhpd8k5` : 10 = 1738, 18 = 1739, 27 = 1740, 37 = 1741, 47 = 1742, 57 = 1743, 68 = 1744, 77 = 1745, 86 = 1746, 103 = 1747, 110 = 1748, 121 = 1749, 130 = 1750, 137 = 1751.
- Dampjoux `pcnsg1q5wzk0` vues 136-181 (1774 à avril 1779), survol sans zoom : aucun décès de 397, 398 ou 399 repéré ; reprendre vues 182-274.
- Lot b217 (agent Flandre, 1/5) : 12 actes vus (342 m, 686 b m d, 703 d, 698 m d, 348 m, 692 b m, 693 d, 648 m, 650 m). Non tentés (plafond d'images) : 693 b (`A02169_000/0_0452`, rang 9), 325 b (`M00266_000/0_0500`, rang 15), 648 b (`M00265_000/0_0428_r`, rang 5). memoirevive.besancon.fr s'ouvre sans contrôle anti-robot.
- Lot agent Ardennes (2/5) : AD08 bloqué par « Anti-scraping protection » (non passé) : 1052 d, 1053 d, 1055 d, 526 b, 527 b non lus. Geneanet : mariage Rigobert Dupin x Marie Catherine Goujon, Havys, 24 JUL 1769 (image, idacte 59208), ajouté à `propositions/sosa_129.json` avec 516-519. Piste C (akinderpin) : Rigobert 15 MAR 1751 - 28 AUG 1819, Liart.
- Lot b218 (agent Aisne, 3/5) : 599 b, 1200 d (images vues). 600 b non trouvé (vues 299-312). Les actes 610, 612, 613, 578, 580, 616 de la liste étaient déjà faits (liste du journal périmée).
- Lot b219 (agent Agatha, 4/5) : 693 b, 325 b, 648 b, 338 d (+ 676, 677). Non tentés : 86 d (tables Baaigem 337015-337017 ; décès Munte 60708-60709), 43 d.
- Lot b220 (agent 5/5) : 566 d, 2511 d (images ; année de 2511 vérifiée par Opus, vue 89). 86 d non trouvé (tables Baaigem). 318 d : AD60 bloqué (403 puis contrôle Cloudflare), à faire par Clément. 2526 b non tenté (AD58, 4 E 229/1 vue 18/345).
- PASSE ARRÊTÉE le 2026-12-29 : 5 agents, maximum sans chiffre d'utilisation. 37 actes, 10 nouveaux ancêtres ; `arbre.py vue` et `gedcom` régénérés ; tests non lancés (pytest absent de la machine).
- Meilleures pistes : (1) Mémoire Vive (Besançon) s'ouvre désormais sans contrôle anti-robot : 1576x1577, 1578x1579 m, baptêmes 788, 789, 791, 1577, 1578, 1582, 1583 (GG 59, 13 NOV 1701) ; (2) Dampjoux sans Chrome : 397-399 d (`pcnsg1q5wzk0` vues 182-274), 796 d (`07nr2fhpd8k5` 141-196) ; (3) AD58 4 E 229/1 vue 18 (2526 b) ; (4) AD02 600 b (vues 313-314, puis 1722+) ; (5) 86 d : Munte 1914-1920.
- À faire par Clément : AD Ardennes (bouton « Continue ») : Montcornet 1055 d (26 MAY 1751, E 3), 1052 d (12 DEC 1737), 1053 d (4 JUN 1741) ; AD Oise (case Cloudflare) : Mareuil-sur-Ourcq NMD 1812-1825 vue 30/120 (318 d).
- 2026-12-29 (soir), nouvelle passe, consigne : branches FRANÇAISES uniquement (ni Belgique, ni Italie, ni Suisse). Utilisation inconnue : 5 agents au plus. AD62 toujours en 503. Plan : agent 1 Besançon (Mémoire Vive : actes connus par relevé, puis mariages et baptêmes manquants) ; en parallèle, Opus sur Dampjoux sans Chrome (397-399 d, 796 d) ; ensuite Haute-Saône (Grattery, 392) et Haute-Savoie, Aisne, Yonne/Nièvre selon les pistes datées.
- En cours : agent 1 (Besançon).
- Opus, Dampjoux sans Chrome (planches ; `planches_ad25.py` demande Pillow, absent du Python système : venv temporaire) : BMS 1758-1790 `pcnsg1q5wzk0` vues 182-273 (mai 1779-1790), BMS 1791-92 `vgl9ws1n2p07` 2-10 et D `m72z4gd8xlnr` 2-19 (an I à an X) : aucun décès de 397, 398, 399 (SURVOL à petite échelle, pas de lecture de près). F. Simonin de Pozet encore cité vers l'été 1784 (vue 223). Ne pas refaire ces vues ; pistes restantes : D an XI et après pour 397/399, paroisses voisines.
- Lot b221 (agent 1/5, Mémoire Vive) : 790x791 m, 788x789 m, 394x395 m, 197 b, 394 b, 395 b, 1583 b, 1582x1583 m, 1583 d, 1582 d, 790 d, images vues ; nouveaux 3166, 3167. 791 b en proposition. Fiche sites/am-besancon.md créée (recherche nominative). En cours : agent 2 (Besançon, génération 10 et 11).
- Lot b223 (agent 2/5, Mémoire Vive) : 788 b+d, 789 b, 1578x1579 m, 1579 b+d, 1578 d, 1577 d, 1576 d, 3166x3167 m ; nouveaux 3156-3159. 1576x1577 m introuvable à Besançon. Suite : Orchamps-Vennes (1576 b, ~1712), Vyt-lès-Belvoir (1578 b, 3156x3157). En cours : agent 3 (Haute-Saône : Saint-Gand, Grattery).
- Lot b224 (Opus, sans Chrome) : 1576 b (Orchamps-Vennes, 8 JUN 1715, q6lv0npkz452 vue 47) ; nouveaux 3152, 3153. 3152x3153 m non repéré (zk07gl96wbtx 17-28). Reste : Vyt-lès-Belvoir (1578 b ~1716, 3156x3157).
- Lot b225 (agent 3/5, AD70) : 392 b et 784x785 m en proposition (identité non prouvée), 1577 b non repéré, 1576x1577 m à chercher (3E463_1 vues 37-46). Fiche sites/ad70.md. En cours : agent 4 (Godoncourt, Fresnes-sur-Apance, Saint-Gand).
- Lot b226 (Opus) : 1578 b (Vyt-lès-Belvoir, 24 DEC 1715, 2bhqxkvz6pn8 vue 76). 3156x3157 m non repéré (k07r385jnxld 19-24). Repères Vyt B : 74 = 1715, 80 = 1717, 84 = 1719, 100 = 1725.
- Lot b227 (agent 4/5) : mariage Ponsot x Dorée (Fresnes-sur-Apance, 1775) en proposition ; pas de mariage à Godoncourt le 13 MAR 1780 ; Saint-Gand : 463EDEPOT2 vues 36-45 à lire (mariage de 1744 commençant vue 36). En cours : agent 5, DERNIER (Saint-Gand, Nièvre, Haute-Savoie, Aisne).
- Lot b228 (agent 5/5 + Opus) : rien d'appliqué ; 2526 en proposition ; Saint-Gand, Talloires (avril 1723 non lu), Beuvardes, Les Villards sans résultat (vues lues sur les fiches).

### PASSE ARRÊTÉE (2026-12-29)
Raison : 5 agents (utilisation INCONNUE, aucun chiffre donné). Meilleures prochaines pistes : Talloires EDEPOT 275 GG 1 avant la vue 54 (avril 1723, sosa 563) ; Saint-Gand 463EDEPOT2 vues 27, 37, puis 1-22 (1576x1577) ; Fresnes 1E208/3-4, sépulture d'Anne Françoise Dorée 1775-1780 (392) ; 3152x3153 à Orchamps-Vennes ; Beuvardes 1722-1753 vue 6+ (600).

### Nouvelle passe (2026-12-29, 23 h) — « jusqu'à 40 % de l'utilisation hebdomadaire »
- Correction de la passe précédente : 563 b, avril 1723 était DÉJÀ lu sans succès (vues 49-51) ; ne pas refaire.
- `utilisation.py --seuil 40` : INCONNU (`.salve/usage.json` absent), pas de chiffre de départ : 5 agents au plus. Branches françaises d'abord (suite de la passe précédente).
- Plan : agent 1 = Aisne, actes datés jamais lus (Fresnes, Cierges, Beuvardes : 1270, 2414, 2415, 2395, 4790, 4791, 600) ; Opus, sans Chrome, sur le Doubs.
- Opus, Dampjoux : 796 d en proposition (Joseph Simonin de Poset, 25 APR 1760, `pcnsg1q5wzk0` vue 27) ; lus `07nr2fhpd8k5` 141-196 et `pcnsg1q5wzk0` 2-51. Lot b231 : 3156x3157 m (Vyt-lès-Belvoir, 26 SEP 1702, `k07r385jnxld` vue 17).
- Vyt-lès-Belvoir, repères : B `2bhqxkvz6pn8` 8 = 1675-76, 14 = 1680, 20 = 1684, 28 = 1688, 40 = 1695, 62 = 1708-09, 72 = 1714 ; M `k07r385jnxld` 15 = 1698-99, 17 = 1702-04, 19 = 1707-10 ; S `gb32l7vskwxt` 40 = 1722, 42 = fin 1723, 46 = fin 1725, 48 = fin 1726, 56 = 1732-33, 64 = 1738. Baptême de 3156 non repéré en 1675-1684 (vues 8-20, survol). Sépultures 40, 42-46, 48, 56, 64 : rien pour 3156 ni 3157.
- Lot b232 (agent 1/5, Aisne) : 2414x2415 m, 2415 b+d, 1270 b, 4791 b ; nouveaux 4828, 4830, 4831, 9582 ; 4790 b en proposition ; 2395 b : lacune ; 600 b non trouvé.
- Lot b233 (agent 2/5, Nord) : 1524 d, 1525 d, 3054x3055 m, 1527 b, 3053 b. 3055 b à zoomer (Haynecourt vue 8) ; 1524x1525 et 3051 d non trouvés.
- Lot b234 (agent 3/5, Haynecourt) : 3055 b, 1530 b, 1528 b, 3060 m (1685). 1531 b probable 1688 (note).
- Lot b235 (agent 4/5, Goeulzin) : 1524x1525 m (1726), 6103 d ; 1528 m en proposition ; 760 pas en ligne. En cours : agent 5, DERNIER (Haute-Savoie).
- Lot b236 (agent 5/5, Haute-Savoie) : 563 b (22 JUL 1723), nouveaux 1126, 1127 ; 567 b en proposition.

### PASSE ARRÊTÉE (2026-12-30)
Raison : 5 agents (utilisation INCONNUE : `.salve/usage.json` absent, la limite de 40 % n'a pas pu être vérifiée). Meilleures prochaines pistes : Bluffy GG 2 avant la vue 50 (1128) ; Haynecourt mariages mi-1695 à 1700 (3052x3053) et 1753+ (764x765) ; Wasnes 5 Mi 050 R 038 vue 33 (3048 d) ; Saint-Gand 463EDEPOT2 vues 27, 37, 1-22 (1576x1577) ; Vyt-lès-Belvoir, naissance de 3156 avant 1684 (vues 8-20 survolées) ; Pas-de-Calais dès que le site revient (503 le 2026-12-30).

### Nouvelle passe (2026-12-30, soir) — consigne : reprendre les « à trancher » et les pistes en pause, un cas à la fois, en remontant chaque branche jusqu'au blocage
- `utilisation.py` : INCONNU, pas de chiffre : 5 agents au plus.
- Cas 1 : sosa 129 (Dupin de Liart, lignée du nom ; proposition prête, AD08 rouvert) : relire les actes clés, puis 128, 258, 259, 516-519 et au-dessus (Liart, Havys). Ensuite, dans l'ordre : autres cas à trancher dont le site est ouvert (178-181 si le Pas-de-Calais est revenu, 392, 283/567, Beuvardes 1184/1185…). Doubs par Opus, sans Chrome, en parallèle.
- En cours : agent 1 (Liart, Havys).
- Lots b237-b239 (Opus, Doubs sans Chrome) : cas 779 réglé ; 1558 b+m+d, 1559 b, 3116 m, 3119 d ; nouveaux 1558, 1559, 3116-3119, 6232, 6234. Lu : Hôpitaux `1nt82fjzcgs5` 28-118 (70 = févr. 1710, 79 = mars 1713, 98 = nov. 1717, 107 = oct. 1719, 118 = juil. 1722), `9f3cqb4rk7wg` 13-66 (13 = 1670, 21 = 1672, 27 = 1674, 31 = 1676, 45 = 1680, 57 = 1683, 66 = 1685) ; Jougne B `5vkwchx8qgjz` 2-32, M `xr1gb0wz5728` 2-10 (4 = 1667, 5 = 1669). Pas trouvé : mariage François Cannelle x Boucaud.
- Lots b240-b241 : note 778, 407 b réglé. 814x815 : mariage à chercher (Fleurey n'a rien en ligne avant 1783 ; paroisse de rattachement à trouver). Saint-Hippolyte BMS 1737-1754 `l16dwn9q23zj` : 58 = titre 1745, 62 = titre 1746.
- Lot b242 : 796 d, 808 d, 809 d (propositions acceptées par recoupement) ; naissances 808/809 : lacune 1693-1712.
- Lot b243 (Opus) : 9 propositions anciennes acceptées après relecture des fiches (736/740 b+d, 2396/2420 d, 1210 d, 283 b, 567 d, 4790 b, 4788 b) ; nouveaux 1472, 1473, 1480, 1481, 9576, 9577, 9580, 9581. À remonter : Jean Copin x Warnier (Haynecourt, vers 1705-1712), Gilles Chapron x Doulion (Beuvardes, avant 1652), Léonard Boucher x Beaufort (Coulonges, avant 1633). Restent : 129 (agent 1), 178-181, 392, 791, 141, 567 b, 1528, 1184-1185, 1219, 2526, 4819, Beuvardes 1632-1659.
- 778, parents : homonyme (x Anne Cannelle) non trouvé, mariages survolés à petite échelle : Hôpitaux `1nt82fjzcgs5` 119-145 (128 = nov. 1723, 134 = avr. 1725, 141 = avr. 1726, 145 = déc. 1726) et `m2gdvr97lbt8` 3-11 (3 = avr. 1727, 6 = 1728, 11 = 1730). Vues 146-147 non lues. Reprendre par les sépultures de François Robbe-Griller avant 1758. L'agent 1 (Liart) tourne toujours.
- 2026-12-30 : Clément lève le plafond d'agents (« pas de limite ») ; continuer jusqu'à ce qu'il dise d'arrêter. Toujours un seul agent Chrome à la fois. Dossiers de propositions réglés : 10 sur 22. En cours : agent 1 (Liart) ; Opus : 412 b (Morteau).
- 412 b, Morteau `nhqfzlc9k16w` : 1737 (vues 2-44) et 1738 (45-85) survolées en planches de 9, aucun enfant de Pierre Gauthier x Jeanne Claude Renaud. Repères : 2 = janv. 1737, 24 = mai-juin, 37 = nov., 45 = janv. 1738, 65 = mai, 74 = août-sept., 86 = titre 1739. Pas de registre de Morteau en ligne entre 1724 et 1737 : si né vers 1728 ou 1736, introuvable à Morteau. 1739 (87-123) survolé aussi, rien. Lot b244 : 412 b bloqué (lacune 1724-1737).
- Lot b245 (Opus) : remontée de 796 arrêtée à 1592 x 1593 (mariage 1695 relu, aucun parent ; Dampjoux 1659-1680 survolé, pas de Nicolas ; Vaufrey rien avant 1722).
- Agent 1 (Liart, 85 gestes, 55 images), lot b246 : cas 129 réglé ; 64 b, 129 b+d, 258 b+m+d, 259 d, 516 b+m+d, 517 b+d, 518 m, 1032 d ; nouveaux 516-519, 1032-1039 ; croisements 1034=1036, 1035=1037. AD62 toujours en maintenance. Dossiers réglés : 11 sur 22. Reste à Liart : mariages Goujon x Pichat et Dupin x Beuzart (E 3, vers 1711-1715, vues 44-49 ; 48, 50-52 survolées), baptêmes 518 (E 3, vues 54-56), 259 (Havys, vers 1745).
- Agent 2 lancé : fin de Liart, puis 791 (notice NICOLE 1737), 141 (sépultures Bluffy), 392 (Godoncourt).
- Lot b247 (Opus) : 1219 b+d acceptés ; 4819 d, 2526 b, 1528 m refusés. Dossiers réglés : 15 sur 22. Restent : 141, 392, 791 (agent 2), 567 b, 1184-1185, Beuvardes 1632-1659, 178-181 (AD62 fermé). À part : `italie_filz_bisoffi`.
- Agent 2 (105 gestes, 50 images), lots b248-b249 : 1032 m, 518 b, 258 m (cote AD08), 791 b, 141 b ; 4794, 4795, 4822 b ; nouveaux 9588-9591, 9644, 9645. 392 m : lacune à Godoncourt (24 avril-déc. 1780). Repères Liart E 3 : 33-34 = 1710, 35-38 = 1711, 39-42 = 1712, 43-47 = 1713, 49 = janv.-févr. 1714, 53 = févr.-juin 1715, 54 = juin-nov. 1715, 55 = nov. 1715-févr. 1716. Dossiers réglés : 17 sur 22.
- Agent 3 : Beuvardes (homonymes 1624-1636, mariage Ourticq x Levasseur 1733-1750), Grattery (autre Charles Ponsot ?), Les Villards (567), Liart E 3 vues 1-32.
- Agent 3 (125 gestes, 48 images), lot b250 : 1185 d ; croisement probable 1185=2405 ; 567 d retiré ; 4822 m refusé en l'état. Repères : Beuvardes 1722-53 : 111 = mai-juin 1737, 112 = juil. 1737. Grattery EC_3E483_3 : 18 = févr. 1746, 22 = juin 1746, 26 = fin 1746 (20-30 s par vue). Liart E 3 : 22 = titre 1708, 26 = titre 1709, 29 = titre 1710, 31-32 = 1710 (21-32 survolées sans Goujon x Pichat ni Dupin x Chappler).
- Agent 4 : Grattery 1-17, 19, 24 (392) ; Beuvardes homonymes 1624-1638 (4797, 4759, 4821, 4848) ; Villards mariage 566x567 ; Liart E 3 vues 1-20 ; AD62 (178-181).
- Agent 4 (80 gestes, 55 images), lot b251 : 392 b, 784 m, nouveaux 784, 785 ; 566x567 m introuvable. AD62 toujours en maintenance. Dossiers réglés : 19 sur 22 (restent Beuvardes 4797/4759/4821/4848, 567, 178-181).
- Agent 5 : Liart E 3 vues 2-20 ; Grattery 784/785 b et parents ; Haynecourt 1472x1473 ; Beuvardes 9580x9581.
- Agent 5 (90 gestes, 55 images), lot b252 : 1472/1480 d ; 2064, 2065 nouveaux (premier mariage de 1032, 21 MAY 1703) ; 784 b en proposition. Repères Haynecourt : 97-98 = 1708, 100 et 102 = 1710, 103-104 = 1712, 132 = janv.-mars 1753. Beuvardes 5Mi1235 : 190 = mariages 1644-46, 191 = 1646-48. Lus sans succès : ces vues, pour 1472x1473 et 9580x9581.
- Agent 6 : Haynecourt vue 16 (Jean Copin, NOV 1683) et mariages 1703-07, 1709 ; Liart E 2 (1691-1702) ; Grattery 1791 (784) ; Beuvardes 192-194, 189.
- Agent 6 (100 gestes, 54 images), lot b253 : 1472/1480 b+m, 1034/1036 b+m, 1035/1037 b, 2064 d, 2065 d, 784 b+d ; nouveaux 1568, 1569, 2068-2075, 2944, 2945, 2960, 2961. 9580x9581 m : Beuvardes vues 190 et 192 sans Chapron.
- Agent 7 : Antheny E 1 (Pichat, Courtois), Liart E 2 (Goujon, Moreau), Haynecourt (Copin x Wagon), Combeaufontaine (785), Grattery (Ponsot x Real).
- Agent 7 (110 gestes, 60 images), lot b254 : 785 b, 1568 m, 2070/2074 m+d, 2944/2960 m (réserve) ; nouveaux 1570, 1571. Non trouvés : 2068, 2069, 2071 d.
- Agent 8 : Combeaufontaine (1570x1571), Grattery (1569 d 1751, 1568 d 1719, 785 d 1757), Bougnon (Real x Michel), Estrebay (1038x1039, 519 b, Courtois).
- Agent 8 (85 gestes, 57 images), lot b255 : 519 b, 1038 m, 2078 d, 1569 d, 785 d ; nouveaux 2076-2079 ; nom de 1039 corrigé (Demaçon). Non trouvé : 1570 m. Non tentés : 1568 d (1719), 1039 b (image floue).
- Agent 9 : Antheny (1038 b, 2076 m+d), Champlin (1038 remariage), Estrebay (1039 b, 2078 m, 2079 d), Havys (519 d), Liart E 2 par adresse directe (2068, 2069 d).
- Agent 9 (80 gestes, 49 images), lot b256 : 1038 b, 1039 b, 2078 m, 2076 d, 519 d ; nouveaux 4156-4159 ; 2079 d en lacune. Non trouvés : 1039 d, 2068 et 2069 d (Liart E 2 vues 17-26). Non lu : 2076 m (1 JUL 1670).
- Agent 10 : Antheny 13-15 (2076 m), Liart E 2 27-61 et E 3 (2068 d), Estrebay (4158 m et d, 4159), Champlin (4156, 4157).
- Agent 10 (arrêté à la demande de Clément, env. 45 gestes, 40 images), lot b257 : 2076 m, 4158 d, 4159 d ; 2068 mort avant le 6 JAN 1703.
- **PASSE ARRÊTÉE le 2026-12-31**, à la demande de Clément (reprise plus tard). Dossiers « à trancher » : 19 sur 22 réglés ; ouverts : Beuvardes (4797, 4759, 4821, 4848), 567, 178-181 (AD62).
  Prochaines pistes : Liart E 2 vues 37 et 40-60 (2068 d) puis E 3 (2069 d) ; Antheny E 1 après la vue 77 (2077 d, 1692-1703) ; Estrebay E 2 vue 92 (2078 d, 27 JUL 1702 ?) et 150-154, 156, 160-167 (1039 d) ; Champlin avant 1716 (4156, 4157) ; Combeaufontaine EDEPOT6 vue 30 puis avant 29 (1570 m) ; Grattery EDEPOT5 vers 60-66 (1568 d, 1719) ; Haynecourt sépultures 39, 40, 44-46 (2944, 2945) ; Beuvardes 5Mi1235 vues 71-79 et 104-122 ; Les Villards : contrat de mariage 566x567.
