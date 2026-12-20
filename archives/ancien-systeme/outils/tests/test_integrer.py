import json

import pytest

import etat_lib as el
import integrer as ig
from conftest import personne


def tache(tid, pid, gen, branche, statut="en_cours", **kw):
    t = {"id": tid, "personne": pid, "generation": gen, "branche": branche, "statut": statut,
         "tentatives": 0, "pistes": [], "notes": [], "debloquer_par": None, "motif": None,
         "cree_le": "2026-12-19", "maj_le": "2026-12-19"}
    t.update(kw)
    return t


@pytest.fixture
def racine(racine_tmp):
    """Michel Dupin (sosa 4, acquis) avec sa tâche T0001 en cours, plus Marie-Cécile (sosa 5)."""
    etat = el.Etat(
        personnes={
            "P0004": personne("P0004", "Michel", "Dupin", "M", 4,
                              naissance={"date": "4 APR 1949", "lieu": "Châlons-sur-Marne", "preuves": []}),
            "P0005": personne("P0005", "Marie-Cécile Juliette Emma", "De Groote", "F", 5, branche="De Groote"),
        },
        preuves={},
        taches={"T0001": tache("T0001", "P0004", 2, "Dupin"),
                "T0002": tache("T0002", "P0005", 2, "De Groote")},
    )
    el.sauver(racine_tmp, etat)
    return racine_tmp


def preuve_r(ref="r1", niveau="A"):
    return {"ref": ref, "type_acte": "naissance", "date": "4 APR 1949", "lieu": "Châlons-sur-Marne",
            "depot": "AD Marne", "cote": "2 E 119/40", "vue": "34", "url": "https://archives.marne.fr/x",
            "extrait": "Michel, fils de Pierre Fernand Dupin et d'Albertine Yvonne Lefèvre",
            "personnes_citees": [{"nom": "Pierre Fernand Dupin", "role": "pere", "age": "30"}],
            "niveau": niveau, "consulte_le": "2026-12-19"}


def parent(prenoms, nom, sexe, existant=None):
    return {"nom": nom, "prenoms": prenoms, "sexe": sexe,
            "naissance": {"date": "ABT 1919", "lieu": "Reims", "preuves": ["r1"]},
            "deces": None, "metiers": ["cheminot"], "existant": existant}


def resultat(tid="T0001", pid="P0004", pere=True, mere=True, **kw):
    r = {"tache": tid, "statut": "trouve", "personne": pid,
         "parents": {"pere": parent("Pierre Fernand", "Dupin", "M") if pere else None,
                     "mere": parent("Albertine Yvonne", "Lefèvre", "F") if mere else None},
         "preuves": [preuve_r()], "filiation_preuves": ["r1"],
         "faits_enfant": {"naissance": {"date": "4 APR 1949", "lieu": "Châlons-sur-Marne", "preuves": ["r1"]}},
         "identification": "date et lieu de naissance identiques", "confiance": "forte",
         "essais": ["AD51 naissances 1949 : trouvé vue 34"], "debloquer_par": None,
         "besoin_outil": None, "apprentissages": [], "divergences": []}
    r.update(kw)
    return r


def ecrire(racine, tid, res=None, verdict=None):
    d = racine / "travail" / tid
    d.mkdir(parents=True, exist_ok=True)
    if res is not None:
        (d / "resultat.json").write_text(json.dumps(res, ensure_ascii=False), encoding="utf-8")
    if verdict is not None:
        (d / "verification.json").write_text(json.dumps(
            {"tache": tid, "verdict": verdict, "transcription_independante": "…", "notes": "ok",
             "modele": "opus"}, ensure_ascii=False), encoding="utf-8")


def octets_etat(racine):
    return {f.name: f.read_bytes() for f in sorted((racine / "etat").glob("*.json"))}


