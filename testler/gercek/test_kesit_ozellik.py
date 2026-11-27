"""Kesit, darbe ekleme ve aday özellikleri testleri (sentetik .fil üzerinde; gerçek veriye dokunmaz)."""
import numpy as np
import pytest

from gercek.aday_ozellik import OZELLIKLER, aday_ozellikleri
from gercek.kesit import EklenenDarbe, darbe_ekle, hazirla, ham_kesit
from moduller.rf.arama import aday_ara
from moduller.rf.okuyucu import FilDosyasi
from gercek.tarama import dm_listesi
from sentetik.ayar import Olcek, VektorAyari
from sentetik.sigproc import fil_yaz, nicemle
from sentetik.uretec import uret


@pytest.fixture(scope="module")
def dosya(tmp_path_factory):
    o = Olcek("arecibo_kucuk", 64, 8.192e-05, 12.0, f_ust_mhz=1780.78125, f_alt_mhz=980.78125)
    u8, _ = nicemle(uret(VektorAyari(o, 9)).veri[0])
    u8[53:] = 0  # alt 11 kanal sıfır (gerçek verideki gibi)
    yol = str(tmp_path_factory.mktemp("k") / "k.fil")
    fil_yaz(yol, u8, {"nchans": 64, "nbits": 8, "nifs": 1, "tsamp": o.tsamp_s, "fch1": o.fch1_mhz,
                      "foff": o.foff_mhz, "tstart": 57644.0})
    return FilDosyasi(yol)


def test_ters_kesit_ileri_kesitin_tersi(dosya):
    x, geo = ham_kesit(dosya, 2.0, 5.0)
    zi, mi = hazirla(x, geo, "ileri")
    zt, mt = hazirla(x, geo, "ters")
    assert np.array_equal(mi, mt) and np.allclose(zt, zi[:, ::-1])
    assert not mi[53:].any() and mi[:53].all()


def _eklenmis(dosya, dm=560.0, snr=20.0):
    x, geo = ham_kesit(dosya, 2.0, 7.0)
    d = EklenenDarbe(dm=dm, merkez_ornek=2000, w_s=0.003, f_merkez_mhz=1500.0, fwhm_mhz=400.0, snr=snr)
    z, m = hazirla(x, geo, "ters", ekle=d)
    return z, m, geo, d


def test_eklenen_darbe_aramada_bulunur(dosya):
    z, m, geo, d = _eklenmis(dosya)
    ad = [a for a in aday_ara(z, geo, dm_listesi(geo, m), esik=8.0, kanal_maske=m)
          if abs(a.t0_ornek + a.w_ornek / 2 - d.merkez_ornek) < 10]
    assert len(ad) == 1 and abs(ad[0].dm - 560) < 5 and 12 < ad[0].snr < 30


def test_darbe_ekle_hedef_snr(dosya):
    x, geo = ham_kesit(dosya, 2.0, 7.0)
    z, m = hazirla(x, geo, "ileri")
    p = darbe_ekle(np.zeros_like(z), geo, m, EklenenDarbe(560.0, 2000, 0.003, 1500.0, 400.0, 15.0))
    assert p[~m].sum() == 0 and p.sum() > 0


def test_ozellikler_darbe_ve_parazit_ayrisir(dosya):
    z, m, geo, d = _eklenmis(dosya, snr=25.0)
    ad = max(aday_ara(z, geo, dm_listesi(geo, m), esik=8.0, kanal_maske=m), key=lambda a: a.snr)
    f_d = dict(zip(OZELLIKLER, aday_ozellikleri(z, m, geo, ad.dm, ad.t0_ornek, ad.w_ornek)))
    x, geo = ham_kesit(dosya, 2.0, 7.0)
    zp, mp = hazirla(x, geo, "ileri")
    zp[mp, 3000:3005] += 3.0  # sıfır-DM geniş bant patlama
    f_p = dict(zip(OZELLIKLER, aday_ozellikleri(zp, mp, geo, 560.0, 3000, 5)))
    assert all(np.isfinite(v) for v in list(f_d.values()) + list(f_p.values()))
    assert f_d["dm_egri_30"] < 0.6 and f_p["dm_egri_30"] > f_d["dm_egri_30"]
    assert "sifir_dm" not in OZELLIKLER  # ZDMF sonrası anlamsız (gerçek veride hep 0 çıktı)


def test_hazirla_yontem_parametresi():
    """12. dal: hazirla yöntem alır; varsayılan zdmf (eski sonuçlar aynen), svd_prizma farklı ve maskeli kanal 0."""
    from gercek.kesit import hazirla
    from kiyas.yontemler import YONTEMLER
    from gercek.tarama import normallestir
    from moduller.rf.modul import RFGeometri
    rng = np.random.default_rng(9)
    geo = RFGeometri(655.36e-6, tuple(np.linspace(1774.5, 1150.0, 32)))
    x = rng.normal(size=(32, 3000)) + 3 * np.sin(np.linspace(0, 30, 3000))[None, :] + 50
    x[-3:] = 0.0
    z0, m0 = hazirla(x, geo, "ileri")
    z1, m1 = hazirla(x, geo, "ileri", yontem="zdmf")
    z2, _ = hazirla(x, geo, "ileri", yontem="svd_prizma")
    zn, mn = normallestir(x)
    beklenen = np.asarray(YONTEMLER["svd_prizma"](zn, geo))
    beklenen[~mn] = 0.0
    assert np.array_equal(z0, z1) and np.array_equal(m0, m1)
    assert np.allclose(z2, beklenen) and not np.allclose(z2, z0) and np.all(z2[~m1] == 0)
