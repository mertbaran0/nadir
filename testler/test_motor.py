"""Deney motoru (31. dal; kullanıcının arayüz yönergesi) arka uç testleri: katalog kaydı ve uygunluk, CSV katalog ekleme,
elle tür seçimi (yanlış modül reddedilir), koşu klasörü + bulgu görüntüleri + ZIP, canlı akışta hız ölçüleri ve katalog
eşleşmesi, anomaliler için ek testler (DM eğrisi, alt bant, sıfır dünya). Bağlı: arayuz.motor.
"""
import io
import json
import os
import zipfile

import numpy as np
import pytest

from arayuz import motor
from testler.test_studyo import _csv, _fil

KATALOG_VAR = pytest.mark.skipif(
    not os.path.exists(os.path.join(os.path.dirname(__file__), "..", "data", "gercek", "katalog", "all_bursts_bary.csv")),
    reason="FRB 121102 kataloğu yok (data/ git dışında; indirme betikleriyle alınır)")


@pytest.fixture
def kok(tmp_path, monkeypatch):
    monkeypatch.setattr(motor, "KOSU_KOK", str(tmp_path / "kosular"))
    monkeypatch.setattr(motor, "KATALOG_KOK", str(tmp_path / "kataloglar"))
    return tmp_path


@KATALOG_VAR
def test_katalog_uygunlugu_frb_ve_parcacik(tmp_path, kok):
    t = motor.tani(_fil(tmp_path / "puppi_57645_a.fil"))
    k = {x["id"]: x for x in motor.kataloglar(t)}
    assert k["aggarwal2021"]["uygun"] and k["aggarwal2021"]["n"] > 0
    assert k["yok"]["uygun"] and not k["pdg"]["uygun"]
    p = motor.tani(_csv(tmp_path / "m.csv"))
    kp = {x["id"]: x for x in motor.kataloglar(p)}
    assert kp["pdg"]["uygun"] and not kp["aggarwal2021"]["uygun"]


def test_csv_katalog_eklenir(tmp_path, kok):
    os.makedirs(motor.KATALOG_KOK)
    with open(os.path.join(motor.KATALOG_KOK, "benim.csv"), "w", encoding="utf-8") as f:
        f.write("kimlik,t_s,dm,snr\nX1,4.0,565,12\nX2,7.5,560,8\n")
    with open(os.path.join(motor.KATALOG_KOK, "benim.json"), "w", encoding="utf-8") as f:
        json.dump({"ad": "Benim kataloğum", "modul": "radyo_fil"}, f)
    t = motor.tani(_fil(tmp_path / "x.fil", ra=120000.0, dec=-450000.0))
    k = {x["id"]: x for x in motor.kataloglar(t)}
    assert k["csv:benim"]["uygun"] and k["csv:benim"]["n"] == 2 and k["csv:benim"]["ad"] == "Benim kataloğum"
    d = motor.darbeler("csv:benim", t, "")
    assert [x["kimlik"] for x in d] == ["X1", "X2"] and d[0]["t_s"] == 4.0


@KATALOG_VAR
def test_elle_tur_secimi(tmp_path, kok):
    fil = _fil(tmp_path / "y.fil")
    assert motor.tani(fil, zorla="radyo_fil")["elle"] is True
    with pytest.raises(ValueError):
        motor.tani(fil, zorla="parcacik_csv")                # .fil iki-müon CSV'si olarak okunamaz
    with pytest.raises(ValueError):
        motor.tani(_csv(tmp_path / "z.csv"), zorla="radyo_fil")


@KATALOG_VAR
def test_kosu_akisi_metrik_eslesme_goruntu_zip(tmp_path, kok):
    yol = _fil(tmp_path / "puppi_57645_k.fil", darbe_t=4.0, sure_s=10.0)
    p = motor.param("radyo_fil", {"adet": "1", "puanla": "0", "esik": "6"})
    olay = list(motor.akis(yol, "radyo_fil", "csv:yok-yok", p, kosu="k1", katalog=[{"kimlik": "B1", "t_s": 4.0, "dm": 565}]))
    adlar = [o for o, _ in olay]
    assert adlar[0] == "basla" and "metrik" in adlar and adlar[-1] == "bitti"
    m = [v for o, v in olay if o == "metrik"][-1]
    assert 0 < m["yuzde"] <= 100 and m["hiz_x"] > 0 and m["mb_s"] > 0
    es = [v for o, v in olay if o == "eslesme"]
    assert es and es[0]["katalog"]["kimlik"] == "B1"
    bitti = olay[-1][1]
    klasor = os.path.join(motor.KOSU_KOK, "k1", "bulgular")
    png = [f for f in os.listdir(klasor) if f.endswith(".png")]
    assert len(png) == bitti["n_bulgu"] >= 1 and all(f.startswith(("katalog_", "anomali_", "aday_", "bilinmiyor_", "yanlis_")) for f in png)
    z = zipfile.ZipFile(io.BytesIO(motor.zip_kosu("k1")))
    assert any(n.endswith(".png") for n in z.namelist()) and "kosu.json" in z.namelist()
    with pytest.raises(ValueError):
        motor.zip_kosu("../disari")


def test_ek_testler_dm_egrisi_alt_bant_sifir_dunya(tmp_path, kok):
    yol = _fil(tmp_path / "puppi_57645_e.fil", darbe_t=4.0, sure_s=10.0)
    a = {"t_s": 4.0, "dm": 565.0, "w_ms": 3.0, "snr": 20.0}
    d = motor.ek_test(yol, "radyo_fil", a, "dm_egrisi")
    assert abs(d["tepe_dm"] - 565.0) < 15 and len(d["dm"]) == len(d["snr"])
    b = motor.ek_test(yol, "radyo_fil", a, "alt_bant")
    assert len(b["snr"]) == 4 and sum(s > 3 for s in b["snr"]) >= 3       # geniş bantlı darbe
    s = motor.ek_test(yol, "radyo_fil", a, "sifir_dunya")
    assert s["gercek_snr"] > 2 * max(s["dunya_snr"])                         # dağılmış darbe sıfır dünyada toplanamaz
    with pytest.raises(ValueError):
        motor.ek_test(yol, "radyo_fil", a, "bilinmeyen_test")
