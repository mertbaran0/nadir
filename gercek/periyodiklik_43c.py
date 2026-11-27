"""43c koşucusu (ön kayıt docs/superpowers/specs/2026-11-25-periyodiklik-43c-onkayit.md): P1–P3 yerelde 6 süreçle, düşük
öncelikte; birleştirme "simetrik" işçi başlatıcısında ayarlanır (sys.argv'ye bağlı değil) ve her sonuçta denetlenir.
Çıktı data/periyodiklik/p43c/<kapı>_<tohum>.json (kayıt başına bir dosya, 43b ile aynı biçim); özet: py -I araclar/p43_degerlendir.py data/periyodiklik/p43c ozet_43c.
Ayrıca `matlab` kipi: simetrik birleştirme için MATLAB girdisi. Bağlı: gercek.periyodiklik, cekirdek.birlesik_p.
"""
import json
import os
import sys

import numpy as np

KOK = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, KOK)
import gercek.periyodiklik as P  # noqa: E402

CIKTI = os.path.join(KOK, "data", "periyodiklik", "p43c")
TOHUM = {"P1": (23000, 200), "P2": (25000, 100), "P3": (27000, 50)}


def _ini():
    try:
        import ctypes
        ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(), 0x4000)
    except Exception:
        pass
    P.BIRLESTIRME = "simetrik"


def _is(a):
    k, t = a
    r = {"P1": P.p1_bir, "P2": P.p2_bir, "P3": P.p3_bir}[k](t)
    assert r["birlestirme"] == "simetrik"
    return k, t, r


def kapilar():
    from multiprocessing import Pool
    isler = [(k, b + i) for k, (b, n) in TOHUM.items() for i in range(n)]
    os.makedirs(CIKTI, exist_ok=True)
    from araclar.surec import surec_sayisi
    with Pool(surec_sayisi(), initializer=_ini) as h:
        for j, (k, t, r) in enumerate(h.imap_unordered(_is, isler, chunksize=1)):
            with open(os.path.join(CIKTI, f"{k}_{t}.json"), "w", encoding="utf-8") as f:
                json.dump(r, f, ensure_ascii=False, default=float)
            if j % 25 == 0:
                print(j, k, flush=True)


def matlab():
    from cekirdek.birlesik_p import simetrik_genel_p
    D = os.path.join(KOK, "data", "matlab_birlesik")
    os.makedirs(D, exist_ok=True)
    sat = []
    for i in range(5):
        S = np.random.default_rng(860 + i).gumbel(5 + i, 1 + 0.2 * i, size=(6, 41))
        if i % 2:
            S[i, 0] += 3 * i
        o = simetrik_genel_p(S)
        np.savetxt(os.path.join(D, f"S{i}.csv"), S, fmt="%.17g", delimiter=",")
        np.savetxt(os.path.join(D, f"q{i}.csv"), o["q"], fmt="%.17g", delimiter=",")
        sat.append(o["p"])
    np.savetxt(os.path.join(D, "python.csv"), sat, fmt="%.17g", delimiter=",")
    print(D)


if __name__ == "__main__":
    matlab() if sys.argv[1] == "matlab" else kapilar()
