"""73. dal: indirgenmiş dizide tarama, motorun kendi yoluyla (gercek.lovell_ag._is) aynı adayları verir (Lovell dosyasında;
float32 yuvarlaması dışında). Veri yoksa atlanır. Bağlı: gercek.bl_cband, gercek.lovell_ag.
"""
import json
import os

import numpy as np
import pytest

from gercek import bl_cband as B

KOK = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
VERI = pytest.mark.skipif(not os.path.exists(os.path.join(KOK, "data", "lovell", "acik", "lovell_000.fil")), reason="ham Lovell verisi yok")


@VERI
def test_indirgenmis_tarama_motorla_ayni(tmp_path):
    from gercek.lovell_ag import _is
    from gercek.lovell_deney import dosyalar
    e = [x for x in dosyalar() if x["ad"] == "57636_41276_J0532+3305_000017.fil"][0]
    k = B.indirge(e["tam"], str(tmp_path / "ind"))
    g = json.load(open(os.path.join(k, "geo.json")))
    assert g["seyreltme"] == 3 and g["kanal_kat"] == 1
    for dunya in (None, 9):
        a = [(r["t_s"], round(r["dm"], 3)) for r in B.tara(k, dunya)]
        b = [(r["t_s"], round(r["dm"], 3)) for r in _is(("tara", e["tam"], e["ad"], dunya))["kayit"]]
        assert a == b, (dunya, a, b)
    sa = [r["snr"] for r in B.tara(k, None)]
    sb = [r["snr"] for r in _is(("tara", e["tam"], e["ad"], None))["kayit"]]
    assert len(sa) >= 2 and np.max(np.abs(np.array(sa) - np.array(sb))) < 1e-4


def _sahte_cikti(kok):
    """İki tarama, her biri 600 s; eşik dünyalarında puanlar, ileri veride parlak bir aday."""
    import json as j
    rng = np.random.default_rng(1)
    for no, _ in B.TARAMALAR[:2]:
        d = os.path.join(kok, no)
        os.makedirs(d)
        j.dump({"tsamp_s": 0.0007, "n_ornek": int(600 / 0.0007), "f_mhz": [8000.0, 4000.0]}, open(os.path.join(d, "geo.json"), "w"))
        for k in (-1,) + B.ESIK_DUNYA + B.DENETIM_DUNYA:
            n = 3
            a = [{"t_s": float(100 + 50 * i), "dm": 560.0, "w_s": 0.002, "snr": float(6 + rng.uniform(0, 4))} for i in range(n)]
            if k == -1:
                a.append({"t_s": 300.0, "dm": 565.0, "w_s": 0.002, "snr": 40.0})
            j.dump(a, open(os.path.join(d, f"aday_{k}.json"), "w"))
            np.save(os.path.join(d, f"X_{k}.npy"), np.zeros((len(a), 2, 64, 64), np.float16))


def test_esik_dondur_listesiz(tmp_path):
    _sahte_cikti(str(tmp_path))
    o = B.esik_dondur(str(tmp_path))
    assert set(o) >= {"S", "N", "K1", "K2", "sureler_s"} and o["n_aday"]["ileri"] == 8
    assert o["S"]["T_saat"] > 0 and o["S"]["esik"] > 6.0
    assert os.path.isfile(os.path.join(str(tmp_path), "esikler.json"))


def test_degerlendir_liste_sonda(tmp_path):
    """Değerlendirme: eşikler dondurulmuş esikler.json'dan; liste (MJD sütunlu CSV) yalnız burada okunur; taramaya düşen
    darbeler ±0.2 s (+ yarım genişlik) içinde S eşiği üstü ileri adayla eşleşir; A0 hizalama, B1, Y1, Y2."""
    import json as j
    _sahte_cikti(str(tmp_path))
    t0 = {"0011": 57991.40, "0012": 57991.41}
    for no, m in t0.items():
        g = j.load(open(os.path.join(tmp_path, no, "geo.json")))
        g["baslik"] = {"tstart": m}
        j.dump(g, open(os.path.join(tmp_path, no, "geo.json"), "w"))
    B.esik_dondur(str(tmp_path))
    liste = tmp_path / "liste.csv"
    liste.write_text("Burst,MJD,DM\nA,%.12f,565\nB,%.12f,565\nC,57991.9,565\n"
                     % (t0["0011"] + 300.05 / 86400, t0["0012"] + 450.0 / 86400), encoding="utf-8")
    o = B.degerlendir(str(tmp_path), str(liste))
    assert o["n_liste_taramada"] == 2 and o["n_liste_toplam"] == 3
    assert o["A0"]["karar"] == "TUTTU"                       # 2 darbenin 1'inde (≥ yarısı) yakın ileri aday var
    assert o["B1"]["bulunan"] == 1 and o["B1"]["karar"] == "TUTTU"
    assert {"Y1", "Y2"} <= set(o)


def test_degerlendir_mjd_sutunu_yoksa_durur(tmp_path):
    _sahte_cikti(str(tmp_path))
    B.esik_dondur(str(tmp_path))
    liste = tmp_path / "liste.csv"
    liste.write_text("Burst,Time\nA,12.0\n", encoding="utf-8")
    o = B.degerlendir(str(tmp_path), str(liste))
    assert o["A0"]["karar"] == "TUTMADI" and "B1" not in o
