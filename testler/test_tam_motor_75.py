"""75a (bütün motor sınavı) testleri, koddan önce (ön kayıt docs/superpowers/specs/2026-12-09-tam-motor-75-onkayit.md):
sentetik parçada korunum, "on" grubu tablosunun sınama darbelerini içermemesi, eşik kuralının 72. dalla aynı olması,
yalnız tanının H1 dediği adayların yarışması ve eşleşme kuralı. Bağlı: gercek.tam_motor_75, gercek.standart_72.
"""
import os

import numpy as np
import pytest

from testler.rf.test_parca_cekirdek import sentetik_parca

KOK = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TANI_SONUC = os.path.join(KOK, "data", "lovell", "tani", "sonuc.json")


def _sahte_tablo():
    """Her test için iki sonuçlu, H1'i kimlik = evet ile ayıran küçük bir tablo (tablo biçimi araclar.tani_tablosu ile)."""
    from araclar.tani_tablosu import tablo
    g = [{"grup": "G", "testler": {"kimlik": "evet", "sinir": "hayir", "dm0": "hayir", "tek_kanal": "hayir"}}] * 20
    s = [{"grup": "S", "testler": {"kimlik": "hayir", "sinir": "hayir", "dm0": "hayir", "tek_kanal": "hayir"}}] * 20
    return tablo(g + s)["L"]


def test_sentetik_parcada_korunum_ve_tani():
    from gercek.tam_motor_75 import parca_E
    z, m, geo = sentetik_parca()
    r = parca_E(z, m, geo, _sahte_tablo())
    assert r["korunum"] < 1e-9
    assert len(r["adaylar"]) >= 2
    for a in r["adaylar"]:
        assert a["karar"] in ("H1", "H2", "H3", "H4", "BILINMIYOR")
        assert a["X"].shape == (2, 64, 64)
        assert 0.0 <= a["bilinmiyor"] <= 1.0
    # iki gömülü darbe (DM 520 ve 600, kimlik penceresi 540–600 dışı/içi) adaylar arasında
    dms = sorted(round(a["dm"]) for a in r["adaylar"] if a["snr"] > 10)
    assert any(abs(d - 520) <= 10 for d in dms) and any(abs(d - 600) <= 10 for d in dms)


def test_tablo_cekirdege_yerel_adla_yuklenir():
    from gercek.tam_motor_75 import TABLO_ADI, tablo_yukle
    from moduller.rf import tani
    L = _sahte_tablo()
    tablo_yukle(L)
    assert tani.tablo(TABLO_ADI) is L


@pytest.mark.skipif(not os.path.isfile(TANI_SONUC), reason="37. dal kayıtları yok")
def test_on_tablosu_sinama_darbelerini_icermez():
    import json
    from gercek.lovell_deney import bolustur, dosyalar
    from gercek.tam_motor_75 import on_satirlari, on_tablosu
    et = json.load(open(TANI_SONUC, encoding="utf-8"))["satirlar"]
    _, sin = bolustur(dosyalar())
    sin_ad = {e["ad"] for e in sin}
    on = on_satirlari(et)
    assert on and all(r["grup"] == "on" for r in on)
    assert not ({r["dosya"] for r in on} & sin_ad)
    # 37. dal çapraz doğrulamasında sınama grubu için kullanılan tabloyla aynı
    from gercek.lovell_tani import tablo_kur
    assert on_tablosu(et) == tablo_kur([r for r in et if r["grup"] != "sinama"])["L"]


def _satir(dosya, rol, t, snr, karar="H1", pN=0.5):
    return {"dosya": dosya, "rol": rol, "t_s": t, "dm": 570.0, "snr": snr, "pN": pN, "karar": karar}


def test_yalniz_H1_yarisir_puan_snr():
    from gercek.tam_motor_75 import kol_satirlari
    s = [_satir("a", "T", 1.0, 9.0), _satir("a", "T", 2.0, 30.0, "H2"), _satir("a", "ileri", 3.0, 7.0, "BILINMIYOR")]
    E = kol_satirlari(s, "snr")
    assert [r["puan"] for r in E] == [9.0]
    EN = kol_satirlari(s, "pN")
    assert [r["puan"] for r in EN] == [0.5]


def test_esik_kurali_72_ile_ayni():
    from gercek.standart_72 import yontem
    from gercek.tam_motor_75 import degerlendir_kol, kol_satirlari
    rng = np.random.default_rng(3)
    sureler = {"a": 3600.0, "b": 1800.0}
    ar = {"a": [(100.0, 104.0)], "b": []}
    s = [_satir(f, r, float(rng.uniform(0, sureler[f])), float(rng.uniform(6, 12)),
                "H1" if rng.uniform() < 0.7 else "H4") for f in "ab" for r in ("T", "C") for _ in range(40)]
    liste = [{"dosya": "a", "t_s": 500.0}, {"dosya": "b", "t_s": 900.0}]
    s += [_satir("a", "ileri", 500.02, 50.0), _satir("b", "ileri", 900.0, 50.0, "H2")]
    rows = kol_satirlari(s, "snr")
    a, b = degerlendir_kol(rows, liste, sureler, ar), yontem(rows, liste, sureler, ar)
    assert a["esik"] == b["esik"] and a["T_ustu"] == b["T_ustu"] and a["C_ustu"] == b["C_ustu"]
    assert a["_bul"].tolist() == [True, False]          # b'deki darbe tanıda H2: yarışmaz, bulunmaz


def test_eslesme_penceresi():
    from gercek.tam_motor_75 import degerlendir_kol, kol_satirlari
    sureler = {"a": 3600.0}
    ar = {"a": []}
    liste = [{"dosya": "a", "t_s": 1000.0}]
    for dt, bek in ((0.05, True), (0.06, False)):
        rows = kol_satirlari([_satir("a", "ileri", 1000.0 + dt, 40.0)], "snr")
        assert degerlendir_kol(rows, liste, sureler, ar)["_bul"].tolist() == [bek]


def test_G2_yonu_EN_cok_bulur():
    from gercek.tam_motor_75 import g2
    n = np.array([1, 1, 0, 0, 0, 0, 0, 0], bool)
    en = np.array([1, 1, 1, 1, 1, 1, 1, 0], bool)
    r = g2(n, en)
    assert r["yalniz_EN"] == 5 and r["yalniz_N"] == 0
    assert r["P"] == pytest.approx(1 / 32) and r["karar"] == "TUTTU"
    assert g2(en, n)["karar"] == "TUTMADI"
