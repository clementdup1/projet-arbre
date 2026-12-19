import json
import sys
from pathlib import Path

import pytest

OUTILS = Path(__file__).resolve().parents[1]
RACINE_PROJET = OUTILS.parent
sys.path.insert(0, str(OUTILS))


def pytest_configure(config):
    config.addinivalue_line("markers", "reseau: test qui interroge un site distant")


@pytest.fixture
def racine_tmp(tmp_path):
    """Racine de projet vide avec un dossier etat/ contenant trois fichiers vides."""
    (tmp_path / "etat").mkdir()
    for nom in ("personnes", "preuves", "file_attente"):
        (tmp_path / "etat" / f"{nom}.json").write_text("{}", encoding="utf-8")
    return tmp_path
