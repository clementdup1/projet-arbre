import json

import etat_lib as el
import reference
from conftest import personne


def test_reference_sans_conclusion(racine_tmp, capsys):
    el.sauver(racine_tmp, el.Etat(personnes={"P0004": personne("P0004", "Michel", "Dupin", "M", 4)},
                                  taches={"T0001": {"id": "T0001", "personne": "P0004", "statut": "a_verifier"}}))
    d = racine_tmp / "travail" / "T0001"
    d.mkdir(parents=True)
    (d / "resultat.json").write_text(json.dumps({
        "tache": "T0001", "statut": "trouve", "personne": "P0004",
        "parents": {"pere": {"nom": "Dupin", "prenoms": "Pierre Fernand"}, "mere": None},
        "preuves": [{"ref": "r1", "type_acte": "naissance", "date": "4 APR 1949", "lieu": "Châlons",
                     "depot": "AD Marne", "cote": "2 E 119/40", "vue": "34", "url": "https://x/34",
                     "extrait": "fils de Pierre Fernand", "niveau": "A"},
                    {"ref": "r2", "type_acte": "deces", "date": "1990", "lieu": "Reims", "url": "https://y",
                     "extrait": "", "niveau": "B"}],
        "filiation_preuves": ["r1"], "identification": "…", "confiance": "forte"}), encoding="utf-8")
    ref = reference.reference(racine_tmp, "T0001")
    assert ref["personne"] == "Michel Dupin" and ref["niveau_max"] == "A"
    assert ref["actes"] == [{"type_acte": "naissance", "date": "4 APR 1949", "lieu": "Châlons",
                             "depot": "AD Marne", "cote": "2 E 119/40", "vue": "34",
                             "url": "https://x/34", "niveau": "A"}]
    reference.main(["--racine", str(racine_tmp), "T0001"])
    sortie = capsys.readouterr().out
    assert "Pierre Fernand" not in sortie and "fils de" not in sortie and "https://x/34" in sortie
