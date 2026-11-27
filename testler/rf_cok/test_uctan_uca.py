"""Çok hüzmeli uçtan uca: çekirdek döngüsü + RFCokHuzmeModule. Örtüşme vektörü → `rfi_ortak` ve `frb_cok_huzme`;
saf gürültüde aday yok; korunum geçer (döngü son denetimi).
Bağlı: cekirdek, moduller.rf_cok, sentetik.
"""
from cekirdek.dongu import LoopConfig, run
from cekirdek.puanlayici import RuleBasedScorer
from moduller.rf_cok.modul import RFCokHuzmeModule
from sentetik.ayar import DarbeAyari
from testler.rf_cok.yardimci import ayar, diske


def calistir(d):
    m = RFCokHuzmeModule()
    return run(m, m.read(d), RuleBasedScorer(), LoopConfig(budget=10))


def turler(res):
    return [max(c.distribution, key=c.distribution.get) for c in res.store.all()]


def test_overlap_vector(tmp_path):
    d, _ = diske(tmp_path, ayar(n=3, ortusme=True, darbeler=(DarbeAyari("frb", 300.0, 0.04, 30.0, ilk_varis_s=4.0),)))
    t = turler(calistir(d))
    assert "rfi_ortak" in t and "frb_cok_huzme" in t, t


def test_pure_noise(tmp_path):
    d, _ = diske(tmp_path, ayar(n=3))
    assert calistir(d).store.all() == []
