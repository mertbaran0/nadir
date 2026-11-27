"""Arayüz veri katmanı testleri (yol haritası 8): aday tablosu süzme/sıralama; resim PNG'si geçerli; parçacık çalıştırması
çekirdek üzerinden bileşen ve kova döndürür (sentetik spektrumla); özet tutarlı alanlar içerir; tüm kayıt genel bakışı
(gün süzme, katalog eşleşmesi) ve canlı adayın kayıtlı karşılığı (ağ puanı, tanı) doğru bulunur."""
import numpy as np

from arayuz import veri


def test_tablo_suz_sirala():
    satir = [{"gun": "57644", "t_s": 1.0, "dm": 565.0, "puan": 0.9, "katalogda": True, "bolge": "K", "q_yb": None},
             {"gun": "57645", "t_s": 2.0, "dm": 500.0, "puan": 0.5, "katalogda": False, "bolge": "Y", "q_yb": None},
             {"gun": "57645", "t_s": 3.0, "dm": 570.0, "puan": 0.7, "katalogda": False, "bolge": "K", "q_yb": 0.01}]
    t = veri.suz(satir, gun="57645")
    assert [x["t_s"] for x in t] == [2.0, 3.0]
    t = veri.suz(satir, sadece_katalog_disi=True, sirala="q_yb")
    assert [x["t_s"] for x in t] == [3.0, 2.0]          # q'su olmayan sona
    assert [x["t_s"] for x in veri.suz(satir, sirala="puan")] == [1.0, 3.0, 2.0]


def test_resim_png():
    b = veri.resim_png(np.random.default_rng(0).normal(size=(2, 64, 64)).astype(np.float32))
    assert b[:8] == b"\x89PNG\r\n\x1a\n" and len(b) > 500


def test_parcacik_cekirdekle_sentetik():
    from moduller.parcacik import tumsek as T
    rng = np.random.default_rng(0)
    m = np.exp(T.MERKEZ)
    n = rng.poisson(200.0 * (m / 3.0) ** -1.2 + 2.0).astype(float)
    n = n + np.histogram(rng.normal(np.log(3.0969), 0.01, 1500), bins=T.KENAR)[0]
    s = veri.parcacik_calistir(n, esik=6.0)
    assert len(s["kutle"]) == T.N_KUTU and len(s["sayim"]) == T.N_KUTU and len(s["zemin"]) == T.N_KUTU
    assert any(a["imza"] == "J/psi" for a in s["adaylar"]) and s["korunum_hata"] < 1e-6
    # animasyon için: her tümseğin biçimi ve çıkarılış sırası
    assert all(a["sigma_ln"] > 0 and a["A"] > 0 and isinstance(a["sira"], int) for a in s["adaylar"])


def _ornek_tablo():
    return [{"i": 0, "gun": "57645", "t_s": 10.0, "dm": 565.0, "w_ms": 2.0, "snr": 20.0, "puan": 0.99, "katalogda": True,
             "bolge": "K", "q_yb": None},
            {"i": 1, "gun": "57645", "t_s": 500.0, "dm": 480.0, "w_ms": 1.0, "snr": 7.0, "puan": 0.6, "katalogda": False,
             "bolge": "Y", "q_yb": 0.02},
            {"i": 2, "gun": "57644", "t_s": 30.0, "dm": 560.0, "w_ms": 1.0, "snr": 9.0, "puan": 0.7, "katalogda": False,
             "bolge": "K", "q_yb": None}]


def test_genel_bakis():
    from gercek.katalog import Darbe
    kat = [Darbe("a", "57645", 57645.0, 10.02, 565.0, 30.0, 1), Darbe("b", "57645", 57645.0, 900.0, 566.0, 8.0, 1),
           Darbe("c", "57644", 57644.0, 30.0, 560.0, 9.0, 1)]
    g = veri.genel_bakis("57645", tablo=_ornek_tablo(), katalog=kat, sure_s=1000.0)
    assert g["gun"] == "57645" and g["sure_s"] == 1000.0
    assert [a["t_s"] for a in g["adaylar"]] == [10.0, 500.0]
    assert {k["t_s"]: k["bulundu"] for k in g["katalog"]} == {10.02: True, 900.0: False}
    assert all(set(a) >= {"t_s", "dm", "snr", "puan", "katalogda", "bolge"} for a in g["adaylar"])


def test_kayitli_aday():
    t = _ornek_tablo()
    r = veri.kayitli_aday("57645", 500.03, tablo=t, tani_bul=lambda g, x: {"karar": "H4"} if x == 500.0 else None)
    assert r["kayit"]["puan"] == 0.6 and r["tani"] == {"karar": "H4"}
    r = veri.kayitli_aday("57645", 700.0, tablo=t, tani_bul=lambda g, x: None)
    assert r["kayit"] is None and r["tani"] is None
    assert veri.kayitli_aday("57644", 500.0, tablo=t, tani_bul=lambda g, x: None)["kayit"] is None   # gün ayrı


def test_kayitli_aday_dm_de_uymali():
    from arayuz import veri
    tablo = [{"gun": "57645", "t_s": 10.00, "dm": 565.0}, {"gun": "57645", "t_s": 10.01, "dm": 470.0}]
    yok = lambda g, t: None
    assert veri.kayitli_aday("57645", 10.01, tablo, yok, dm=566.0)["kayit"]["dm"] == 565.0
    assert veri.kayitli_aday("57645", 10.0, tablo, yok, dm=600.0)["kayit"] is None
    assert veri.kayitli_aday("57645", 10.01, tablo, yok)["kayit"]["dm"] == 470.0   # DM verilmezse eski davranış
