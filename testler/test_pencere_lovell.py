"""33. dal testleri: Lovell için iki kademeli pencere üretimi — tam kanal geometrisi (28. dal Ek 1 kuralı), parça pencereleri
(iki temsil, doğru biçim), eklemeli/eklemesiz zorunlu pencere ve klasik arama bayrağı, eklemenin DM–zaman kademesinde
görünmesi. Bağlı: gercek.pencere_lovell, testler.test_lovell (_fil).
"""
import os

import numpy as np

from gercek import pencere_lovell as PL
from testler.test_lovell import _fil


def test_geometri_tam_kanal(tmp_path):
    yol = _fil(tmp_path / "l.fil", n_k=128, ts=2.56e-4, sure_s=20.0, fch1=1732.0, foff=-0.5)
    d, geo, u = PL.hazirla(yol)
    from gercek.lovell import dagilma_kanal_kati
    beklenen = dagilma_kanal_kati(128, 0.5, 1732.0 - 0.5 * 127, 7.68e-4)       # 28. dal Ek 1 kuralı
    assert u["kanal_kat"] == beklenen and len(geo.f) * beklenen == 128 and abs(geo.tsamp_s - 7.68e-4) < 1e-9


def test_parca_iki_temsil(tmp_path):
    yol = _fil(tmp_path / "l.fil", n_k=128, ts=2.56e-4, sure_s=20.0, fch1=1732.0, foff=-0.5)
    w = PL.parca_pencereleri(yol, 0, dunya=3)
    assert len(w) >= 3 and all(x.shape == (3, 64, 64) and y.shape == (3, 64, 64) for x, y, _ in w)


def test_odak_ekleme_ve_arama(tmp_path):
    yol = _fil(tmp_path / "l.fil", n_k=128, ts=2.56e-4, sure_s=20.0, fch1=1732.0, foff=-0.5)
    o = PL.odak(yol, 10.0, dunya=22, desen="bilinen", snr=120.0, tohum=1)
    assert set(o) == {"ekli", "saf", "arama"} and o["arama"] is True
    fark = o["ekli"][1] - o["saf"][1]                          # DM–zaman kademesi
    assert fark.max() > 5.0


def test_grup_rolu_obur_grubu_disarida_birakir():
    from gercek.bilinmeyen_lovell_analiz import _grup_rolu
    rol = np.array(["A", "B", "C", "n3_ters_ekli", "n3_ters_ekli", "katalog", "ileri"])
    grup = np.array(["on", "sinama", "on", "on", "sinama", "sinama", "on"])
    r = _grup_rolu(rol, grup, "on")
    assert list(r) == ["A", "B", "C", "n3_ters_ekli", "diger", "diger", "ileri"]   # kalibrasyon rolleri ortak kalır


def _sahte_is(a):
    k = float(a)
    w = np.full((3, 64, 64), k, np.float32)
    return [("A", "d1", "on", "x", k, w, w, np.nan)]


def test_bloklar_kaldigi_yerden_devam(tmp_path):
    cagri = []

    def sayan(a):
        cagri.append(a)
        return _sahte_is(a)

    tum = list(range(25))
    PL.bloklar_isle(tum, sayan, str(tmp_path), blok=10, isci=0)
    assert len(cagri) == 25 and sorted(os.listdir(tmp_path)) == ["blok_000.npz", "blok_001.npz", "blok_002.npz"]
    os.remove(tmp_path / "blok_001.npz")                          # yarıda kalmış gibi
    cagri.clear()
    yol = PL.bloklar_isle(tum, sayan, str(tmp_path), blok=10, isci=0, birlestir_yol=str(tmp_path / "hepsi.npz"))
    assert cagri == list(range(10, 20))                            # yalnız eksik blok yeniden yapıldı
    V = np.load(yol)
    assert list(V["t_s"]) == [float(i) for i in range(25)] and V["X"].shape == (25, 3, 64, 64)


def test_bloklar_is_parcacigi_havuzu_sirayi_korur(tmp_path):
    """GPU sürümü tek süreçte iş parçacığı havuzuyla çalışır (çoklu süreç yok); çıktı sırası iş sırasıyla aynı."""
    tum = list(range(23))
    yol = PL.bloklar_isle(tum, _sahte_is, str(tmp_path), blok=10, isci=4, havuz="is_parcacigi",
                          birlestir_yol=str(tmp_path / "hepsi.npz"))
    assert list(np.load(yol)["t_s"]) == [float(i) for i in range(23)]


def test_ayna_arama_ters_supurmeyi_bulur_normal_arama_bulmaz():
    """34. dal: zamanda ters çevrilmiş veride donmuş klasik arama negatif DM'li (ters) süpürmeyi bulur; normal arama bulmaz;
    eklemesiz gürültüde ikisi de bayrak kaldırmaz."""
    from gercek import bilinmeyen_tur as BT
    from moduller.rf.modul import RFGeometri
    geo = RFGeometri(7.68e-4, 1732.0 - 3.125 * np.arange(128))
    m = np.ones(128, bool)
    n = int(8.0 / geo.tsamp_s)
    rng = np.random.default_rng(4)
    z = rng.normal(size=(128, n))
    P = BT.desen("ters", (128, n), geo, m, merkez=n // 2, snr=60.0, dm=565.0, tohum=0)
    ag = np.abs(P).sum(0)
    assert not PL._bayrak(z + P, m, geo, ag) and PL._bayrak(z + P, m, geo, ag, ayna=True)
    assert not PL._bayrak(z, m, geo, ag) and not PL._bayrak(z, m, geo, ag, ayna=True)
