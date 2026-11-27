"""30. dal Aşama 2 testleri: türden bağımsız çok ölçekli pencere temsili (dağıtılmamış ham dinamik tayf; 0.1 / 0.5 / 2 s
ölçekleri, 64 × 64). Biçim, sağlam ölçekleme, ölü kanalların sıfır kalması, uzun sinyalin büyük ölçekte görünmesi, farklı
kanal sayılarının 64 satıra indirilmesi, kenarda sıfır dolgu. Bağlı: gercek.pencere.
"""
import numpy as np
import pytest

from gercek import pencere as P


@pytest.fixture
def geo():
    from moduller.rf.modul import RFGeometri
    return RFGeometri(6.5536e-4, 1774.53125 - 12.5 * np.arange(64))


def test_bicim_ve_olcekleme(geo):
    rng = np.random.default_rng(0)
    z = rng.normal(size=(64, 12000))
    m = np.ones(64, bool)
    m[53:] = False
    z[~m] = 0
    w = P.cok_olcekli(z, m, geo, merkez=6000)
    assert w.shape == (3, 64, 64) and w.dtype == np.float32
    for k in range(3):
        a = w[k][:53]
        assert abs(np.median(a)) < 0.2 and 0.7 < 1.4826 * np.median(np.abs(a - np.median(a))) < 1.3
    assert np.all(w[:, 53:] == 0)


