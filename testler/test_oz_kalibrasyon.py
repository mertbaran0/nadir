"""41. dal Görev 4: öz kalibrasyon bağdaştırıcısı. Arecibo aileleri önbellekteki taramalardan kurulur (yoksa atlanır); alet
bölgesi kimlik penceresi ve yan bantlar dışıdır; sentetik temiz veride sistem gereksiz alarm vermez; bozuk (sızdıran) aile
silinir. Bağlı: gercek.oz_kalibrasyon, cekirdek.kalibrasyon_denetci.
"""
import os

import numpy as np
import pytest

KOK = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ONBELLEK = os.path.join(KOK, "data", "gercek", "tarama", "57644_svd_prizma_d21.csv")


def test_alet_bolgesi():
    from gercek.oz_kalibrasyon import alet_bolgesinde
    assert alet_bolgesinde(452.0, 6.3)
    assert not alet_bolgesinde(565.0, 6.3)          # kimlik penceresi
    assert not alet_bolgesinde(500.0, 6.3)          # yan bant
    assert not alet_bolgesinde(452.0, 7.5)          # S/N bandı dışı


@pytest.mark.skipif(not os.path.isfile(ONBELLEK), reason="Arecibo tarama önbelleği yok")
def test_aileler_arecibo_sema():
    from gercek.oz_kalibrasyon import aileler_arecibo
    aileler = {a.ad: a for a in aileler_arecibo()}
    assert set(aileler) == {"C", "R"}
    c, r = aileler["C"], aileler["R"]
    assert c.esik_saat > 0 and c.denetim_saat > 0 and r.esik_saat > 0 and r.denetim_puan is None
    assert c.denetim_saat < c.esik_saat                     # 4 denetim dünyası, 12 eşik dünyası
    assert c.alet_gercek is not None and c.alet_dunya is not None


def test_s3_sentetik_kucuk():
    from gercek.oz_kalibrasyon import s3_sentetik
    s = s3_sentetik(n_parca=2, n_dunya=(2, 2), n_ekleme=6)
    assert s["sertifika"]["durum"] in ("gecerli", "aralikli", "yok")
    assert set(s["sertifika"]["aileler"]) == {"C", "R"}


def test_bozuk_aile_silinir_sentetik():
    from cekirdek.kalibrasyon_denetci import denetle
    from gercek.oz_kalibrasyon import bozuk_aile
    s = denetle([bozuk_aile(sizinti=(15, 40))])
    assert s["aileler"]["TD"]["silindi"] and s["durum"] == "yok"


def test_s2_lovell_sentetik_dosyalarla(tmp_path, monkeypatch):
    """Küçük sahte resim/puan dosyalarıyla aileler_lovell ve s2 kapısı uçtan uca çalışır."""
    import gercek.oz_kalibrasyon as OK
    rng = np.random.default_rng(3)
    satir = []
    for d in [-1, -2] + list(range(9, 17)) + [21, 22, 23, 24] + list(range(25, 33)):
        for _ in range(20):
            satir.append(("f0", d, "aday", float(rng.uniform(5, 55)), float(rng.uniform(6, 9)), 470.0))
    V = {"dosya": np.array([s[0] for s in satir]), "dunya": np.array([s[1] for s in satir]),
         "rol": np.array(["x"] * len(satir)), "kaynak": np.array([s[2] for s in satir]),
         "t_s": np.array([s[3] for s in satir]), "snr": np.array([s[4] for s in satir]), "dm": np.array([s[5] for s in satir])}
    np.savez(tmp_path / "r.npz", **V)
    np.savez(tmp_path / "p.npz", pA=rng.uniform(size=len(satir)), n=len(satir))

    class _F:
        def __init__(self, yol):
            self.sure_s = 60.0
    monkeypatch.setattr("gercek.lovell_deney.dosyalar", lambda: [{"ad": "f0", "tam": "x"}])
    monkeypatch.setattr("moduller.rf.okuyucu.FilDosyasi", _F)
    aileler, ek = OK.aileler_lovell(str(tmp_path / "r.npz"), str(tmp_path / "p.npz"))
    assert {a.ad for a in aileler} == {"C", "R"} and ek["s2_puan"].size == 160
    assert abs(ek["s2_saat"] - 8 * 60 / 3600) < 1e-12
