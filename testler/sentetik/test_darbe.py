"""Gürültü ve darbe katmanı testleri: dedispersiyonla hizalanma, akı korunumu, temiz veride S/N geri kazanımı,
pencereyi aşan izde hata, tayf indisi ve saçılma, birim gürültü.
Bağlı: sentetik.katmanlar.gurultu, sentetik.katmanlar.darbe, sentetik.olcum.
"""
import numpy as np
import pytest

from sentetik.ayar import DarbeAyari, Olcek, VektorAyari
from sentetik.katmanlar.darbe import darbeler
from sentetik.katmanlar.gurultu import beyaz
from sentetik.olcum import dedisperse, kutu_snr

O = Olcek("t", 64, 1.024e-3, 10.0)


def tiny(dm=100.0, w=0.04, snr=42.4, **darbe_kw):
    return VektorAyari(O, 3, darbeler=(DarbeAyari("frb", dm, w, snr, ilk_varis_s=4.0, **darbe_kw),))


def zeros():
    return np.zeros((1, O.n_kanal, O.n_ornek))


def test_dedispersed_pulse_aligns():
    a = tiny()
    d, _ = darbeler(zeros(), a)
    s = dedisperse(d[0], 100.0, O.frekanslar_mhz, O.tsamp_s)
    tepe = np.flatnonzero(s > 0.5 * s.max())
    assert tepe[0] == pytest.approx(4.0 / O.tsamp_s, abs=2)


def test_fluence_conserved_per_channel():
    a = tiny(dm=1000.0)
    d, g = darbeler(zeros(), a)
    A = g["darbeler"][0]["kanal_genligi"]
    assert np.allclose(d[0].sum(axis=1), A * 0.04 / O.tsamp_s, rtol=1e-9)


def test_snr_recovered_on_clean_data():
    a = tiny()
    n, _ = beyaz(zeros(), a)
    p, _ = darbeler(zeros(), a)
    s = dedisperse((n + p)[0], 100.0, O.frekanslar_mhz, O.tsamp_s)
    w = int(round(0.04 / O.tsamp_s))
    assert kutu_snr(s, int(round(4.0 / O.tsamp_s)) + w // 2, w) == pytest.approx(42.4, rel=0.10)


def test_sweep_past_window_raises():
    a = VektorAyari(O, 3, darbeler=(DarbeAyari("frb", 3000.0, 0.04, 10.0, ilk_varis_s=9.0),))
    with pytest.raises(ValueError):
        darbeler(zeros(), a)


def test_spectral_index_and_scattering_preserve_fluence():
    a = tiny(dm=0.0, tayf_indisi=-1.5, sacilma_s=0.02)
    d, g = darbeler(zeros(), a)
    A = g["darbeler"][0]["kanal_genligi"]
    f = O.frekanslar_mhz
    spec = (f / f[0]) ** -1.5
    spec = spec / spec.mean()
    assert np.allclose(d[0].sum(axis=1), A * spec * 0.04 / O.tsamp_s, rtol=1e-9)
    # saçılma alt kanalda kuyruğu uzatır: alt kanalın son sıfır olmayan örneği üst kanalınkinden sonra
    assert np.flatnonzero(d[0, -1])[-1] > np.flatnonzero(d[0, 0])[-1]


def test_dizi_and_pulsar_counts():
    a = VektorAyari(Olcek("t", 16, 1.024e-3, 60.0), 1, darbeler=(DarbeAyari("dizi", 100, 0.04, 20),))
    _, g = darbeler(np.zeros((1, 16, a.olcek.n_ornek)), a)
    assert g["darbeler"][0]["varis_s"] == pytest.approx([1, 9, 17, 25, 33, 41])
    p = VektorAyari(O, 1, darbeler=(DarbeAyari("pulsar", 50, 0.01, 20, periyot_s=0.7),))
    _, gp = darbeler(zeros(), p)
    assert len(gp["darbeler"][0]["varis_s"]) >= 12


def test_noise_unit_sigma():
    n, g = beyaz(zeros(), tiny())
    assert abs(n.std() - 1.0) < 0.01 and g["sigma"] == 1.0


def test_pulsar_son_darbe_sinirda_hata_vermez():
    """Gerileme (7. dal): pulsar döngüsü 't + iz <= süre' diyordu, taşma denetimi yuvarlama payıyla 1-2 örnek daha
    katıydı; sınırdaki son darbe hata veriyordu. Artık döngü aynı ölçütü kullanır, sığmayan darbe eklenmez."""
    from sentetik.fizik import dm_gecikme_s, kanal_ici_yayilma_s
    f = O.frekanslar_mhz
    dm, w = 186.77, 0.004
    iz_s = (dm_gecikme_s(dm, f, f[0])[-1] / O.tsamp_s + w / O.tsamp_s
            + kanal_ici_yayilma_s(dm, O.foff_mhz, f)[-1] / O.tsamp_s) * O.tsamp_s
    ilk = O.sure_s - iz_s - 0.2 * O.tsamp_s  # eski döngüye göre sığar, denetime göre taşar
    a = VektorAyari(O, 3, darbeler=(DarbeAyari("pulsar", dm, w, 20.0, periyot_s=100.0, ilk_varis_s=ilk),))
    delta, kayit = darbeler(zeros(), a)
    assert kayit["darbeler"][0]["varis_s"] == []
