"""44. dal: fikir motoru — şablon ayrıştırıcıları (T1–T4), motor kapısı (korunum + boş dünya sınavı), kural motoru,
dışa aktar / içe al. Bağlı: moduller.rf.sablonlar, cekirdek.fikir, gercek.fikir_motoru."""
import json

import numpy as np
import pytest


def _bolge(tur=None, snr=40.0, tohum=1):
    from gercek.kalinti_muayene import ekle, sentetik_arka_plan, sentetik_geo
    geo = sentetik_geo()
    x, m = sentetik_arka_plan(1.5, tohum, geo)
    if tur:
        x = ekle(x, m, geo, tur, snr, x.shape[1] // 2, tohum + 1)
    return x, m, geo


def test_t1_isaret_ve_korunum():
    from moduller.rf.sablonlar import uydur
    for tur, isaret in (("bilinen", 1), ("ters", -1)):
        x, m, geo = _bolge(tur)
        u = uydur("T1", x, m, geo)
        assert np.sign(u["param"]["a"]) == isaret
        assert np.max(np.abs(x - (u["bilesen"] + u["kalan"]))) <= 1e-9
        assert u["kazanc"] > 200


def test_t2_dogrusal_kayma_isareti():
    from moduller.rf.sablonlar import uydur
    x, m, geo = _bolge("ton")
    u = uydur("T2", x, m, geo)
    assert u["param"]["b"] > 0 and u["kazanc"] > 100


def test_t3_dizi_periyodu():
    from moduller.rf.sablonlar import uydur
    x, m, geo = _bolge("dizi", snr=60.0, tohum=3)
    u = uydur("T3", x, m, geo)
    rng = np.random.default_rng(4)          # bilinmeyen_tur.desen ile aynı tohumdan periyot
    per = float(rng.uniform(0.03, 0.08))
    assert abs(u["param"]["P"] - per) <= 0.002


def test_yok_edici_aile_ve_sinanamaz():
    from moduller.rf.sablonlar import yok_edici
    assert yok_edici("T1", {"a": 300.0}) == "C"
    assert yok_edici("T1", {"a": 0.0}) is None
    assert yok_edici("T4", {}) is None
    assert yok_edici("T2", {"b": 0.1}) == "C" and yok_edici("T3", {"P": 0.05}) == "C"


def test_kapi_sifirda_reddeder_darbede_kabul_eder():
    from cekirdek.fikir import Fikir
    from gercek.fikir_motoru import kapi
    x, m, geo = _bolge(None, tohum=5)
    k0 = kapi(Fikir("T1", {}, "sifir", "test"), x, m, geo, n_bos=20, tohum=1, k=1)
    assert not k0["kabul"]
    x, m, geo = _bolge("bilinen", snr=40.0, tohum=6)
    k1 = kapi(Fikir("T1", {}, "darbe", "test"), x, m, geo, n_bos=20, tohum=1, k=1)
    assert k1["kabul"] and k1["p"] <= 1 / 21 + 1e-12 and k1["korunum"] <= 1e-9
    x, m, geo = _bolge("anlik_genis", tohum=7)
    k2 = kapi(Fikir("T1", {"a": 0.0}, "anlik", "test"), x, m, geo, n_bos=20, tohum=1, k=1)
    assert not k2["kabul"] and k2["durum"] == "sinanamaz"


def test_kural_motoru_oncelikleri():
    from moduller.rf.sablonlar import kural_motoru
    f = kural_motoru({"periyodik": "var", "dm_isareti": "pozitif", "yayilim": "genis", "sure": "anlik",
                      "desen": "kkkb"}, butce=2)
    assert [x.sablon for x in f] == ["T3", "T1"] and f[1].param == {"isaret": 1}
    f = kural_motoru({"periyodik": "yok", "dm_isareti": "negatif", "yayilim": "genis", "sure": "anlik",
                      "desen": "bkkk"}, butce=2)
    assert f[0].sablon == "T1" and f[0].param == {"isaret": -1} and f[1].sablon == "T2"
    f = kural_motoru({"periyodik": "yok", "dm_isareti": "sifir", "yayilim": "dar", "sure": "surekli",
                      "desen": "kkkk"}, butce=2)
    assert f[0].sablon == "T4"


def test_disa_aktar_ice_al(tmp_path):
    from cekirdek.fikir import disa_aktar, ice_al
    from moduller.rf.sablonlar import SABLON_TANIM
    yol = tmp_path / "istek.json"
    disa_aktar([{"bolge": 1, "bulgular": {"dm_isareti": "negatif"}}], yol, SABLON_TANIM)
    d = json.loads(yol.read_text(encoding="utf-8"))
    assert "sablonlar" in d and "T1" in d["sablonlar"] and d["bolgeler"][0]["bolge"] == 1
    cevap = tmp_path / "cevap.json"
    cevap.write_text(json.dumps([{"bolge": 1, "sablon": "T1", "param": {"isaret": -1}, "ongoru": "ters supurme",
                                  "kaynak": "sahte_model"},
                                 {"bolge": 1, "sablon": "T9", "param": {}, "ongoru": "?", "kaynak": "sahte_model"}]),
                     encoding="utf-8")
    f = ice_al(cevap, SABLON_TANIM)
    assert len(f[1]) == 1 and f[1][0].sablon == "T1" and f[1][0].kaynak == "sahte_model"
    with pytest.raises(ValueError):
        ice_al(cevap, SABLON_TANIM, kati=True)


def test_44c_seksen_dunya_ve_tam_sinama():
    from gercek.fikir_motoru import bos_dunyalar_80, isler_44c
    x, m, geo = _bolge(None, tohum=9)
    d = bos_dunyalar_80(x, m)
    assert len(d) == 80
    assert len({tuple(np.argsort(y[:, 0])) for y, _ in d}) == 80      # hepsi farklı permütasyon
    i = isler_44c()
    assert len(i) == 190 and i[0] == ("sifir", None, 46000) and i[-1] == ("dar_ton", "dar_ton", 46100 + 600 + 19)


# ---------------------------------------------------------------- 44b: önceliklendirme ve dil modeli kaynağı

def _kapilar_sahte(kazanc, p):
    from gercek.fikir_motoru import SINANABILIR
    return [{"fikir": {"sablon": s, "param": dict(pr)}, "param": {"a": float(pr.get("isaret", 0)) * 300},
             "kazanc": g, "p": q, "korunum": 0.0} for (s, pr), g, q in zip(SINANABILIR, kazanc, p)]


def test_44b_kazanc_sirasi_ve_butceli_karar():
    from gercek.fikir_motoru import ANAHTARLAR, butceli_karar, secim_kazanc
    assert ANAHTARLAR == ["T1+", "T1-", "T2", "T3"]
    k = _kapilar_sahte([10.0, 50.0, 40.0, 5.0], [0.5, 0.0123, 0.0123, 0.0123])
    assert secim_kazanc(k, 2) == ["T1-", "T2"]
    assert butceli_karar(k, ["T1-", "T2"])["fikir"]["sablon"] == "T1"           # kabul edilenlerden en büyük kazanç
    assert butceli_karar(k, ["T1+", "T3"])["fikir"]["sablon"] == "T3"
    assert butceli_karar(k, ["T1+"]) is None                                    # p 0.5 > α/2
    assert butceli_karar(k, []) is None
    k2 = _kapilar_sahte([10.0, 50.0, 40.0, 5.0], [0.5, 0.03, 0.02, 0.5])
    assert butceli_karar(k2, ["T1-", "T2"])["fikir"]["sablon"] == "T2"         # 0.03 > 0.025 reddedilir


def test_44b_secim_ayristir():
    from cekirdek.fikir import secim_ayristir
    g = ["T1+", "T1-", "T2", "T3"]
    assert secim_ayristir('Cevap: {"secim": ["T2", "T1-"]}', g, 2) == ["T2", "T1-"]
    assert secim_ayristir('blah ["T3"] blah', g, 2) == ["T3"]
    assert secim_ayristir('["T9", "T2"]', g, 2) is None                         # dilbilgisinde değil
    assert secim_ayristir('["T1+", "T2", "T3"]', g, 2) is None                  # bütçe aşıldı
    assert secim_ayristir("bilmiyorum", g, 2) is None


def test_44b_metin_haritasi():
    from gercek.kalinti_muayene import ekle, sentetik_arka_plan, sentetik_geo
    from moduller.rf.metin_ozet import harita, metin
    geo = sentetik_geo()
    x, m = sentetik_arka_plan(4.5, 11, geo)
    h = harita(x, m)
    assert h.shape == (16, 64) and h.min() >= 0 and h.max() <= 9
    assert (harita(np.random.default_rng(13).standard_normal(x.shape), m) > 0).mean() < 0.01   # beyaz gürültü ≈ boş
    y = ekle(x, m, geo, "ton", 60.0, x.shape[1] // 2, 12)
    assert (harita(y, m) > 0).sum() > (h > 0).sum()
    assert len(metin(h).splitlines()) == 16


def test_44b_dil_istegi_kor():
    from gercek.fikir_motoru import dil_istegi, isler_44b
    i = isler_44b()
    assert len(i) == 190 and i[0] == ("sifir", None, 48000) and i[-1] == ("dar_ton", "dar_ton", 48100 + 600 + 19)
    son = [{"tur": t, "tohum": s, "harita": "00 0", "kapilar": _kapilar_sahte([1.0, 2, 3, 4], [1.0] * 4)}
           for t, s in (("ters", 1), (None, 2), ("dizi", 3))]
    istek, anahtar = dil_istegi(son, tohum=0)
    metin_ = json.dumps(istek["bolgeler"])                                      # dilbilgisi metni hariç
    assert "ters" not in metin_ and "dizi" not in metin_ and '"p"' not in metin_
    assert sorted(anahtar.values()) == [1, 2, 3] and len(istek["bolgeler"]) == 3
    assert set(istek["bolgeler"][0]["uydurmalar"]) == {"T1+", "T1-", "T2", "T3"}


def test_hizala_topla_bloklu_tanimla_ayni():
    """80. dal hızlandırması: bloklu toplama, tanım out[g, t] = Σ_c xa[c, (t + d[g, c]) mod T] ile bit bit aynı."""
    from moduller.rf.sablonlar import _hizala_topla
    rng = np.random.default_rng(3)
    xa = rng.normal(size=(7, 50))
    d = rng.integers(-60, 120, size=(37, 7))           # blok boyunun katı olmayan satır sayısı, negatif ve taşan gecikme
    ref = np.zeros((37, 50))
    for c in range(7):                                  # tanımın kanal sırası (toplama sırası aynı)
        for g in range(37):
            ref[g] += xa[c, (np.arange(50) + d[g, c]) % 50]
    assert np.array_equal(_hizala_topla(xa, d), ref)
