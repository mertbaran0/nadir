"""2a tür tanıma: Kepler ve BL modüllerinin tanıyıcıları, varsayılan kayıt defteri, tuzak dosyalarda "bilinmiyor"."""
import glob
import os

import numpy as np
import pytest

KOK = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def _kepler_fits(yol, teleskop="Kepler", n=2000, tohum=0):
    from astropy.io import fits
    r = np.random.default_rng(tohum)
    t = np.arange(n) * 0.0204 + 120.0
    f = 1e5 * (1 + 1e-3 * r.normal(size=n))
    q = np.zeros(n, np.int32)
    q[::97] = 1
    h0 = fits.PrimaryHDU()
    h0.header.update(TELESCOP=teleskop, OBJECT="KIC 1234567", KEPLERID=1234567, QUARTER=3, MODULE=7)
    cols = [fits.Column(name=a, format="D", array=v) for a, v in
            (("TIME", t), ("PDCSAP_FLUX", f), ("SAP_FLUX", f), ("MOM_CENTR1", r.normal(size=n)),
             ("MOM_CENTR2", r.normal(size=n)))] + [fits.Column(name="SAP_QUALITY", format="J", array=q)]
    h1 = fits.BinTableHDU.from_columns(cols, name="LIGHTCURVE")
    fits.HDUList([h0, h1]).writeto(yol)
    return yol


def test_kepler_tanir_ve_tess_tanimaz(tmp_path):
    from moduller.isik.modul import KeplerModulu
    m = KeplerModulu()
    assert m.recognize(_kepler_fits(str(tmp_path / "k_llc.fits"))).score >= 0.9
    assert m.recognize(_kepler_fits(str(tmp_path / "t.fits"), teleskop="TESS")).score == 0.0
    (tmp_path / "x.fits").write_bytes(os.urandom(4000))
    assert m.recognize(str(tmp_path / "x.fits")).score == 0.0


def test_kepler_okur_ve_korunum(tmp_path):
    from moduller.isik.modul import KeplerModulu
    m = KeplerModulu()
    e = m.read(_kepler_fits(str(tmp_path / "k_llc.fits")))
    assert e.meta["kic"].value == 1234567 and e.meta["ceyrek"].value == 3
    x = np.asarray(e.payload)
    assert x.size == 2000 - len(range(0, 2000, 97))            # kalite ≠ 0 kadanslar dışarıda (kayıp yazılı)
    assert any("kalite" in k.description for k in e.loss_record)
    d = m.decomposers()[0]
    c = d.extract(x, d.param_grid()[0])
    r = m.subtract(x, c)
    assert np.abs(m.combine([c], r) - x).max() <= 1e-9


def test_bl_tuzak_ve_gercek():
    from moduller.bl.modul import BLModulu
    import tempfile
    m = BLModulu()
    with tempfile.NamedTemporaryFile(suffix=".h5", delete=False) as f:
        f.write(os.urandom(5000))
    assert m.recognize(f.name).score == 0.0
    os.unlink(f.name)
    gercek = sorted(glob.glob(os.path.join(KOK, "data", "bl", "indirilen", "*.h5")))
    if not gercek:
        pytest.skip("BL verisi yok")
    r = m.recognize(gercek[0])
    assert r.score >= 0.9, r.reason


def test_varsayilan_kayit_ve_bilinmiyor(tmp_path):
    from moduller.kayit import varsayilan_kayit
    kd = varsayilan_kayit()
    adlar = {mm.name for mm in kd.modules}
    assert {"rf", "parcacik_iki_muon", "bl", "isik_kepler"} <= adlar
    (tmp_path / "not.txt").write_text("merhaba")
    assert kd.recognize(str(tmp_path / "not.txt")).status == "unknown_low"
    (tmp_path / "c.csv").write_text("Run,Event,E1,px1,py1,pz1,Q1,E2,px2,py2,pz2,Q2,M\n1,2,3,4,5,6,1,7,8,9,1,-1,3.1\n")
    assert kd.recognize(str(tmp_path / "c.csv")).module.name == "parcacik_iki_muon"
    assert kd.recognize(_kepler_fits(str(tmp_path / "k_llc.fits"))).module.name == "isik_kepler"


def test_arayuz_tanisi_cekirdek_kaydini_kullanir(tmp_path):
    from arayuz import motor
    t = motor.tani(_kepler_fits(str(tmp_path / "k_llc.fits")))
    assert t["cekirdek"]["modul"] == "isik_kepler" and t["tur"] == "isik_kepler"
    (tmp_path / "x.txt").write_text("merhaba")
    t2 = motor.tani(str(tmp_path / "x.txt"))
    assert t2["tur"] == "bilinmiyor" and t2["cekirdek"]["durum"] == "unknown_low"
