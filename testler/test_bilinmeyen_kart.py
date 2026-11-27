"""Bulgu kartı: bilinmeyen dedektörü (PCA normal sözlük, sıfır dünya kalibrasyonu) ve tanının dışlama raporu."""
import numpy as np


def _pencereler(n, tohum, sekil=(3, 8, 8)):
    r = np.random.default_rng(tohum)
    return r.normal(size=(n,) + sekil).astype(np.float32)


def test_egit_kaydet_yukle_ayni_puan(tmp_path):
    from moduller.rf.bilinmeyen_kart import egit, puanla, yukle
    XA, XB = _pencereler(300, 0), _pencereler(300, 1)
    yol = str(tmp_path / "m.npz")
    egit({"X": (XA, XB)}, saat=1.0, yol=yol, pencere=4)
    M = yukle(yol)
    Xt = _pencereler(5, 2)
    a = puanla(M, {"X": Xt})
    b = puanla(yukle(yol), {"X": Xt})
    assert np.allclose(a["p"], b["p"]) and a["p"].shape == (5,)


def test_ayni_dagilimda_kalibre_ve_yabanci_dusuk_p(tmp_path):
    from moduller.rf.bilinmeyen_kart import egit, puanla, yukle
    yol = str(tmp_path / "m.npz")
    egit({"X": (_pencereler(600, 3), _pencereler(600, 4))}, saat=1.0, yol=yol, pencere=4)
    M = yukle(yol)
    p = puanla(M, {"X": _pencereler(600, 5)})["p"]
    assert 0.02 <= np.mean(p < 0.05) <= 0.09
    yab = _pencereler(20, 6)
    yab[:, :, 3:5, 3:5] += 6.0                         # normal sözlükte olmayan parlak yama
    assert np.mean(puanla(M, {"X": yab})["p"] < 0.01) >= 0.9


def test_iki_temsil_tutucu_birlesim(tmp_path):
    from moduller.rf.bilinmeyen_kart import egit, puanla, yukle
    yol = str(tmp_path / "m.npz")
    egit({"X": (_pencereler(300, 7), _pencereler(300, 8)), "Y": (_pencereler(300, 9), _pencereler(300, 10))},
         saat=1.0, yol=yol, pencere=4)
    o = puanla(yukle(yol), {"X": _pencereler(4, 11), "Y": _pencereler(4, 12)})
    assert np.allclose(o["p"], np.minimum(1.0, 2 * np.minimum(o["p_X"], o["p_Y"])))


def test_dislama_raporu():
    from moduller.rf.tani import dislama_raporu, tani
    r = tani({"sinir": False, "dm0_orani": 0.9, "en_parlak_kanal_payi": 0.05, "dm": 565.0}, kimlik=(540, 600))
    rap = dislama_raporu(r)
    assert isinstance(rap, list) and rap
    assert all({"hipotez", "neden"} <= set(x) for x in rap)
    assert any("dm0" in x["neden"] for x in rap)


def test_kart_ekle_en_guclu_adaylara(tmp_path):
    from moduller.rf.bilinmeyen_kart import egit, bilinmeyen_kart_ekle
    yol = str(tmp_path / "m.npz")
    egit({"X": (_pencereler(300, 13), _pencereler(300, 14)), "Y": (_pencereler(300, 15), _pencereler(300, 16))},
         saat=2.0, yol=yol, pencere=4)
    adaylar = [{"t_s": float(t), "snr": 10.0 - t} for t in range(5)]
    cagri = []

    def pencere_fn(t_s):
        cagri.append(t_s)
        r = np.random.default_rng(int(t_s))
        return {"X": r.normal(size=(1, 3, 8, 8)), "Y": r.normal(size=(1, 3, 8, 8))}
    bilinmeyen_kart_ekle(adaylar, model_yolu=yol, pencere_fn=pencere_fn, n=3, alet="deneme")
    assert cagri == [0.0, 1.0, 2.0]
    assert all("bilinmeyen" in a for a in adaylar[:3]) and all("bilinmeyen" not in a for a in adaylar[3:])
    b = adaylar[0]["bilinmeyen"]
    assert {"p", "far_saatte", "olagan_disi", "model"} <= set(b) and 0 < b["p"] <= 1
