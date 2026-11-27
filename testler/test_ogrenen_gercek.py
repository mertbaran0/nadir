"""23. dal testleri: kural + öğrenen birleşik puanlayıcı (geriye uyum, BİLİNMİYOR yarışı, korunum), gerçek aday özellikleriyle
eğitim paketi, kova kararı (aday / bilinen / BİLİNMİYOR; hiçbir aday silinmez) ve ön ölçüm yardımcıları.
Bağlı: cekirdek.puanlayici, cekirdek.dongu, gercek.ogrenen_puanlayici, testler.sahte_moduller.
"""
import os

import numpy as np
import pytest

from cekirdek.dongu import LoopConfig, run
from cekirdek.ogrenme import model_kaydet, model_yukle
from cekirdek.puanlayici import UNKNOWN, BirlesikPuanlayici, OgrenenPuanlayici, RuleBasedScorer
from gercek import ogrenen_puanlayici as op
from gercek.aday_ozellik import OZELLIKLER
from testler.sahte_moduller import AlwaysSignature, FakeAdditive, FractionDecomposer, comp, make_env

D = len(OZELLIKLER)


def _veri(n=400, tohum=0):
    rng = np.random.default_rng(tohum)
    Xn = rng.normal(0, 1, (n, D))
    Xp = rng.normal(0, 1, (n // 4, D)) + 3.0
    return Xp, Xn


def _paket():
    Xp, Xn = _veri()
    return op.paket_egit(Xp, Xn, tohum=0)


def _sabit_ogrenen(p_frb, u):
    """Kural/öğrenen birleşimini sınamak için sabit dağılımlı öğrenen."""
    class S:
        def score(self, component, signatures):
            ad = [s.name for s in signatures]
            out = {a: 0.0 for a in ad}
            out["frb_tek_darbe"] = (1 - u) * p_frb
            out["yanlis_alarm"] = (1 - u) * (1 - p_frb)
            out[UNKNOWN] = u
            return out
    return S()


# ---------------------------------------------------------------- birleşik puanlayıcı (çekirdek)


def test_birlesik_kapsam_disi_kural_ile_ayni():
    imz = [AlwaysSignature("a", 0.7), AlwaysSignature("frb_tek_darbe", 0.0), AlwaysSignature("yanlis_alarm", 0.0)]
    b = BirlesikPuanlayici(RuleBasedScorer(), _sabit_ogrenen(0.9, 0.0), {"frb_tek_darbe", "yanlis_alarm"})
    c = comp(np.ones(3), "x")
    assert b.score(c, imz) == RuleBasedScorer().score(c, imz)


def test_birlesik_kapsam_ici_ogrenen_dagitir_ve_bilinmiyor_yarisir():
    imz = [AlwaysSignature("frb_tek_darbe", 1.0), AlwaysSignature("yanlis_alarm", 0.0), AlwaysSignature("b", 0.0)]
    b = BirlesikPuanlayici(RuleBasedScorer(), _sabit_ogrenen(0.8, 0.25), {"frb_tek_darbe", "yanlis_alarm"})
    d = b.score(comp(np.ones(3), "tek_darbe"), imz)
    assert UNKNOWN in d and abs(sum(d.values()) - 1) < 1e-12
    assert d["frb_tek_darbe"] == pytest.approx(0.75 * 0.8)
    assert d["yanlis_alarm"] == pytest.approx(0.75 * 0.2)
    assert d[UNKNOWN] == pytest.approx(0.25)
    assert d["b"] == 0.0


def test_birlesik_kuralin_bilinmiyoru_korunur():
    # Kural kısmen emin (0.5 → BİLİNMİYOR 0.5): öğrenen yalnız kapsamdaki kütleyi dağıtır, kuralın BİLİNMİYOR'u kalır.
    imz = [AlwaysSignature("frb_tek_darbe", 0.5), AlwaysSignature("yanlis_alarm", 0.0)]
    b = BirlesikPuanlayici(RuleBasedScorer(), _sabit_ogrenen(1.0, 0.0), {"frb_tek_darbe", "yanlis_alarm"})
    d = b.score(comp(np.ones(3), "tek_darbe"), imz)
    assert d[UNKNOWN] == pytest.approx(0.5) and d["frb_tek_darbe"] == pytest.approx(0.5)


def test_run_birlesik_ile_korunum_ve_ayni_bilesenler():
    rng = np.random.default_rng(3)
    x = 100 * np.sin(2 * np.pi * 5 * np.arange(4096) / 4096) + rng.normal(0, 0.3, 4096)
    imz = [AlwaysSignature("oran", 0.9), AlwaysSignature("frb_tek_darbe", 0.0), AlwaysSignature("yanlis_alarm", 0.0)]
    m = FakeAdditive(decomps=[FractionDecomposer(frac=0.5)], sigs=imz)
    r1 = run(m, make_env(x), RuleBasedScorer(), LoopConfig(budget=5))
    b = BirlesikPuanlayici(RuleBasedScorer(), _sabit_ogrenen(0.5, 0.0), {"frb_tek_darbe", "yanlis_alarm"})
    r2 = run(m, make_env(x), b, LoopConfig(budget=5))
    assert len(r1.components) == len(r2.components) > 0
    np.testing.assert_array_equal(r1.residual, r2.residual)
    top = r2.residual + sum(c.materialize() for c in r2.components)
    np.testing.assert_allclose(top, x, rtol=0, atol=1e-9)   # orijinal = bileşenler + kalıntı
    assert len(r2.store.all()) == len(r2.components)


# ---------------------------------------------------------------- eğitim paketi


def test_paket_egit_ayirir_ve_bilinmiyor_uzakta():
    p = _paket()
    assert p["siniflar"] == ["yanlis_alarm", "frb_tek_darbe"]
    og = OgrenenPuanlayici(lambda c: c.params["ozellik"], p)
    Pp, Up = og.olasiliklar(np.full(D, 3.0))
    Pn, Un = og.olasiliklar(np.zeros(D))
    assert Pp[1] > 0.9 and Pn[0] > 0.9
    _, Uuzak = og.olasiliklar(np.full(D, 60.0))
    assert Uuzak == 1.0 and Up < 1.0


def test_paket_kaydet_yukle_ayni(tmp_path):
    p = _paket()
    yol = os.path.join(tmp_path, "m.json")
    model_kaydet(yol, p)
    q = model_yukle(yol)
    x = np.linspace(-1, 2, D)
    a = OgrenenPuanlayici(None, p).olasiliklar(x)
    b = OgrenenPuanlayici(None, q).olasiliklar(x)
    np.testing.assert_allclose(a[0], b[0], atol=1e-12)
    assert a[1] == pytest.approx(b[1])


# ---------------------------------------------------------------- aday bileşeni, kova kararı


def _satir(x, snr=7.0, t=10.0):
    r = {k: repr(float(v)) for k, v in zip(OZELLIKLER, x)}
    r.update(t_s=repr(t), dm="565.0", w_s="0.002", snr=repr(snr), gun="57644")
    return r


def test_aday_bileseni_provenance_tek_darbe_ve_ozellik():
    c = op.aday_bileseni(_satir(np.arange(D)))
    assert c.provenance.decomposer == "tek_darbe"
    np.testing.assert_array_equal(c.params["ozellik"], np.arange(D, dtype=float))
    assert c.params["dm"] == 565.0


def test_kural_tabanli_tek_darbede_sabit():
    imz = op.IMZALAR
    d1 = RuleBasedScorer().score(op.aday_bileseni(_satir(np.zeros(D), snr=7)), imz)
    d2 = RuleBasedScorer().score(op.aday_bileseni(_satir(np.full(D, 3.0), snr=30)), imz)
    assert d1 == d2 and d1["frb_tek_darbe"] == 1.0


def test_kova_karari_kurallari():
    assert op.kova_karari({"frb_tek_darbe": 0.3, "yanlis_alarm": 0.2, UNKNOWN: 0.5}, 0.9, 0.1) == "BILINMIYOR"
    assert op.kova_karari({"frb_tek_darbe": 0.7, "yanlis_alarm": 0.2, UNKNOWN: 0.1}, 0.7, 0.5) == "aday"
    assert op.kova_karari({"frb_tek_darbe": 0.2, "yanlis_alarm": 0.7, UNKNOWN: 0.1}, 0.2, 0.5) == "bilinen"


def test_aday_puani_secenekleri():
    d = {"frb_tek_darbe": 0.5, "yanlis_alarm": 0.3, UNKNOWN: 0.2}
    assert op.aday_puani(d, "p_frb") == 0.5
    assert op.aday_puani(d, "bilinen_degil") == pytest.approx(0.7)
    with pytest.raises(ValueError):
        op.aday_puani(d, "baska")


def test_kovala_hic_aday_silmez_ve_gecmis_yazar():
    p = _paket()
    pu = op.birlesik(p)
    rows = [_satir(np.zeros(D), t=1.0), _satir(np.full(D, 3.0), t=2.0), _satir(np.full(D, 80.0), t=3.0)]
    store, kararlar, puanlar = op.kovala(rows, pu, esik=0.5, puan_turu="p_frb")
    assert len(store.all()) == len(rows) == len(kararlar) == len(puanlar)
    assert all(len(c.history) == 1 for c in store.all())
    assert kararlar == ["bilinen", "aday", "BILINMIYOR"]


# ---------------------------------------------------------------- ön ölçüm yardımcıları


def test_wilson_sinirlari():
    a, b = op.wilson(8, 10)
    assert 0 < a < 0.8 < b < 1
    assert op.wilson(0, 10)[0] == 0.0
    assert op.wilson(10, 10)[1] == pytest.approx(1.0)


def test_tek_cift_bolme_zaman_sirasi():
    rows = [{"t_s": repr(t)} for t in (5.0, 1.0, 3.0, 2.0)]
    e, d = op.tek_cift(rows)
    assert [float(r["t_s"]) for r in e] == [1.0, 3.0] and [float(r["t_s"]) for r in d] == [2.0, 5.0]


def test_katalog_etiketi_bire_bir():
    from gercek.katalog import Darbe
    kat = [Darbe("B1", "57644", 0.0, 10.0, 565.0, 10.0, 1)]
    rows = [_satir(np.zeros(D), t=10.01), _satir(np.zeros(D), t=10.02), _satir(np.zeros(D), t=50.0)]
    assert op.katalog_etiketi(rows, kat) == [1, 0, 0]


def test_ece_bootstrap_ust_sinir_ece_den_buyuk():
    rng = np.random.default_rng(0)
    p = rng.uniform(size=300)
    y = (rng.uniform(size=300) < p).astype(int)
    from cekirdek.ogrenme import ece
    P = np.stack([1 - p, p], 1)
    assert op.ece_ust(P, y, n=200, tohum=0) >= ece(P, y)


def test_ozelligi_olmayan_tek_darbe_bilinmiyor_olur():
    pu = op.birlesik(_paket())
    c = comp(np.ones(3), "tek_darbe", dm=565.0)   # canlı döngü bileşeni: aday özelliği taşımıyor
    d = pu.score(c, op.IMZALAR)
    assert d[UNKNOWN] == pytest.approx(1.0) and abs(sum(d.values()) - 1) < 1e-12


# ---------------------------------------------------------------- canlı puanlama (25. dal)


def _canli_pk(esik=0.5):
    p = _paket()
    return {"pu": op.birlesik(p), "paket": p, "esik": esik, "puan_turu": "bilinen_degil", "egitim_gunu": "x", "model": "test"}


def test_aday_degerlendir_olumlu_olumsuz_ve_uzak():
    pk = _canli_pk()
    Xp, Xn = _veri(tohum=5)
    iyi = op.aday_degerlendir(pk, _satir(Xp[0]))
    kotu = op.aday_degerlendir(pk, _satir(Xn[0]))
    uzak = op.aday_degerlendir(pk, _satir(np.full(D, 40.0)))
    for r in (iyi, kotu, uzak):
        assert set(r) >= {"puan", "p_gercek", "bilinmiyor", "kova"} and 0.0 <= r["puan"] <= 1.0
        assert r["kova"] in ("aday", "bilinen", "BILINMIYOR")
    assert iyi["p_gercek"] > kotu["p_gercek"] and iyi["kova"] == "aday" and kotu["kova"] == "bilinen"
    assert uzak["kova"] == "BILINMIYOR"            # dağılım dışı: BİLİNMİYOR yarışır ve kazanır


def test_canli_puanlayici_kayitli_kattan(tmp_path):
    import json
    from cekirdek.ogrenme import model_kaydet as kaydet
    kaydet(str(tmp_path / "model_sina_57645.json"), _paket())
    (tmp_path / "sonuc.json").write_text(json.dumps({"secim": {"puan": "bilinen_degil"},
                                                     "katlar": {"57645": {"esik": 0.42, "egitim_gunu": "57644"}}}), "utf-8")
    pk = op.canli_puanlayici("57645", str(tmp_path))
    assert pk["esik"] == 0.42 and pk["egitim_gunu"] == "57644" and pk["puan_turu"] == "bilinen_degil"
    assert op.canli_puanlayici("99999", str(tmp_path)) is None     # modeli olmayan gün: puanlama yok, hata yok


# ---------------------------------------------------------------- asimetrik yabancılık (26. dal; kullanıcının önerisi)


def test_tavan_yalniz_secilen_ozellik_ve_arti_yonde():
    from cekirdek.ogrenme import MahalanobisAcikKume
    rng = np.random.default_rng(0)
    X = rng.normal(0, 1, (400, 3)); y = (np.arange(400) % 2)
    X[y == 1] += 2.0
    a = MahalanobisAcikKume().uydur(X, y, X[:100], y[:100])
    tavan = np.array([np.inf, a.merkez[:, 1].max(), np.inf])
    uzak_arti, uzak_eksi, uzak_baska = np.array([[2, 40, 2]]), np.array([[2, -40, 2]]), np.array([[40, 1, 2]])
    d0 = [float(a.uzaklik(x)[0]) for x in (uzak_arti, uzak_eksi, uzak_baska)]
    a.tavan = tavan
    d1 = [float(a.uzaklik(x)[0]) for x in (uzak_arti, uzak_eksi, uzak_baska)]
    assert d1[0] < 3.0 < d0[0]                     # artı yöndeki aşırılık artık yabancılık sayılmaz
    assert d1[1] == pytest.approx(d0[1]) and d1[2] == pytest.approx(d0[2])   # eksi yön ve başka özellik aynen
    assert list(a.sinir_asimi(np.vstack([uzak_arti, uzak_eksi, uzak_baska]))) == [True, False, False]


def test_tavan_bilinmiyoru_yalniz_azaltir_ve_kaydedilir(tmp_path):
    p = _paket()
    X = np.random.default_rng(3).normal(0, 4, (300, D))
    z = p["olcek"].donustur(X)
    u0 = p["acik_kume"].bilinmiyor(z)
    op.asimetrik_yap(p)
    u1 = p["acik_kume"].bilinmiyor(z)
    assert np.all(u1 <= u0 + 1e-12)
    j = OZELLIKLER.index("tayf_kesir")
    assert np.isfinite(p["acik_kume"].tavan[j]) and np.isinf(np.delete(p["acik_kume"].tavan, j)).all()
    yol = str(tmp_path / "m.json")
    model_kaydet(yol, p)
    q = model_yukle(yol)
    assert np.allclose(q["acik_kume"].tavan, p["acik_kume"].tavan, equal_nan=False)


def test_aday_degerlendir_sinir_asimi_bayragi():
    pk = _canli_pk()
    op.asimetrik_yap(pk["paket"])
    Xp, _ = _veri(tohum=5)
    x = Xp[0].copy()
    normal = op.aday_degerlendir(pk, _satir(x))
    x[OZELLIKLER.index("tayf_kesir")] = 60.0       # aşırı "darbe gibi"
    asiri = op.aday_degerlendir(pk, _satir(x))
    assert normal["sinir_asimi"] is False and asiri["sinir_asimi"] is True
    assert asiri["kova"] != "BILINMIYOR"            # artı yönde aşırılık tek başına BİLİNMİYOR yapmaz


def test_tavan_iliskili_ozelliklerde_de_uzaklik_artmaz():
    """Ek 2 (MATLAB'ın yakaladığı): Mahalanobis'te bir özelliği kırpmak, ilişkili özellikler yüzünden uzaklığı ARTIRABİLİR.
    Asimetrik kural hiçbir zaman yabancılık eklememeli: uzaklık = min(kırpılmamış, kırpılmış)."""
    from cekirdek.ogrenme import MahalanobisAcikKume
    rng = np.random.default_rng(1)
    a0 = rng.normal(0, 1, 2000)
    X = np.c_[a0, 0.95 * a0 + 0.3 * rng.normal(0, 1, 2000)]    # güçlü ilişkili iki özellik
    y = np.zeros(2000, int)
    a = MahalanobisAcikKume().uydur(X, y, X[:300], y[:300])
    Q = np.array([[3.0, 3.0], [2.5, 2.4], [4.0, 3.5]])          # ilişkiye uygun uç noktalar
    d0 = a.uzaklik(Q)
    a.tavan = np.array([0.5, np.inf])
    d1 = a.uzaklik(Q)
    assert np.all(d1 <= d0 + 1e-12)
