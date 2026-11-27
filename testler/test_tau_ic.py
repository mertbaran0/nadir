"""48. dal: grup içi τ² (basamak bölmesi ve ON/OFF grupları) ve iki aşamalı havuz testleri."""
import numpy as np

from cekirdek.zaman_degisim import EN_AZ, _basamak_coklu_ic, basamak, dl_tau2, sina, tau2_grup
from moduller.bl.cadence import GERCEK, etiket_z, iki_asama


def _naif(y, se):
    E, en = len(y), None
    for c in range(EN_AZ, E - EN_AZ + 1):
        t2 = tau2_grup([y[:c], y[c:]], [se[:c], se[c:]])
        w = 1 / (se ** 2 + t2)
        m1, m2 = (w[:c] * y[:c]).sum() / w[:c].sum(), (w[c:] * y[c:]).sum() / w[c:].sum()
        z2 = (m1 - m2) ** 2 / (1 / w[:c].sum() + 1 / w[c:].sum())
        if en is None or z2 > en[0]:
            en = (z2, c, t2)
    return en


def test_tau2_grup_tek_grupta_dl():
    rng = np.random.default_rng(0)
    y, se = rng.normal(0, 1, 12), rng.uniform(0.2, 0.6, 12)
    assert abs(tau2_grup([y], [se]) - dl_tau2(y, se)) < 1e-12


def test_basamak_ic_naifle_ayni():
    rng = np.random.default_rng(1)
    for _ in range(20):
        y, se = rng.normal(0, 1, 20), rng.uniform(0.1, 0.5, 20)
        y[9:] += rng.normal(0, 2)
        S, c, t2 = _basamak_coklu_ic(y[None], se[None])
        z2, cn, t2n = _naif(y, se)
        assert abs(S[0] - z2) < 1e-9 and c[0] == cn and abs(t2[0] - t2n) < 1e-12


def test_ic_degisimi_sacilma_saymaz():
    rng = np.random.default_rng(2)
    se = np.full(20, 0.1)
    y = rng.normal(0, 0.1, 20)
    y[10:] += 1.0
    S_dl, _ = basamak(y, se, dl_tau2(y, se))
    S_ic = _basamak_coklu_ic(y[None], se[None])[0][0]
    assert S_ic > 5 * S_dl


def test_sina_varsayilan_degismedi_ve_ic_gecerli():
    rng = np.random.default_rng(3)
    y, se = rng.normal(0, 1, 20), np.full(20, 1.0)
    a = sina(y, se, np.random.default_rng(9))
    b = sina(y, se, np.random.default_rng(9), tau="dl")
    assert a == b
    c = sina(y, se, np.random.default_rng(9), tau="ic")
    assert 0 < c["p"] <= 1 and c["tau2"] >= 0


def test_etiket_z_ic_naif():
    rng = np.random.default_rng(4)
    Y, SE = rng.normal(0, 1, (30, 6)), rng.uniform(0.1, 0.5, (30, 6))
    z = etiket_z(Y, SE, GERCEK, tau="ic")
    on = np.array([0, 2, 4]); off = np.array([1, 3, 5])
    for b in range(30):
        t2 = tau2_grup([Y[b, on], Y[b, off]], [SE[b, on], SE[b, off]])
        w = 1 / (SE[b] ** 2 + t2)
        m1, m2 = (w[on] * Y[b, on]).sum() / w[on].sum(), (w[off] * Y[b, off]).sum() / w[off].sum()
        assert abs(z[b] - (m1 - m2) / np.sqrt(1 / w[on].sum() + 1 / w[off].sum())) < 1e-9


def test_iki_asama_guclu_bandi_havuzdan_cikarir():
    rng = np.random.default_rng(5)
    z0 = rng.normal(0, 1, (500, 18))
    z = rng.normal(0, 1, 500)
    z[0], z[1] = 50.0, 6.0
    z0[0] = 40.0                       # güçlü bandın alternatifleri kuyruğu şişirir
    p, r = iki_asama(z, z0, 0.10)
    assert r[0] and r[1]
