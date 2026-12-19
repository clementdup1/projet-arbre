# T0039 - transcription du vérificateur (relevé, niveau B) - écrite avant lecture de resultat.json

Méthode : requête POST propre (script /tmp/v39/q.py, hors projet) sur https://www.natitrentino.mondotrentino.net/openpa/data/nascite, cognome bisoffi, naissances 1815-1923 (985 fiches, paginées par 100), puis filtres locaux. Chrome non utilisé.

## Fiche relevée (metadata.id 753304, remoteId nascita_2032606, id_access 908877)
- Bisoffi Maria Teresa, sexe F, née 17 DEC 1865, paroisse Trambileno - S. Mauro, comune Trambileno.
- nome_padre : Domenico ; cognome_madre : Zencher ; nome_madre : Maria.
- numero_volume / pagina / atto : vides ; stato C ; saisie 2020-02-24. Seule fiche Bisoffi du 10-24 déc. 1865 (une seule naissance le 17 déc. 1865).
=> Parents selon le relevé : Domenico Bisoffi (le père porte le cognome de l'enfant) et Maria Zencher.

## Contrôle de cohérence
- Fiche de la fille Amelia : 754837, Amalia Ermenegilda Bisoffi, 6 AUG 1896, Trambileno ; père Francesco, mère « Bisoffi Maria ». Date et lieu = P0038 (Amelia, 6 AUG 1896).
- Ménage Francesco + « Bisoffi Maria » à Trambileno : Santa 17/02/1889, Elvira Paolina 15/09/1890, Atilio Rodolfo 30/11/1892, Amalia Ermenegilda 06/08/1896, Eugenio Francesco 06/10/1898, Emilia Rosalia 01/11/1900, Giuseppe 08/03/1903. Première naissance 1889 : Maria (° 1865) a 23 ans, dernière en 1903 : 37 ans. Âges plausibles.
- Fratrie de Maria Teresa (père Domenico, mère Zencher Maria) : Antonio Domenico 1850, Francesco 1852, Giovanni Santo 1855, Giuseppe Domenico Massimino 1858, Albina Maria Carolina 1861, Anna Gioseffa 1863, Maria Teresa 1865, Angelo Francesco 1868. Mère à ~14 ans d'écart cohérent ; ménage distinct d'un autre Domenico + Potrich Cattarina (naissances 1856-1868 en parallèle, dont Francesco Giuseppe 27/04/1861 et Giovanni Guerino 27/07/1866) : deux Domenico différents en même temps, donc pas de confusion de fratries (et le Francesco du mari, fils de Domenico + Potrich selon MyHeritage, n'est pas le frère de Maria).
- Le relevé note la mère de la fratrie tantôt « Zencher », tantôt « Bisoffi » : usage du nom d'épouse variable. Le « Bisoffi » de la mère d'Amelia est donc ambigu (nom de naissance ou d'épouse).
- Homonymes Maria Bisoffi nées 1855-1870 dans le relevé (Trambileno sauf mention) : Maria Virginia 1856 (Francesco/Bisoffi Carlina), Maria Virginia 1858 (Valentino/Patoner Angela), Maria Rosa Teresa 1859 (Rovereto), Maria Paulina 12/09/1865 (Giuseppe/Rigo Rosa), Maria Angela 07/11/1865 (Giovanni/Pernat Carolina), Maria Teresa 17/12/1865 (Domenico/Zencher Maria), Maria Santa 1868 (Cristano/Bisoffi Maria), Maria Melania 1870 (Giovanni/Comper Angela). Rien dans la base (naissances seules, pas de mariage, pas de décès) ne distingue la bonne : le relevé ne relie donc pas lui-même Maria, mère d'Amelia, à la naissance du 17 déc. 1865.
- Seul discriminant : la date de naissance 17 DEC 1865 portée par la Maria épouse de Francesco dans le GEDCOM MyHeritage (piste C, issue d'un arbre FamilySearch « Maria Bisoffi (née Zencker) ») ; elle correspond exactement à la fiche 753304. Le « Zenker/Zencker » du MyHeritage et de l'Excel reprend le nom de la mère de la fiche (Zencher) : cohérent avec cette fiche comme source, pas avec une épouse née Zencher (le relevé écrit alors « Zencher », comme pour Francesco + Zencher Regina). Le MyHeritage donne en revanche des parents erronés pour elle (Domenico « Zencher » + Catterina Patrich), contredits par le relevé.

## Conclusion de ma lecture
Le relevé nomme Domenico Bisoffi et Maria Zencher comme parents de Maria Teresa Bisoffi, ° 17 déc. 1865 à Trambileno. Lecture de la fiche : sûre. Identification de cette Maria Teresa avec la mère d'Amelia : cohérente (âge, lieu, date de l'arbre, absence de contradiction) mais fondée sur une date d'arbre non citée ; homonymes non éliminés par un acte (pas de mariage ni décès consultables). Confiance : moyenne.
