"""72. dal: temizlenmiş filterbank yazıcısı motorun kendi zincirini (seyreltme, normalleştirme, dünya, Gram-SVD temizlik)
aynen dosyaya yazar; değerlendirme eşik kuralı ve eşleşme. Veri yoksa ilgili testler atlanır. Bağlı: gercek.standart_72.
"""
import os

import numpy as np
import pytest

from gercek import standart_72 as S

KOK = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LOVELL = os.path.join(KOK, "data", "lovell", "acik")
VERI = pytest.mark.skipif(not os.path.exists(os.path.join(LOVELL, "lovell_000.fil")), reason="ham Lovell verisi yok")


def test_nicemle_ve_geri():
    x = np.array([[-7.0, -1.0, 0.0, 0.5, 9.9, 20.0]])
    q = S.nicemle(x)
    assert q.dtype == np.uint8 and q.tolist() == [[0, 80, 96, 104, 254, 255]]
    assert np.allclose(S.nicemle_geri(q[:, 1:4]), [[-1.0, 0.0, 0.5]])


def test_tsamp_degistir():
    import struct
    def s(t):
        b = t.encode()
        return struct.pack("<i", len(b)) + b
    bas = s("HEADER_START") + s("tsamp") + struct.pack("<d", 0.000256) + s("nbits") + struct.pack("<i", 8) + s("HEADER_END")
    yeni = S.tsamp_degistir(bas, 0.000768)
    assert len(yeni) == len(bas) and struct.unpack_from("<d", yeni, yeni.index(b"tsamp") + 5)[0] == 0.000768


def test_rol():
    assert (S.rol(-1), S.rol(33), S.rol(40), S.rol(41), S.rol(44), S.rol(9)) == ("ileri", "T", "T", "C", "C", "diger")


@VERI
def test_temiz_dosya_motor_zinciriyle_ayni(tmp_path):
    from gercek.lovell_ag import _temizle
    from gercek.lovell_deney import dosyalar
    from gercek.pencere_lovell import hazirla
    from gercek.tarama import normallestir, seyrelt
    from gercek.dunya import permutasyon
    from moduller.rf.okuyucu import FilDosyasi
    e = dosyalar()[0]
    hedef = str(tmp_path / "t.fil")
    S.temiz_dosya(e["tam"], 9, hedef)
    t = FilDosyasi(hedef)
    d, geo, u = hazirla(e["tam"])
    assert t.n_kanal == d.n_kanal and abs(t.geometri.tsamp_s - geo.tsamp_s) < 1e-12
    assert t.n_ornek == d.n_ornek // u["seyreltme"]
    # ikinci parça (8 s sonrası): motorun aynı parçadaki temiz verisi
    kendi = int(round(8.0 / geo.tsamp_s))
    from gercek.tarama import ortusme_ornek
    from gercek.lovell_ag import DM_ARALIK
    ovl = ortusme_ornek(geo, DM_ARALIK)
    x = seyrelt(d.parca(kendi * 3, (kendi + ovl) * 3).astype(np.float64), 3)
    z, m = normallestir(x)
    p = permutasyon(z.shape[0], np.flatnonzero(m), 9, True)
    beklenen = _temizle(z[p], m[p], geo)[:, :kendi]
    okunan = S.nicemle_geri(t.parca(kendi, kendi).astype(np.uint8))
    kirpilmamis = np.abs(beklenen) < 5.9
    assert np.max(np.abs(okunan - beklenen)[kirpilmamis]) <= 1 / 32 + 1e-9


def _r(dosya, rol, t, p, yg=0.0, dm=565.0):
    return {"dosya": dosya, "rol": rol, "t_s": t, "puan": p, "yg": yg, "dm": dm}


def test_yontem_esik_bulma_kalibrasyon():
    sureler = {"a": 3600.0}
    ar = {"a": []}
    T = [_r("a", "T", float(i), 0.1 * i) for i in range(10)]                # 8 saat T (8 dünya × 1 sa): izin 8
    C = [_r("a", "C", 1.0, 0.95), _r("a", "C", 2.0, 0.05)]
    ileri = [_r("a", "ileri", 10.0, 0.99), _r("a", "ileri", 20.0, 0.05), _r("a", "ileri", 30.02, 0.95, yg=0.0)]
    liste = [{"dosya": "a", "t_s": 10.03}, {"dosya": "a", "t_s": 20.0}, {"dosya": "a", "t_s": 30.0}]
    d = S.yontem(T + C + ileri, liste, sureler, ar, n_T=8, n_C=4)
    assert abs(d["esik"] - np.nextafter(0.1, np.inf)) < 1e-12               # 9. en yüksek (0.1) hemen üstü
    assert d["T_ustu"] == 8 and d["C_ustu"] == 1
    assert d["_bul"].tolist() == [True, False, True] and d["bulunan"] == 2


def test_yarim_kutu_toleransi():
    sureler, ar = {"a": 3600.0}, {"a": []}
    rows = [_r("a", "T", 1.0, 0.0)] + [_r("a", "ileri", 10.2, 0.9, yg=0.2)]
    d = S.yontem(rows, [{"dosya": "a", "t_s": 10.0}], sureler, ar, n_T=8, n_C=4)
    assert d["bulunan"] == 1


