"""28. dal testleri: güvenilmeyen arşivin açılmadan listelenmesi ve yalnız düz .fil dosyalarının sabit adlarla çıkarılması,
darbe listesi ayrıştırma, başlıktan uyarlama kuralları (seyreltme, kanal indirme), dosya taraması (dispers darbe bulunur,
sıfır dünyada toplanamaz). Bağlı: gercek.lovell, sentetik.sigproc.
"""
import io
import os
import tarfile

import numpy as np
import pytest

from gercek import lovell as L


def _fil(yol, n_k=128, ts=6.4e-5, sure_s=12.0, darbe_t=None, dm=560.0, fch1=1532.0, foff=-3.0):
    from sentetik.fizik import dm_gecikme_s
    from sentetik.sigproc import fil_yaz
    n = int(sure_s / ts)
    f = fch1 + foff * np.arange(n_k)
    rng = np.random.default_rng(2)
    x = rng.normal(100.0, 10.0, size=(n_k, n))
    if darbe_t is not None:
        gec = dm_gecikme_s(dm, f, f[0])
        for c in range(n_k - 8):
            b = int((darbe_t + gec[c]) / ts)
            if b + 60 < n:
                x[c, b:b + 60] += 20.0
    u8 = np.clip(np.round(x), 0, 255).astype(np.uint8)
    u8[n_k - 8:] = 0                                    # alt kanallar ölü
    fil_yaz(str(yol), u8, {"nchans": n_k, "nbits": 8, "nifs": 1, "tsamp": ts, "fch1": fch1, "foff": foff, "tstart": 58000.0})
    return str(yol)


# ---------------------------------------------------------------- arşiv güvenliği


def _tar(yol, tmp_path):
    with tarfile.open(yol, "w") as t:
        for ad, veri in (("a/b/ilk.fil", b"HEADER" * 10), ("../kotu.fil", b"x" * 5), ("not.txt", b"t")):
            bi = tarfile.TarInfo(ad)
            bi.size = len(veri)
            t.addfile(bi, io.BytesIO(veri))
        s = tarfile.TarInfo("baglanti.fil")
        s.type = tarfile.SYMTYPE
        s.linkname = "/etc/passwd"
        t.addfile(s)


def test_arsiv_acmadan_listelenir(tmp_path):
    yol = str(tmp_path / "a.tar")
    _tar(yol, tmp_path)
    l = L.arsiv_listele(yol)
    assert [x["ad"] for x in l] == ["a/b/ilk.fil", "../kotu.fil", "not.txt", "baglanti.fil"]
    assert [x["tur"] for x in l] == ["dosya", "dosya", "dosya", "baglanti"]
    assert not os.path.exists(tmp_path / "a")                       # listelemek çıkarmaz


def test_guvenli_ac_yalniz_duz_fil_sabit_adla(tmp_path):
    yol = str(tmp_path / "a.tar")
    _tar(yol, tmp_path)
    hedef = tmp_path / "acik"
    es = L.guvenli_ac(yol, str(hedef))
    assert [e["ozgun_ad"] for e in es] == ["a/b/ilk.fil", "../kotu.fil"]
    assert sorted(os.listdir(hedef)) == ["eslesme.json", "lovell_000.fil", "lovell_001.fil"]
    assert not os.path.exists(tmp_path / "kotu.fil")                # arşivdeki ada güvenilmez
    assert open(hedef / "lovell_000.fil", "rb").read() == b"HEADER" * 10


# ---------------------------------------------------------------- liste ve uyarlama


def test_liste_oku(tmp_path):
    p = tmp_path / "l.txt"
    p.write_text("# dosya zaman\nburst_001.fil 3.250\nburst_002.fil,  10.5\n\nburst_003.fil\t0.75\n", "utf-8")
    l = L.liste_oku(str(p))
    assert l == [{"dosya": "burst_001.fil", "t_s": 3.25}, {"dosya": "burst_002.fil", "t_s": 10.5}, {"dosya": "burst_003.fil", "t_s": 0.75}]


@pytest.mark.parametrize("nchans,ts,k,cikis", [(64, 8.192e-5, 8, 64), (1024, 6.4e-5, 10, 64), (336, 2.56e-4, 3, 56), (40, 1e-3, 1, 40)])
def test_uyarlama_kurallari(nchans, ts, k, cikis):
    u = L.uyarlama(nchans, ts)
    assert u["seyreltme"] == k and u["kanal_cikis"] == cikis and u["kanal_kat"] * cikis == nchans


def test_kanal_indir_ortalama():
    x = np.arange(12, dtype=float).reshape(6, 2)
    y = L.kanal_indir(x, 3)
    assert y.shape == (2, 2) and np.allclose(y[0], [2.0, 3.0])


# ---------------------------------------------------------------- tarama


def test_tara_dosya_darbe_ve_sifir_dunya(tmp_path):
    yol = _fil(tmp_path / "d.fil", darbe_t=5.0)
    r = L.tara_dosya(yol, esik=6.0)
    yakin = [a for a in r["adaylar"] if abs(a["t_s"] - 5.0) < 0.1 and 540 <= a["dm"] <= 600]
    assert yakin and max(a["snr"] for a in yakin) > 10
    assert r["sure_s"] > 11 and r["kanal_cikis"] == 64 and r["aktif"] == 60
    s = L.tara_dosya(yol, esik=6.0, dunya=21)
    ys = [a for a in s["adaylar"] if abs(a["t_s"] - 5.0) < 0.1 and 540 <= a["dm"] <= 600]
    assert not ys or max(a["snr"] for a in ys) < 0.5 * max(a["snr"] for a in yakin)


# ---------------------------------------------------------------- Ek 1: dağılma sınırlı kanal kuralı


def test_dagilma_kurali_kanal_kati():
    # Lovell: 0.5 MHz kanal, alt frekans 1332 MHz, seyreltilmiş örnekleme 0.768 ms → ortalama yok
    assert L.dagilma_kanal_kati(800, 0.5, 1332.0, 0.768e-3) == 1
    # Arecibo benzeri kaba kanal: 12.5 MHz zaten sınırı aşıyor → yine 1 (indirilmez)
    assert L.dagilma_kanal_kati(64, 12.5, 1124.5, 0.655e-3) == 1
    # ince kanal: 0.05 MHz, 1400 MHz → birkaç kanal birleştirilebilir, sonuç böleni olmalı
    k = L.dagilma_kanal_kati(1024, 0.05, 1400.0, 0.768e-3)
    assert k > 1 and 1024 % k == 0
    from sentetik.fizik import K_DM
    smear = 2 * K_DM * 650.0 * (0.05 * k) / 1400.0 ** 3      # Δt ≈ 2·K·DM·Δf / f³ (s, MHz)
    assert smear <= 2 * 0.768e-3 + 1e-12


def test_tara_dosya_kanal_kati_secimi(tmp_path):
    yol = _fil(tmp_path / "e.fil", n_k=128, sure_s=9.0, darbe_t=4.0, foff=-0.5, fch1=1500.0)
    r = L.tara_dosya(yol, esik=6.0, kanal_kural="dagilma")
    assert r["kanal_kat"] == 1 and r["kanal_cikis"] == 128
    assert any(abs(a["t_s"] - 4.0) < 0.1 for a in r["adaylar"])