def test_uzun_ton_buyuk_olcekte_gorunur(geo):
    rng = np.random.default_rng(1)
    z = rng.normal(size=(64, 12000))
    m = np.ones(64, bool)
    n = int(0.2 / geo.tsamp_s)
    z[20, 6000 - n // 2:6000 + n // 2] += 1.0          # 0.2 s'lik dar bant ton (örnek başına zayıf)
    w = P.cok_olcekli(z, m, geo, merkez=6000)
    satir = w[2][20]                                    # 2 s ölçeği, ton kanalı
    assert satir[28:36].mean() > 3.0 > np.abs(np.delete(satir, range(26, 38))).mean() + 1.5
    assert w[0][20].mean() > 1.0                         # 0.1 s: kutu 2 örnek → +1·√2 ≈ 1.41 (pencerenin tamamı tonda)


def test_kanal_sayisi_64e_indirilir_ve_kenar_dolgu():
    from moduller.rf.modul import RFGeometri
    g = RFGeometri(2.56e-4, 1732.0 - 0.5 * np.arange(672))
    rng = np.random.default_rng(2)
    z = rng.normal(size=(672, 3000))
    w = P.cok_olcekli(z, np.ones(672, bool), g, merkez=100)       # sol kenar: 2 s penceresi taşar
    assert w.shape == (3, 64, 64) and np.all(np.isfinite(w))
    assert np.all(w[2][:, :10] == 0)                               # pencerenin veri dışındaki kısmı sıfır


def test_pencere_merkezleri():
    c = P.merkezler(n_ornek=12207, tsamp_s=6.5536e-4, adim_s=2.0, kenar_s=1.0)
    assert len(c) == 3 and c[0] == int(round(1.0 / 6.5536e-4))
    assert all(b - a == int(round(2.0 / 6.5536e-4)) for a, b in zip(c, c[1:]))


# ---------------------------------------------------------------- Aşama 2 analizi (sentetik puanlarla)


def test_ae_analiz_karar_sentetik():
    from gercek.bilinmeyen_ae_analiz import karar, p_degerleri
    rng = np.random.default_rng(0)
    rol = np.array(["A"] * 200 + ["B"] * 3600 + ["C"] * 1200 + ["katalog"] * 20
                   + [f"n3_{t}_{a}" for t in ("trombon", "dizi", "ters", "ton", "bilinen") for a in ("ekli", "saf") for _ in range(10)])
    n = len(rol)
    puan = {k: rng.normal(size=n) for k in ("e", "l", "d")}
    yuksek = (rol == "katalog") | np.char.endswith(rol.astype(str), "_ekli")
    puan["l"][yuksek] += 8.0                                                  # tuhaf pencereler yerel puanda belirgin
    etiket = np.array([f"0:{int(r.startswith('n3_bilinen'))}" if r.startswith("n3_") else "x" for r in rol])
    p = p_degerleri(puan, rol)
    assert 0 < p.min() and p.max() <= 1
    k = karar(puan, rol, etiket)
    assert k["N2"]["bulunan"] == 20 and k["N3"]["bilinmeyen_nk"] == 40
    assert k["N3"]["yalniz_nk"] == 40 and k["N3"]["mcnemar_p"] < 1e-6       # arama yalnız "bilinen"i buluyordu
    assert k["N1"]["p"] > 0.01


# ---------------------------------------------------------------- Aşama 3: DM–zaman kademesi (negatif DM dahil)


def test_dmt_kademesi_pozitif_ve_negatif_dm(geo):
    from gercek import bilinmeyen_tur as BT
    m = np.ones(64, bool)
    m[53:] = False
    rng = np.random.default_rng(5)
    for tur, isaret in (("bilinen", 1), ("ters", -1)):
        z = rng.normal(size=(64, 12000))
        z[~m] = 0
        if tur == "bilinen":
            Pt = BT._darbe(geo, m, 4000, 565.0, 0.003, float(np.mean(geo.f[m])), 2 * float(np.ptp(geo.f[m])), 12000)
            Pt = Pt * (60.0 / np.sqrt(np.sum(Pt ** 2)))
        else:
            Pt = BT.desen("ters", (64, 12000), geo, m, merkez=4000, snr=60.0, dm=565.0, tohum=0)
        merkez = P.dmt_merkezi(Pt, m, geo)
        w = P.dmt_cok_olcekli(P.dm_serileri(z + Pt, m, geo), geo, merkez)
        assert w.shape == (3, 64, 64)
        satir, sutun = np.unravel_index(np.argmax(w[1]), w[1].shape)    # 0.5 s ölçeği
        dm = P.DMT_DM[::-1][satir]                                          # üst satır büyük DM
        assert np.sign(dm) == isaret and abs(abs(dm) - 565) < 80
        assert abs(sutun - 32) <= 3                                          # pencere tepe zamanına ortalı


def test_a3_analiz_iki_kademe_ve_egri():
    from gercek.bilinmeyen_a3_analiz import birlesik_p, egri_ve_karar
    rng = np.random.default_rng(1)
    turler = ("trombon", "dizi", "ters", "ton", "bilinen")
    snrler = (15.0, 30.0, 60.0, 120.0)
    rol = ["A"] * 300 + ["B"] * 3600 + ["C"] * 1200 + ["katalog"] * 10
    snr = [np.nan] * len(rol)
    for t in turler:
        for s in snrler:
            for a in ("ekli", "saf"):
                rol += [f"n3_{t}_{a}"] * 10
                snr += [s] * 10
    rol, snr = np.array(rol), np.array(snr)
    n = len(rol)
    X = {k: rng.normal(size=n) for k in ("e", "l", "d")}
    Y = {k: rng.normal(size=n) for k in ("e", "l", "d")}
    ekli = np.char.endswith(rol.astype(str), "_ekli")
    Y["l"][ekli & (snr >= 30)] += 9.0                       # DM–zaman kademesi parlak eklemeleri görür
    X["l"][ekli & (rol == "n3_ton_ekli")] += 9.0            # ham kademe yalnız tonu görür
    etiket = np.array(["0:0" if r.startswith("n3_") else "x" for r in rol])
    p = birlesik_p({"X": X, "Y": Y}, rol)
    assert p["birlesik"].shape == (n,) and np.all(p["birlesik"] <= 1)
    k = egri_ve_karar(p, rol, etiket, snr)
    e = k["egri"]["birlesik"]
    assert e["ton"]["15"] == 10 and e["trombon"]["15"] == 0 and e["trombon"]["30"] == 10
    assert k["N3"]["bilinmeyen_nk"] == 40 and k["N3"]["mcnemar_p"] < 1e-6     # S/N 30'da arama hiçbirini bulmadı
    assert k["N1"]["p"] > 0.01
