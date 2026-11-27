"""Keşif stüdyosu (27. dal) testleri: veri türünü kanıtla tanıma (radyo .fil / iki-müon CSV / bilinmiyor), gök konumundan
kaynak eşleme ve katalog bulma, güvenli yol ve yükleme, parametre denetimi (kalibre dışı uyarısı), tarama akışının olay
sırası ve açıklama motorunun gerçek sayılarla bölüm üretmesi. Bağlı: arayuz.studyo, sentetik.sigproc.
"""
import io
import os

import numpy as np
import pytest

from arayuz import studyo

KATALOG_VAR = pytest.mark.skipif(
    not os.path.exists(os.path.join(os.path.dirname(__file__), "..", "data", "gercek", "katalog", "all_bursts_bary.csv")),
    reason="FRB 121102 kataloğu yok (data/ git dışında; indirme betikleriyle alınır)")


def _fil(yol, ra=53158.7, dec=330852.5, tstart=57645.40986111111, sure_s=10.0, darbe_t=None, dm=565.0):
    from sentetik.fizik import dm_gecikme_s
    from sentetik.sigproc import fil_yaz
    n_k, ts = 64, 8.192e-05
    n = int(sure_s / ts)
    fch1, foff = 1780.78125, -12.5
    rng = np.random.default_rng(1)
    x = rng.normal(100.0, 10.0, size=(n_k, n))
    if darbe_t is not None:
        f = fch1 + foff * np.arange(n_k)
        gec = dm_gecikme_s(dm, f, f[0])
        for c in range(53):
            b = int((darbe_t + gec[c]) / ts)
            x[c, b:b + 40] += 45.0
    u8 = np.clip(np.round(x), 0, 255).astype(np.uint8)
    u8[53:] = 0
    fil_yaz(str(yol), u8, {"source_name": "C0531+33", "nchans": n_k, "nbits": 8, "nifs": 1, "tsamp": ts, "fch1": fch1,
                           "foff": foff, "tstart": tstart, "src_raj": ra, "src_dej": dec, "machine_id": 9, "telescope_id": 6})
    return str(yol)


def _csv(yol, n=50):
    rng = np.random.default_rng(0)
    bas = "Run,Event,Type1,E1,px1 ,py1,pz1,pt1,eta1,phi1,Q1,Type2,E2,px2,py2,pz2,pt2,eta2,phi2,Q2,M\n"
    satir = []
    for i in range(n):
        v = rng.normal(0, 5, 6)
        satir.append(f"146436,{i},G,10,{v[0]},{v[1]},{v[2]},1,0,0,1,G,10,{v[3]},{v[4]},{v[5]},1,0,0,-1,3.1")
    open(yol, "w", encoding="ascii").write(bas + "\n".join(satir) + "\n")
    return str(yol)


# ---------------------------------------------------------------- veri tanıma


@KATALOG_VAR
def test_frb121102_fil_kanitla_taninir(tmp_path):
    t = studyo.veri_tani(_fil(tmp_path / "puppi_57645_x.fil"))
    assert t["tur"] == "radyo_fil" and "FRB 20121102A" in t["baslik"]
    assert t["meta"]["gun"] == "57645" and t["meta"]["n_kanal"] == 64
    assert t["meta"]["n_aktif"] == 53 and abs(t["meta"]["f_alt"] - (1780.78125 - 12.5 * 52)) < 1e-6   # boş kanallar sayılmaz
    assert any("position" in k["ad"].lower() for k in t["kanitlar"])          # karar kanıtla gerekçelenir
    assert t["katalog"] is not None and t["katalog"]["n"] > 0               # Aggarwal kataloğu bu gün için bulunur
    assert 0.5 <= t["guven"] <= 1.0


def test_bilinmeyen_konumdaki_fil_kaynak_tanimaz(tmp_path):
    t = studyo.veri_tani(_fil(tmp_path / "a.fil", ra=120000.0, dec=-450000.0))
    assert t["tur"] == "radyo_fil" and "not recognized" in t["baslik"]
    assert t["katalog"] is None
    assert t["ogrenen_uygun"] is False                                       # model bu kaynak için eğitilmedi


def test_dimuon_csv_taninir(tmp_path):
    t = studyo.veri_tani(_csv(tmp_path / "mu.csv"))
    assert t["tur"] == "parcacik_csv" and "muon" in t["baslik"].lower()
    assert t["katalog"]["ad"].startswith("PDG") and t["katalog"]["n"] >= 5


def test_bilinmeyen_dosya(tmp_path):
    p = tmp_path / "x.csv"
    p.write_text("a,b,c\n1,2,3\n", "utf-8")
    t = studyo.veri_tani(str(p))
    assert t["tur"] == "bilinmiyor" and t["guven"] == 0.0