def test_confirme_cree_parents_et_taches(racine):
    ecrire(racine, "T0001", resultat(), "confirme")
    ig.integrer(racine, "T0001")
    e = el.charger(racine)
    assert len(e.personnes) == 4 and len(e.preuves) == 1 and len(e.taches) == 4
    michel = e.personnes["P0004"]
    pere, mere = e.personnes[michel["pere"]], e.personnes[michel["mere"]]
    assert (pere["sosa"], mere["sosa"]) == (8, 9)
    assert pere["generation"] == 3 and pere["statut"] == "prouve"
    assert (pere["branche"], mere["branche"]) == ("Dupin", "Lefèvre")
    assert michel["filiation_preuves"] == ["PR0001"]
    assert pere["naissance"]["preuves"] == ["PR0001"]
    pr = e.preuves["PR0001"]
    assert pr["verification"]["verdict"] == "confirme" and pr["tache"] == "T0001" and pr["confiance"] == "forte"
    assert e.taches["T0001"]["statut"] == "prouve"
    nouvelles = [t for t in e.taches.values() if t["id"] not in ("T0001", "T0002")]
    assert {t["personne"] for t in nouvelles} == {pere["id"], mere["id"]}
    assert all(t["statut"] == "a_faire" and t["generation"] == 3 for t in nouvelles)
    assert (racine / "arbre" / "arbre_verifie.ged").exists()


def test_mere_seule(racine):
    ecrire(racine, "T0001", resultat(pere=False), "confirme")
    ig.integrer(racine, "T0001")
    e = el.charger(racine)
    assert e.personnes["P0004"]["pere"] is None
    assert len(e.taches) == 3
    ged = (racine / "arbre" / "arbre_verifie.ged").read_text(encoding="utf-8")
    assert "1 WIFE @" in ged and "1 HUSB @" not in ged


def test_existant_implexe(racine):
    # Marie-Cécile (P0005) a pour mère une personne déjà dans l'arbre, P0099.
    e = el.charger(racine)
    e.personnes["P0099"] = personne("P0099", "Albertine Yvonne", "Lefèvre", "F", 9, statut="prouve",
                                    branche="Lefèvre")
    el.sauver(racine, e)
    res = resultat(tid="T0002", pid="P0005", pere=False)
    res["parents"]["mere"]["existant"] = "P0099"
    res["faits_enfant"] = {}
    ecrire(racine, "T0002", res, "confirme")
    ig.integrer(racine, "T0002")
    e = el.charger(racine)
    assert len(e.personnes) == 3
    assert len(e.taches) == 2
    assert e.personnes["P0005"]["mere"] == "P0099"


def test_double_integration_refusee(racine):
    ecrire(racine, "T0001", resultat(), "confirme")
    ig.integrer(racine, "T0001")
    avant = octets_etat(racine)
    with pytest.raises(ig.ErreurIntegration):
        ig.integrer(racine, "T0001")
    assert octets_etat(racine) == avant


@pytest.mark.parametrize("casse", [
    lambda r: r.pop("confiance"),
    lambda r: r.__setitem__("filiation_preuves", ["r9"]),
    lambda r: r["preuves"][0].__setitem__("niveau", "C"),
    lambda r: r["parents"]["pere"]["naissance"].__setitem__("preuves", ["r7"]),
    lambda r: r.__setitem__("personne", "P0005"),
    lambda r: r["preuves"][0].pop("url"),
])
def test_resultat_malforme_etat_intact(racine, casse):
    res = resultat()
    casse(res)
    ecrire(racine, "T0001", res, "confirme")
    avant = octets_etat(racine)
    with pytest.raises(ig.ErreurIntegration):
        ig.integrer(racine, "T0001")
    assert octets_etat(racine) == avant


def test_verification_malformee_refusee(racine):
    ecrire(racine, "T0001", resultat())
    (racine / "travail" / "T0001" / "verification.json").write_text('{"tache":"T0001","verdict":"peut-etre"}')
    avant = octets_etat(racine)
    with pytest.raises(ig.ErreurIntegration):
        ig.integrer(racine, "T0001")
    assert octets_etat(racine) == avant


def test_confirme_faible_bloque(racine):
    """« faible » n'entre jamais dans l'arbre : la tâche est bloquée (et non coincée en refus répétés)."""
    ecrire(racine, "T0001", resultat(confiance="faible"), "confirme")
    ig.integrer(racine, "T0001")
    e = el.charger(racine)
    assert e.taches["T0001"]["statut"] == "bloque" and e.taches["T0001"]["motif"] == "confiance_faible"
    assert len(e.personnes) == 2 and not e.preuves


def test_sans_verification_a_verifier(racine):
    ecrire(racine, "T0001", resultat())
    ig.integrer(racine, "T0001")
    e = el.charger(racine)
    assert e.taches["T0001"]["statut"] == "a_verifier"
    assert len(e.personnes) == 2


