"""Sıfır dünya testleri (15. dal): dönüşüm bir permütasyondur, hiçbir blok yerinde kalmaz, maskeli alt kanallara dokunmaz;
dispers darbeyi yok eder ama sıfır DM'li geniş bant olayı (parazit) korur; yön adları çözülür; tarama ve kesit "ileri"/"ters"
davranışını değiştirmeden dünya yönlerini kabul eder."""
import numpy as np
import pytest

from gercek.dunya import BLOK, SIRALAR, aktif_kanallar, permutasyon, uygula, yon_coz
from gercek.kesit import EklenenDarbe, darbe_ekle, hazirla
from moduller.rf.arama import _hazirla, dedisperse
from moduller.rf.modul import RFGeometri

F = tuple(1774.53125 - 12.5 * np.arange(64))
GEO = RFGeometri(655.36e-6, F)


def test_siralar_ve_permutasyon():
    assert len(SIRALAR) == 44 and len(set(SIRALAR)) == 44
    assert all(s[i] != i for s in SIRALAR for i in range(BLOK))
    a = aktif_kanallar(F)
    assert a.size == 53 and a[0] == 0 and a[-1] == 52
    for k in (1, 7, 24, 44):
        p = permutasyon(64, a, k)
        assert sorted(p) == list(range(64)) and np.array_equal(p[53:], np.arange(53, 64))
        assert not np.array_equal(p, np.arange(64))
        # blok içi ters: blok içindeki her ardışık çift eski dizide ardışık ve azalan (komşu iki blok ters sırada
        # gelirse sınırda da −1 olur; bu yüzden "en az")
        assert np.sum(np.diff(p[:53]) == -1) >= 53 - BLOK
        assert np.all(np.diff(p[:53]) != 1)  # hiçbir komşu çift özgün (artan) sırasında kalmaz
    assert not np.array_equal(permutasyon(64, a, 1), permutasyon(64, a, 2))
    with pytest.raises(ValueError):
        permutasyon(64, a, 45)


def test_yon_coz():
    assert yon_coz("ileri") == (False, None) and yon_coz("ters") == (True, None)
    assert yon_coz("d7") == (False, 7) and yon_coz("td2") == (True, 2)
    with pytest.raises(ValueError):
        yon_coz("yan")


def _snr(z, dm, merkez):
    r, sig = _hazirla(dedisperse(z, dm, GEO), GEO.tsamp_s)
    return max(r[a:a + 8].sum() / (sig * np.sqrt(8)) for a in range(merkez - 12, merkez + 5))


def test_darbe_yok_olur_parazit_kalir():
    rng = np.random.default_rng(0)
    m = np.r_[np.ones(53, bool), np.zeros(11, bool)]
    z = rng.normal(size=(64, 6000)) * m[:, None]
    darbe = darbe_ekle(z, GEO, m, EklenenDarbe(565.0, 1500, 0.004, 1450.0, 2000.0, 40.0))
    x = z + darbe
    x[:, 4000:4004] += 2.0 * m[:, None]                 # sıfır DM'li geniş bant olay
    y, my = uygula(x, m, F, 3)
    assert np.array_equal(my, m) and np.all(y[53:] == 0)
    assert np.allclose(np.sort(y.sum(1)), np.sort(x.sum(1)))  # satırlar yalnız yer değiştirdi
    assert _snr(x, 565.0, 1500) > 30 and _snr(y, 565.0, 1500) < 6
    # sıfır DM olayı: her kanalda aynı anda → DM 0 toplamı değişmez
    assert np.allclose(y.sum(0), x.sum(0))


def test_maske_veriyle_tasinir():
    m = np.r_[np.ones(53, bool), np.zeros(11, bool)]
    m[5] = False
    x = np.arange(64.0)[:, None] * np.ones((1, 10)) * m[:, None]
    y, my = uygula(x, m, F, 1)
    p = permutasyon(64, aktif_kanallar(F), 1)
    assert my.sum() == m.sum() and not my[list(p).index(5)]
    assert np.array_equal(y[:, 0], x[p, 0])


def test_hazirla_yonleri():
    rng = np.random.default_rng(1)
    x = rng.normal(size=(64, 3000)) + 50
    x[53:] = 0.0
    zi, mi = hazirla(x, GEO, "ileri", yontem="ham")
    zt, _ = hazirla(x, GEO, "ters", yontem="ham")
    zd, md = hazirla(x, GEO, "d4", yontem="ham")
    ztd, _ = hazirla(x, GEO, "td4", yontem="ham")
    p = permutasyon(64, aktif_kanallar(F), 4)
    assert np.array_equal(zt, zi[:, ::-1])
    assert np.array_equal(zd, zi[p]) and np.array_equal(md, mi[p])
    assert np.array_equal(ztd, zi[:, ::-1][p])
    # SVD prizma kanal sırasına bakmaz: önce karıştır sonra temizle = önce temizle sonra karıştır
    a, _ = hazirla(x, GEO, "d4", yontem="svd_prizma")
    b, _ = hazirla(x, GEO, "ileri", yontem="svd_prizma")
    assert np.allclose(a, b[p], atol=1e-9)


