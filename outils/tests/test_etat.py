import etat_lib as el


def tache(id_, gen, branche, statut="a_faire"):
    return {"id": id_, "personne": "P0001", "generation": gen, "branche": branche,
            "statut": statut, "tentatives": 0, "pistes": [], "notes": [],
            "debloquer_par": None, "motif": None, "cree_le": "", "maj_le": ""}


def test_nouvel_id():
    assert el.nouvel_id({}, "P") == "P0001"
    assert el.nouvel_id({"P0009": {}}, "P") == "P0010"
    assert el.nouvel_id({"PR0003": {}}, "PR") == "PR0004"
    assert el.nouvel_id({}, "T") == "T0001"


def test_sosa_generation():
    assert el.sosa_vers_generation(1) == 0
    assert el.sosa_vers_generation(4) == 2
    assert el.sosa_vers_generation(15) == 3
    assert el.sosa_vers_generation(16) == 4


def test_aller_retour(racine_tmp):
    etat = el.Etat(
        personnes={"P0001": {"id": "P0001", "prenoms": "Marie-Cécile", "nom": "De Groote"}},
        preuves={"PR0001": {"id": "PR0001", "extrait": "née à Bourguignon"}},
        taches={"T0001": tache("T0001", 2, "De Groote")},
    )
    el.sauver(racine_tmp, etat)
    relu = el.charger(racine_tmp)
    assert relu == etat
    texte = (racine_tmp / "etat" / "personnes.json").read_text(encoding="utf-8")
    assert "Marie-Cécile" in texte


def test_prochaine_vague_largeur():
    etat = el.Etat(personnes={}, preuves={}, taches={
        "T0001": tache("T0001", 2, "Dupin"),
        "T0002": tache("T0002", 2, "Dupin"),
        "T0003": tache("T0003", 2, "Roch"),
        "T0004": tache("T0004", 3, "Filz"),
        "T0005": tache("T0005", 2, "Roch", statut="prouve"),
    })
    assert el.prochaine_vague(etat, 3) == ["T0001", "T0003", "T0002"]


def test_reinitialiser(racine_tmp):
    etat = el.Etat(personnes={}, preuves={}, taches={
        "T0001": tache("T0001", 2, "Dupin", statut="en_cours"),
        "T0002": tache("T0002", 2, "Roch", statut="en_cours"),
    })
    el.sauver(racine_tmp, etat)
    (racine_tmp / "travail" / "T0002").mkdir(parents=True)
    (racine_tmp / "travail" / "T0002" / "resultat.json").write_text("{}", encoding="utf-8")
    remis = el.reinitialiser_en_cours(racine_tmp)
    relu = el.charger(racine_tmp)
    assert remis == ["T0001"]
    assert relu.taches["T0001"]["statut"] == "a_faire"
    assert relu.taches["T0002"]["statut"] == "en_cours"


def test_cli_resume(racine_tmp, capsys):
    import etat as cli
    el.sauver(racine_tmp, el.Etat(personnes={}, preuves={}, taches={"T0001": tache("T0001", 2, "Dupin")}))
    cli.main(["--racine", str(racine_tmp), "resume"])
    sortie = capsys.readouterr().out
    assert "a_faire" in sortie
    assert len(sortie.splitlines()) <= 15


def test_cli_prochaine_vague_marque_en_cours(racine_tmp, capsys):
    import etat as cli
    el.sauver(racine_tmp, el.Etat(personnes={}, preuves={}, taches={"T0001": tache("T0001", 2, "Dupin")}))
    cli.main(["--racine", str(racine_tmp), "prochaine-vague", "--n", "4"])
    assert "T0001" in capsys.readouterr().out
    assert el.charger(racine_tmp).taches["T0001"]["statut"] == "en_cours"