def test_mcnemar_tek_yonlu_sayim():
    a = np.array([1, 1, 1, 1, 1, 0], bool)
    b = np.array([0, 0, 0, 0, 1, 0], bool)
    r = S.karsilastir(a, b)
    assert (r["yalniz_N"], r["yalniz_oteki"]) == (4, 0) and abs(r["P_tek"] - 1 / 16) < 1e-12 and abs(r["P_cift"] - 1 / 8) < 1e-12


F4_VERI = pytest.mark.skipif(not os.path.exists(os.path.join(KOK, "data", "lovell", "ag", "puanlar_lovell_s2.npz")),
                             reason="Lovell puanları yok")


@F4_VERI
def test_eski_dunyalarda_40_dal_sonucu():
    """Değerlendirici, eski dünyalarda (eşik d9–d16 → T, denetim d21–d24 → C) 40. dalı birebir üretir."""
    from gercek.f4_standart import _ortak, maske, satirlar
    sureler, liste, _ = _ortak()
    sat = [r for r in satirlar() if r["kaynak"] == "aday"]
    ar = maske(sat, sureler)
    rol = {"esik": "T", "denetim": "C", "ileri": "ileri"}
    rows = [{"dosya": r["dosya"], "rol": rol[r["rol"]], "t_s": r["t_s"], "puan": r["pA"], "dm": r["dm"]}
            for r in sat if r["rol"] in rol]
    d = S.yontem(rows, liste["sinama"], sureler, ar)
    assert (d["bulunan"], d["T_ustu"], d["C_ustu"]) == (24, 3, 8) and abs(d["esik"] - 0.7119570970535279) < 1e-12
    assert abs(d["p_kalibrasyon"] - 0.0088) < 5e-4


SONUC_VAR = pytest.mark.skipif(not os.path.isfile(os.path.join(KOK, "data", "standart72", "s72_H.csv")),
                               reason="72. dal Colab çıktısı yok")


@SONUC_VAR
def test_matlab_girdisi_72(tmp_path):
    """MATLAB girdisi: N, S, F_a, H_a satırları ve beklenen sayılar; beklenen, degerlendir() ile aynıdır."""
    yol = S.matlab_girdisi(str(tmp_path))
    bek = np.loadtxt(os.path.join(yol, "beklenen_py.csv"), delimiter=",")
    assert bek.shape == (4, 8)           # eşik, bulunan, T_ustu, C_ustu, yalnız_N, yalnız_öteki, P_tek, P_kalibrasyon
    assert tuple(bek[:, 1].astype(int)) == (19, 22, 16, 23)
    for ad in ("N", "S", "F_a", "H_a"):
        x = np.loadtxt(os.path.join(yol, f"{ad}.csv"), delimiter=",")
        assert x.shape[1] == 6 and set(np.unique(x[:, 0])) <= {1, 2, 3}
    assert np.loadtxt(os.path.join(yol, "liste.csv"), delimiter=",").shape == (24, 2)


@VERI
@pytest.mark.parametrize("basamak", ["ham", "maske", "norm"])
def test_merdiven_basamaklari(tmp_path, basamak):
    """74. dal merdiveni: L0 ham (seyreltilmiş, dünya permütasyonu, 8 bite yuvarlanmış), L1 maske (etkin olmayan kanallar
    etkinlerin ortancası), L2 normalleştirme (temizlik yok); L3 (varsayılan) 72. dalın temiz dosyasıyla aynı."""
    from gercek.dunya import permutasyon
    from gercek.lovell_deney import dosyalar
    from gercek.pencere_lovell import hazirla
    from gercek.tarama import normallestir, seyrelt
    from moduller.rf.okuyucu import FilDosyasi
    e = dosyalar()[0]
    d, geo, u = hazirla(e["tam"])
    kendi = int(round(8.0 / geo.tsamp_s))
    from gercek.tarama import ortusme_ornek
    from gercek.lovell_ag import DM_ARALIK
    ovl = ortusme_ornek(geo, DM_ARALIK)
    hedef = str(tmp_path / f"{basamak}.fil")
    S.temiz_dosya(e["tam"], 9, hedef, basamak=basamak)
    okunan = FilDosyasi(hedef).parca(kendi, kendi).astype(np.float64)
    x = seyrelt(d.parca(kendi * 3, (kendi + ovl) * 3).astype(np.float64), 3)
    z, m = normallestir(x)
    p = permutasyon(z.shape[0], np.flatnonzero(m), 9, True)
    if basamak == "norm":
        bek = S.nicemle(np.where(m[p][:, None], z[p], 0.0))[:, :kendi].astype(np.float64)
    else:
        xp = x[p]
        if basamak == "maske":
            xp = np.where(m[p][:, None], xp, np.median(x[m]))
        bek = np.clip(np.round(xp), 0, 255)[:, :kendi]
    assert np.array_equal(okunan, bek)


@VERI
def test_merdiven_l3_varsayilanla_ayni(tmp_path):
    from gercek.lovell_deney import dosyalar
    e = dosyalar()[0]
    a, b = str(tmp_path / "a.fil"), str(tmp_path / "b.fil")
    S.temiz_dosya(e["tam"], 33, a)
    S.temiz_dosya(e["tam"], 33, b, basamak="norm_svd")
    assert open(a, "rb").read() == open(b, "rb").read()
