"""Tek darbe ayrıştırıcısı, RF imzaları ve modül kancaları: darbe bulunur ve çıkarılır, parametrik yeniden üretim tutarlı,
her bileşen kendi imzasına eşleşir, saf gürültü "gürültü" sayılır, darbe bileşeni önemli sayılır.
Bağlı: moduller.rf.*, sentetik.
"""
import numpy as np
import pytest

from cekirdek.modul_arayuzu import Component, Provenance
from moduller.rf import RFModule
from moduller.rf.arama import tek_darbe_ara
from moduller.rf.ayarlar import KUTU_IZGARASI
from moduller.rf.ayristiricilar.tek_darbe import TekDarbe, tek_darbe_uret
from moduller.rf.imzalar import RF_IMZALARI
from moduller.rf.modul import RFGeometri
from sentetik.ayar import DarbeAyari
from sentetik.uretec import uret
from testler.rf.yardimci import O, ayar, darbe_snr

GEO = RFGeometri(O.tsamp_s, tuple(O.frekanslar_mhz))
FRB = (DarbeAyari("frb", 300.0, 0.04, 30.0, ilk_varis_s=5.0),)


def modul():
    m = RFModule()
    m.geometri = GEO
    return m


def test_single_pulse_found_and_removed():
    x = uret(ayar(darbeler=FRB)).veri[0]
    d = TekDarbe(GEO)
    assert d.applicable(x)[0]
    c = d.extract(x, {})
    assert c.params["dm"] == pytest.approx(300.0, rel=0.05)
    assert abs(c.params["t0_ornek"] - round(5.0 / O.tsamp_s)) <= 2
    gercek = 0.04 / O.tsamp_s
    sira = int(np.argmin(np.abs(np.array(KUTU_IZGARASI) - gercek)))
    assert abs(KUTU_IZGARASI.index(c.params["w_ornek"]) - sira) <= 1
    assert np.array_equal(c.materialize(), tek_darbe_uret(c.params))
    assert darbe_snr(x - c.materialize(), GEO, 300.0, 5.0, 0.04) < 3.0


def test_signatures_match_own_decomposer():
    adlar = {i.name: i for i in RF_IMZALARI}
    assert set(adlar) == {"arka_plan", "rfi_dar", "rfi_genis", "rfi_periyodik", "frb_tek_darbe", "pulsar"}
    c = Component(params={}, provenance=Provenance("tek_darbe", 0, 0, None), data=np.zeros((2, 2)))
    assert adlar["frb_tek_darbe"].match(c) == 1.0 and adlar["rfi_dar"].match(c) == 0.0
    assert modul().signatures() and len(modul().signatures()) == 6


def test_noise_hook():
    m = modul()
    assert m.kalinti_gurultu_mu(uret(ayar()).veri[0]) is True
    assert m.kalinti_gurultu_mu(uret(ayar(darbeler=FRB)).veri[0]) is False


def test_importance_hook():
    m = modul()
    x = uret(ayar(darbeler=FRB)).veri[0]
    c = TekDarbe(GEO).extract(x, {})
    assert m.bilesen_onemi(c, x) >= 20.0
    minik = Component(params={}, provenance=Provenance("dar_parazit", 0, 0, None), data=np.full(x.shape, 1e-6))
    assert m.bilesen_onemi(minik, x) < 1.0


def test_decomposer_order():
    assert [d.name for d in modul().decomposers()] == [
        "dar_parazit", "arka_plan", "genis_parazit_korumali", "periyodik_parazit", "tek_darbe", "pulsar"]
