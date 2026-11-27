"""37. dal testleri (sentetik satırlarla): Lovell G/S satırlarından tablo (21. dal kuralı), çapraz doğrulanmış T1/T2 ve dm0
emniyet supabı. Bağlı: gercek.lovell_tani, moduller.rf.tani.
"""
import numpy as np


def _satirlar():
    rng = np.random.default_rng(0)
    out = []
    for grup in ("on", "sinama"):
        for _ in range(15):     # G: kimlikte, dm0 hayır, tek kanal hayır
            out.append({"grup": grup, "kume": "G", "testler": {"kimlik": "evet", "sinir": "hayir", "dm0": "hayir", "tek_kanal": "hayir"}})
        for _ in range(60):     # S: DM'si rastgele, dm0 çoğu evet
            out.append({"grup": grup, "kume": "S", "testler": {"kimlik": "evet" if rng.random() < 0.3 else "hayir", "sinir": "hayir",
                                                               "dm0": "evet" if rng.random() < 0.7 else "hayir", "tek_kanal": "hayir"}})
    return out


def test_tani_ozel_tabloyla():
    from gercek.lovell_tani import tablo_kur
    from moduller.rf.tani import tani
    L = tablo_kur([r for r in _satirlar() if r["grup"] == "on"])["L"]
    r = tani({"dm": 565.0, "dm0_orani": 0.1, "en_parlak_kanal_payi": 0.01, "sinir": False}, (540.0, 600.0), L=L)
    assert r["karar"] == "H1"


def test_capraz_olcutler_ve_supap():
    from gercek.lovell_tani import degerlendir
    k = degerlendir(_satirlar())
    assert k["T1"]["pay"] >= 0.8 and k["T1"]["karar"] == "TUTTU"
    assert k["T2"]["pay"] <= 0.2 and k["T2"]["karar"] == "TUTTU"
    assert k["supap"]["fark"] >= 0.1 and k["supap"]["karar"] == "a kalir"
    assert k["T1"]["n"] == 30 and k["T2"]["n"] == 120


def test_supap_kor_dm0():
    from gercek.lovell_tani import degerlendir
    s = _satirlar()
    for r in s:
        r["testler"]["dm0"] = "evet"            # dm0 her yerde evet: ayırt edici değil
    assert degerlendir(s)["supap"]["karar"] == "b gerekli"