def test_infirme_puis_bloque(racine):
    ecrire(racine, "T0001", resultat(), "infirme")
    ig.integrer(racine, "T0001")
    t = el.charger(racine).taches["T0001"]
    assert t["statut"] == "conflit" and t["tentatives"] == 1
    # les fichiers sont archivés : une nouvelle recherche repart d'un dossier propre
    assert not (racine / "travail" / "T0001" / "verification.json").exists()
    assert (racine / "travail" / "T0001" / "essai-1" / "verification.json").exists()
    ecrire(racine, "T0001", resultat(), "incertain")
    ig.integrer(racine, "T0001")
    t = el.charger(racine).taches["T0001"]
    assert t["statut"] == "bloque" and t["motif"] == "conflit_persistant"
    assert len(el.charger(racine).personnes) == 2


def test_reference_a_corriger(racine):
    ecrire(racine, "T0001", resultat(), "reference_a_corriger")
    ig.integrer(racine, "T0001")
    t = el.charger(racine).taches["T0001"]
    assert t["statut"] == "a_faire" and t["motif"] == "reference_a_corriger"
    ecrire(racine, "T0001", resultat(), "reference_a_corriger")
    ig.integrer(racine, "T0001")
    t = el.charger(racine).taches["T0001"]
    assert t["statut"] == "bloque" and t["motif"] == "reference_a_corriger"


def test_bloque_note_debloquer(racine):
    res = {"tache": "T0001", "statut": "bloque", "personne": "P0004", "parents": {"pere": None, "mere": None},
           "preuves": [], "filiation_preuves": [], "faits_enfant": {}, "identification": "",
           "confiance": "faible", "essais": ["AD51 : registre 1949 non numérisé"],
           "debloquer_par": "compte FamilySearch", "besoin_outil": None, "apprentissages": [],
           "divergences": []}
    ecrire(racine, "T0001", res)
    ig.integrer(racine, "T0001")
    t = el.charger(racine).taches["T0001"]
    assert t["statut"] == "bloque" and t["debloquer_par"] == "compte FamilySearch"
    assert t["tentatives"] == 1
    assert any("non numérisé" in n for n in t["notes"])
    assert "compte FamilySearch" in (racine / "rapports" / "bloquees.md").read_text(encoding="utf-8")


def test_apprentissage_ajoute_a_fiche(racine):
    fiches = racine / ".claude" / "skills" / "genealogie" / "sources"
    fiches.mkdir(parents=True)
    (fiches / "ad51.md").write_text("# AD Marne\n\n## Pièges\n\nrien\n\n## Retours terrain\n", encoding="utf-8")
    res = resultat(apprentissages=[{"source": "ad51", "texte": "tables décennales en vue 2"},
                                   {"source": "matchid", "texte": "recherche par nom seul"}],
                   divergences=["MyHeritage donne Lefevre ; l'acte donne Lefèvre"])
    ecrire(racine, "T0001", res, "confirme")
    ig.integrer(racine, "T0001")
    ad51 = (fiches / "ad51.md").read_text(encoding="utf-8")
    assert "tables décennales en vue 2" in ad51 and "T0001" in ad51
    assert ad51.index("tables décennales") > ad51.index("## Retours terrain")
    assert "## Retours terrain" in (fiches / "matchid.md").read_text(encoding="utf-8")
    div = (racine / "rapports" / "divergences.md").read_text(encoding="utf-8")
    assert "T0001" in div and "P0004" in div and "Lefèvre" in div


def test_faits_enfant_ne_pas_ecraser(racine):
    """Une valeur déjà prouvée n'est pas écrasée par un autre acte (voir test_correctifs pour l'acte qui gagne)."""
    e = el.charger(racine)
    e.preuves["PR0050"] = {"id": "PR0050", "niveau": "A"}
    e.personnes["P0004"]["naissance"]["preuves"] = ["PR0050"]
    el.sauver(racine, e)
    res = resultat()
    res["faits_enfant"]["naissance"]["date"] = "5 APR 1949"
    ecrire(racine, "T0001", res, "confirme")
    ig.integrer(racine, "T0001")
    michel = el.charger(racine).personnes["P0004"]
    assert michel["naissance"]["date"] == "4 APR 1949"
    assert any("5 APR 1949" in n for n in michel["notes"])


def test_cli_refus_code_1(racine, capsys):
    assert ig.main(["--racine", str(racine), "T0001"]) == 1
    assert "resultat.json" in capsys.readouterr().err
