"""6b yönetici (triyaj): risk sınıfları ve yanlış alarm bütçesinin sınıflara dağıtımı."""
import itertools

import numpy as np

from cekirdek.yonetici import butce_dagit, risk_siniflari


def test_risk_siniflari_oranlar():
    s = risk_siniflari(np.arange(100.0))
    assert (s == 2).sum() == 5 and (s == 1).sum() == 15 and set(s[95:]) == {2}


def test_dagitim_kaba_kuvvetle_ayni_ve_izne_uyar():
    r = np.random.default_rng(0)
    arka = [r.normal(0, 1, 50), r.normal(1.0, 1, 30), r.normal(2, 1, 20)]
    hedef = [r.normal(2.5, 1, 40), r.normal(2.5, 1, 10), r.normal(3, 1, 5)]
    izin = 6
    o = butce_dagit(arka, hedef, izin)
    assert sum(o["izin_sinif"]) <= izin
    for c, a in enumerate(arka):
        assert np.sum(a >= o["esik"][c]) <= o["izin_sinif"][c]
    def bul(m):
        t = [np.inf if mm == 0 and False else (np.sort(a)[::-1][mm] if mm < a.size else -np.inf) for a, mm in zip(arka, m)]
        return sum(int(np.sum(h > tt)) for h, tt in zip(hedef, t))
    en = max(bul(m) for m in itertools.product(range(izin + 1), repeat=3) if sum(m) <= izin)
    assert o["bulunan"] == en and o["bulunan"] >= o["kuresel_bulunan"]


def test_kazanc_yoksa_kuresel():
    a = [np.linspace(0, 1, 40)] * 3
    o = butce_dagit(a, [np.linspace(2.0, 3.0, 10)] * 3, 3)       # hedefler her eşikte zaten yakalanıyor
    assert o["kullan"] == "kuresel" and np.allclose(o["esik"], o["esik"][0])
