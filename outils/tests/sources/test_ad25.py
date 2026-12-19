import pytest

from sources import ad25


@pytest.mark.reseau
def test_charquemont_naissances_1864():
    res = ad25.registres("Charquemont")
    n = [r for r in res if r["titre"] == "N 1833-1864"]
    assert n and n[0]["vues"] == 320
    assert "/ark:/25993/" in n[0]["visionneuse"]


@pytest.mark.reseau
def test_image_charquemont_1837(tmp_path):
    s = ad25.Session()
    ids = s.uuids("8c2b1fv0k6nj")
    assert len(ids) == 320
    assert ids[31] == "b7c3b5bc-3500-4052-90df-ad726d36daf0"  # média 32 : naissance du 23 février 1837
    out = tmp_path / "v32.jpg"
    url = s.image("8c2b1fv0k6nj", 32, str(out))
    assert url.endswith("/ark:/25993/8c2b1fv0k6nj/b7c3b5bc-3500-4052-90df-ad726d36daf0")
    assert out.read_bytes()[:3] == b"\xff\xd8\xff"
    assert out.stat().st_size > 100_000