# ---------------------------------------------------------------- deney parçaları (sentetik dosyada)

@pytest.fixture(scope="module")
def dosya_yolu(tmp_path_factory):
    from sentetik.ayar import Olcek, VektorAyari
    from sentetik.sigproc import fil_yaz, nicemle
    from sentetik.uretec import uret
    o = Olcek("a", 64, 8.192e-05, 30.0, f_ust_mhz=1780.78125, f_alt_mhz=980.78125)
    u8, _ = nicemle(uret(VektorAyari(o, 8)).veri[0])
    u8[53:] = 0
    yol = str(tmp_path_factory.mktemp("w") / "puppi_57644_x.fil")
    fil_yaz(yol, u8, {"nchans": 64, "nbits": 8, "nifs": 1, "tsamp": o.tsamp_s, "fch1": o.fch1_mhz,
                      "foff": o.foff_mhz, "tstart": 57644.0})
    return yol


def test_s1_listesi_ve_sizinti(dosya_yolu):
    from gercek.dunya_deney import S1_DUZEY, s1_listesi, sizinti_olc
    from moduller.rf.okuyucu import FilDosyasi
    a = s1_listesi({"57644": 600.0}, n_duzey=3)
    assert a == s1_listesi({"57644": 600.0}, n_duzey=3) and len(a) == 3 * len(S1_DUZEY)
    assert all(2.5 <= e["ofset"] <= 5.5 and 1 <= e["dunya"] <= 8 for e in a)
    e = {"kimlik": "t", "gun": "57644", "tau": 12.0, "ofset": 4.0, "dm": 550.0, "w_s": 0.003, "f_merkez": 1450.0,
         "fwhm": 1000.0, "snr": 15.0, "dunya": 2}
    v, y = sizinti_olc(FilDosyasi(dosya_yolu), e, yontem="ham")
    assert v < 6.0 or v - y < 0.5  # S/N 15'lik darbe karıştırılınca aday üretmez


def test_dunya_taramasi_ve_kume(dosya_yolu, tmp_path):
    from gercek.dunya_deney import KUME_KOLON, YONTEM, kume_uret
    from gercek.tarama import tara
    td = str(tmp_path)
    for yon in ("d1", "td1"):
        assert tara(dosya_yolu, f"{td}/57644_{YONTEM}_{yon}.csv", YONTEM, yon, parca_sayisi=1) == 1
    c = f"{td}/kume.csv"
    n = kume_uret(c, yonler=["d1", "td1"], n_ekleme=3, yollar={"57644": dosya_yolu}, tarama_dizini=td)
    assert n >= 3 and kume_uret(c, yonler=["d1", "td1"], n_ekleme=3, yollar={"57644": dosya_yolu}, tarama_dizini=td) == 0
    import csv
    rows = list(csv.DictReader(open(c, encoding="utf-8")))
    assert list(rows[0].keys()) == KUME_KOLON
    ek = [r for r in rows if r["kaynak"].startswith("ekleme")]
    assert len(ek) == 3 and all(r["yon"] in ("d1", "d2", "d3") for r in ek)


# ---------------------------------------------------------------- Ek 1: td hatası ve tn (blok içi çevirmesiz) dünyalar

def test_yon_coz_tn_ve_blok_ici():
    from gercek.dunya import blok_ici_ters
    assert yon_coz("tn2") == (True, 2) and yon_coz("n5") == (False, 5)
    assert blok_ici_ters("d3") and blok_ici_ters("td3") and not blok_ici_ters("tn3") and not blok_ici_ters("n3")
    a = aktif_kanallar(F)
    p = permutasyon(64, a, 3, blok_ici_ters=False)
    assert sorted(p) == list(range(64)) and np.sum(np.diff(p[:53]) == 1) >= 53 - BLOK   # blok içi sıra korunur
    assert np.array_equal(permutasyon(64, a, 3), permutasyon(64, a, 3, blok_ici_ters=True))


def test_td_darbeyi_geri_getirir_tn_getirmez():
    """Ek 1'in teşhisi: zaman tersi + blok içi kanal tersi darbeyi blok blok yeniden toplanır kılar (td geçersiz);
    blok içi çevirme olmadan (tn) darbe toplanamaz."""
    from gercek.tarama import dm_listesi
    from moduller.rf.arama import aday_ara
    rng = np.random.default_rng(4)
    m = np.r_[np.ones(53, bool), np.zeros(11, bool)]
    z = rng.normal(size=(64, 6000)) * m[:, None]
    x = z + darbe_ekle(z, GEO, m, EklenenDarbe(565.0, 2000, 0.004, 1450.0, 400.0, 40.0))  # bant sınırlı parlak darbe
    ters = x[:, ::-1].copy()
    en = {}
    for ad, cevir in (("td", True), ("tn", False)):
        y, my = uygula(ters, m, F, 3, blok_ici_ters=cevir)
        c = aday_ara(y, GEO, dm_listesi(GEO, my), esik=6.0, kanal_maske=my)
        en[ad] = max((b.snr for b in c), default=0.0)
    assert en["td"] >= 8.0 and en["tn"] < 7.0
