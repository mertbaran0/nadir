"""45. dal: tür profili — üst veri alanlarının veriyle denetlenmesi (doğrulanmış / belgelenmiş / çelişkili; bilinmeyen
tahmin edilmez). Bağlı: cekirdek.tur_profili, moduller.rf.denetim, moduller.parcacik.denetim."""
import numpy as np


def _rf(n_c=16, n_t=500, tsamp=1e-3):
    baslik = {"nchans": n_c, "tsamp": tsamp, "sure_s": n_t * tsamp, "fch1": 1500.0, "foff": -1.0,
              "frekanslar": [1500.0 - i for i in range(n_c)]}
    return baslik, np.random.default_rng(0).standard_normal((n_c, n_t))


def test_dogrula_durum_gecisleri():
    from cekirdek.tur_profili import dogrula
    from cekirdek.zarf import FieldStatus as F, MetaField
    meta = {"a": MetaField(1, F.DOCUMENTED, "x"), "b": MetaField(2, F.DOCUMENTED, "x"),
            "c": MetaField(3, F.DOCUMENTED, "x"), "d": MetaField(None, F.UNKNOWN, "yok")}
    m = dogrula(meta, {"a": (True, "tutar"), "b": (False, "tutmaz"), "c": (None, "denetlenemez"), "d": (True, "?")})
    assert m["a"].status is F.VERIFIED and m["b"].status is F.CONFLICTING and m["c"].status is F.DOCUMENTED
    assert m["d"].status is F.UNKNOWN                                           # bilinmeyen doğrulanmaz
    assert "tutmaz" in m["b"].source
    m2 = dogrula({}, {"M": (True, "hesap tutar"), "Q": (None, "?")})
    assert m2["M"].status is F.VERIFIED and "Q" not in m2                       # zarfta olmayan, veride denetlenen


def test_rf_denetimleri_temiz_ve_bozuk():
    from moduller.rf.denetim import rf_denetimleri
    b, x = _rf()
    r = rf_denetimleri(b, x)
    assert all(v[0] is not False for v in r.values()) and r["nchans"][0] and r["tsamp"][0] and r["sure_s"][0]
    assert r["frekanslar"][0]
    b2 = dict(b, nchans=17)
    assert rf_denetimleri(b2, x)["nchans"][0] is False
    b3 = dict(b, tsamp=2e-3)
    r3 = rf_denetimleri(b3, x)
    assert r3["tsamp"][0] is False and r3["sure_s"][0] is False
    b4 = dict(b, frekanslar=b["frekanslar"][::-1])
    assert rf_denetimleri(b4, x)["frekanslar"][0] is False
    b5 = {k: v for k, v in b.items() if k not in ("sure_s", "frekanslar")}
    r5 = rf_denetimleri(b5, x)
    assert r5["tsamp"][0] is None and "frekanslar" not in r5                  # denetlenemez: belgelenmiş kalır
    u8 = np.random.default_rng(1).integers(0, 256, (16, 500)).astype(np.uint8)
    assert rf_denetimleri(dict(b5, nbits=8), u8)["nbits"][0] is True


def _cms(n=500, tohum=0):
    rng = np.random.default_rng(tohum)
    d = {}
    for k in ("1", "2"):
        p = rng.normal(0, 10, (n, 3))
        d["px" + k], d["py" + k], d["pz" + k] = p.T
        d["E" + k] = np.sqrt((p ** 2).sum(1) + 0.10566 ** 2)
        d["Q" + k] = rng.choice([-1, 1], n)
    from moduller.parcacik.tumsek import kutle
    d["M"] = kutle(d["E1"], d["px1"], d["py1"], d["pz1"], d["E2"], d["px2"], d["py2"], d["pz2"])
    return d


def test_parcacik_denetimleri():
    from moduller.parcacik.denetim import parcacik_denetimleri
    d = _cms()
    r = parcacik_denetimleri(d)
    assert r["M"][0] and r["Q"][0] and r["E"][0]
    assert parcacik_denetimleri(dict(d, M=d["M"] * 1.05))["M"][0] is False
    assert parcacik_denetimleri(dict(d, Q1=np.zeros_like(d["Q1"])))["Q"][0] is False
    assert parcacik_denetimleri(dict(d, E1=0.9 * np.sqrt(d["px1"] ** 2 + d["py1"] ** 2 + d["pz1"] ** 2)))["E"][0] is False


def test_profil_bilinmeyen_tahmin_edilmez(tmp_path):
    from cekirdek.tur_profili import profil
    from moduller.parcacik.modul import ParcacikModulu
    from moduller.rf.modul import RFModule as RFModul
    from cekirdek.kayit_defteri import Registry as KayitDefteri
    kd = KayitDefteri()
    kd.register(RFModul())
    kd.register(ParcacikModulu())
    y = tmp_path / "rastgele.npy"
    np.save(y, np.zeros((2, 2, 2)))
    p = profil(kd, str(y))
    assert p["tur"] == "bilinmiyor" and p["modul"] is None and p["alanlar"] == {}


def test_kanal_periyodu_katlama():
    from moduller.rf.denetim import kanal_periyodu
    rng = np.random.default_rng(3)
    bant = rng.uniform(80, 170, 64)
    u8 = np.clip(np.round(bant[:, None] + 8 * rng.standard_normal((64, 4000))), 0, 255)
    assert kanal_periyodu(u8.T, 64)[0] is True
    assert kanal_periyodu(u8.T, 63)[0] is False                                 # yanlış başlık: n−1'de yapı bulanır
    duz = np.round(128 + 8 * rng.standard_normal((64, 4000)))
    assert kanal_periyodu(duz.T, 64)[0] is None                                 # düz bant: denetlenemez