# ---------------------------------------------------------------- güvenlik: yol ve yükleme


def test_yol_coz_disariya_cikamaz():
    with pytest.raises(ValueError):
        studyo.yol_coz("../../Windows/win.ini")
    with pytest.raises(ValueError):
        studyo.yol_coz("C:/Windows/win.ini")


def test_yukle_uzanti_ve_ad_guvenli(tmp_path, monkeypatch):
    monkeypatch.setattr(studyo, "YUKLEME_KOK", str(tmp_path))
    with pytest.raises(ValueError):
        studyo.yukle("kotu.exe", io.BytesIO(b"MZ"), 2)
    kimlik = studyo.yukle("../../kötü ad.csv", io.BytesIO(b"a,b\n1,2\n"), 8)
    yol = os.path.join(str(tmp_path), os.path.basename(kimlik))
    assert os.path.isfile(yol) and ".." not in os.path.basename(yol) and " " not in os.path.basename(yol)
    with pytest.raises(ValueError):
        studyo.yukle("b.csv", io.BytesIO(b"x" * 10), studyo.EN_BUYUK_BAYT + 1)


# ---------------------------------------------------------------- parametreler


def test_param_dogrula_sinirlar_ve_kalibrasyon_uyarisi():
    p = studyo.param_dogrula("radyo_fil", {"esik": "3", "dm_alt": "700", "dm_ust": "100", "adet": "999"})
    assert p["esik"] >= 4.0 and p["dm_alt"] < p["dm_ust"] and p["adet"] <= 60
    assert p["kalibre"] is False and any("threshold" in u for u in p["uyarilar"])
    v = studyo.param_dogrula("radyo_fil", {})
    assert v["kalibre"] is True and v["esik"] == 6.0 and (v["dm_alt"], v["dm_ust"]) == (450.0, 650.0)


# ---------------------------------------------------------------- tarama akışı


@KATALOG_VAR
def test_radyo_akisi_olay_sirasi_ve_katalog_eslemesi(tmp_path):
    yol = _fil(tmp_path / "puppi_57645_y.fil", darbe_t=4.0)
    olay = list(studyo.akis(yol, studyo.param_dogrula("radyo_fil", {"adet": "1", "puanla": "0"})))
    adlar = [o for o, _ in olay]
    assert adlar[0] == "tani" and adlar[1] == "katalog" and "asama" in adlar and adlar[-1] == "bitti"
    parca = [v for o, v in olay if o == "parca"]
    assert len(parca) == 1 and parca[0]["adaylar"]
    a = parca[0]["adaylar"][0]
    assert {"t_s", "dm", "snr", "katalog_eslesme", "anomali"} <= set(a)
    bitti = olay[-1][1]
    assert bitti["n_aday"] >= 1 and "n_anomali" in bitti and "n_katalog_eslesen" in bitti


def test_parcacik_akisi_kutle_pencereleri(tmp_path):
    yol = os.path.join(studyo.VERI, "parcacik", "indirilen", "MuRun2010B.csv")
    if not os.path.isfile(yol):
        pytest.skip("CMS verisi yok")
    olay = list(studyo.akis(yol, studyo.param_dogrula("parcacik_csv", {})))
    pencere = [v for o, v in olay if o == "parca"]
    assert len(pencere) >= 4 and olay[-1][0] == "bitti"
    tumsek = [a for p in pencere for a in p["adaylar"]]
    assert any(a.get("katalog_eslesme") == "J/psi" for a in tumsek)
    assert olay[-1][1]["korunum_hata"] < 1e-6


# ---------------------------------------------------------------- açıklama motoru


@KATALOG_VAR
def test_aciklama_radyo_bolumleri_gercek_sayilarla(tmp_path):
    yol = _fil(tmp_path / "puppi_57645_z.fil", darbe_t=4.0)
    olay = list(studyo.akis(yol, studyo.param_dogrula("radyo_fil", {"adet": "1", "puanla": "0"})))
    a = [v for o, v in olay if o == "parca"][0]["adaylar"][0]
    ac = studyo.aciklama(yol, a)
    adlar = [b["baslik"] for b in ac["bolumler"]]
    assert any("Detection" in b for b in adlar) and any("Dispersion" in b for b in adlar)
    tespit = next(b for b in ac["bolumler"] if "Detection" in b["baslik"])
    assert tespit["formul"] and any(d["ad"].startswith("S/N") for d in tespit["degerler"])
    dag = next(b for b in ac["bolumler"] if "Dispersion" in b["baslik"])
    gecikme = next(d for d in dag["degerler"] if "delay" in d["ad"].lower())
    assert "ms" in str(gecikme["deger"])
    assert ac["karar"]["metin"]                                              # tek cümlelik karar özeti
