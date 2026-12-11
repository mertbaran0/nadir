"""79. dal — zincir adım 4 (A7 + A10): zincirin açıklanamayan (K4) adayları, 46b terfi kuralıyla (cekirdek.terfi, değiştirilmeden)
bağımsız gözlemler arasında kümelenir; tanımlayıcı, adayın diske yazılmış frekans–zaman resmindeki serbest izdir
(moduller.rf.iz). s0/d0 yalnız d25–d32 K4 üyeleriyle kalibre edilir; T + C havuzunda yanlış öneri ve ileri veride K4
fazlası sınanır. Ön kayıt docs/superpowers/specs/2026-12-11-zincir-a7a10-onkayit.md. Bağlı: cekirdek.terfi, moduller.rf.iz,
gercek.kor_motor_75b. Kullanım: py -I -X utf8 gercek/zincir_a7a10.py degerlendir | matlab
"""
from __future__ import annotations

import glob
import json
import math
import os
import re
import sys

import numpy as np

KOK = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, KOK)

from cekirdek.terfi import d0_kalibre, oneri  # noqa: E402

CIKTI = os.path.join(KOK, "data", "zincir79")
ADIM, GEN, N_BANT, K = 4, 2, 8, 5
IZGARA = np.linspace(0.1, 3.0, 30)
BOY, N_KAMP, HEDEF = 10, 200, 0.10


def uye_tanimla(ft: np.ndarray) -> dict:
    """Frekans–zaman resmi (kanal grubu × kutu) → serbest iz puanı ve 8 bantlık tanımlayıcı (kutu birimi)."""
    from moduller.rf.iz import iz, tanimlayici
    m = np.ones(ft.shape[0], bool)
    d, puan = iz(np.asarray(ft, float), m, adim=ADIM, gen=GEN)
    return {"puan": float(puan), "tanimlayici": tanimlayici(d, 1.0, N_BANT).tolist()}


def oneri_say(uyeler: list[tuple], s0: float, d0: float, k: int = K) -> int:
    return len(oneri(uyeler, s0, d0, k))


def poisson_ust(n: int, mu: float) -> float:
    """P(X ≥ n), X ~ Poisson(mu)."""
    if n <= 0:
        return 1.0
    return float(max(0.0, 1.0 - sum(math.exp(-mu) * mu ** i / math.factorial(i) for i in range(n))))


def k4_uyeler() -> list[dict]:
    """75b iş dosyalarındaki bütün K4 adayları: dosya, dünya (None = ileri), t_s, snr, dm ve resim izi."""
    out = []
    for f in sorted(glob.glob(os.path.join(KOK, "data", "kor75b", "is", "tara_*.json"))):
        m = re.match(r"^tara_(.+)_(\d+|ileri)\.json$", os.path.basename(f))
        J = json.load(open(f, encoding="utf-8"))["kayit"]
        if not any(c["kova"].startswith("K4") for c in J):
            continue
        X = np.load(f[:-5] + ".npy")
        for i, c in enumerate(J):
            if c["kova"].startswith("K4"):
                out.append({"dosya": m.group(1), "dunya": None if m.group(2) == "ileri" else int(m.group(2)),
                            "t_s": c["t_s"], "snr": c["snr"], "dm": c["dm"], **uye_tanimla(X[i][0])})
    return out


def _tuple(u: dict) -> tuple:
    return ((u["dosya"], u["dunya"]), u["tanimlayici"], u["puan"])


def degerlendir() -> dict:
    U = k4_uyeler()
    kal = [_tuple(u) for u in U if u["dunya"] is not None and 25 <= u["dunya"] <= 32]
    havuz = [_tuple(u) for u in U if u["dunya"] is not None and 33 <= u["dunya"] <= 44]
    ileri = [_tuple(u) for u in U if u["dunya"] is None]
    s0, d0, tablo = d0_kalibre(kal, IZGARA, BOY, N_KAMP, 79, HEDEF, K)
    rng = np.random.default_rng(790)
    kamp = [rng.choice(len(havuz), BOY, replace=False) for _ in range(N_KAMP)]
    oran = float(np.mean([oneri_say([havuz[i] for i in c], s0, d0) > 0 for c in kamp]))
    n_havuz = oneri_say(havuz, s0, d0)
    n_ileri = oneri_say(ileri, s0, d0)
    n_T = sum(1 for u in U if u["dunya"] is not None and 33 <= u["dunya"] <= 40)
    mu = n_T / 8.0
    P3 = poisson_ust(len(ileri), mu)
    o = {"n": {"kalibrasyon": len(kal), "havuz": len(havuz), "ileri": len(ileri), "T": n_T},
         "s0": s0, "d0": d0, "d0_tablo": tablo, "kampanya_oran": oran, "havuz_oneri": n_havuz, "ileri_oneri": n_ileri,
         "ileri_uyeler": [{k: v for k, v in u.items()} for u in U if u["dunya"] is None],
         "snr": {"T_C": [u["snr"] for u in U if u["dunya"] is not None and u["dunya"] >= 33]},
         "kapilar": {"A1": {"oran": oran, "karar": "TUTTU" if oran <= 0.10 else "TUTMADI"},
                     "A2": {"oneri": n_havuz, "karar": "TUTTU" if n_havuz == 0 else "TUTMADI"},
                     "A3": {"ileri_K4": len(ileri), "beklenen": mu, "P": P3, "karar": "TUTTU" if P3 >= 0.01 else "TUTMADI"}}}
    os.makedirs(CIKTI, exist_ok=True)
    json.dump(o, open(os.path.join(CIKTI, "sonuc.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1, default=float)
    np.savez(os.path.join(CIKTI, "uyeler.npz"), tanim=np.array([u["tanimlayici"] for u in U]),
             puan=np.array([u["puan"] for u in U]), dunya=np.array([-1 if u["dunya"] is None else u["dunya"] for u in U]),
             dosya=np.array([u["dosya"] for u in U]))
    return o


def matlab_girdisi(hedef: str | None = None) -> str:
    """matlab/zincir79_capraz.m girdisi: kal.csv [puan], havuz.csv [gözlem no, puan, 8 tanımlayıcı], beklenen_py.csv
    [s0, d0, havuz öneri, ileri K4, T K4, A3 P]."""
    o = json.load(open(os.path.join(CIKTI, "sonuc.json"), encoding="utf-8"))
    V = np.load(os.path.join(CIKTI, "uyeler.npz"))
    h = hedef or os.path.join(CIKTI, "matlab")
    os.makedirs(h, exist_ok=True)
    dw, ds = V["dunya"], V["dosya"]
    kal = (dw >= 25) & (dw <= 32)
    hv = (dw >= 33) & (dw <= 44)
    np.savetxt(os.path.join(h, "kal.csv"), V["puan"][kal], fmt="%.17g")
    gz = {g: i + 1 for i, g in enumerate(sorted({(str(a), int(b)) for a, b in zip(ds[hv], dw[hv])}))}
    np.savetxt(os.path.join(h, "havuz.csv"), [[gz[(str(a), int(b))], p, *t] for a, b, p, t in
               zip(ds[hv], dw[hv], V["puan"][hv], V["tanim"][hv])], delimiter=",", fmt="%.17g")
    np.savetxt(os.path.join(h, "beklenen_py.csv"), [[o["s0"], o["d0"], o["havuz_oneri"], o["n"]["ileri"], o["n"]["T"],
                                                    o["kapilar"]["A3"]["P"]]], delimiter=",", fmt="%.17g")
    return h


if __name__ == "__main__":
    kip = sys.argv[1] if len(sys.argv) > 1 else "degerlendir"
    if kip == "degerlendir":
        o = degerlendir()
        print(json.dumps({k: o[k] for k in ("n", "s0", "d0", "kampanya_oran", "havuz_oneri", "ileri_oneri", "ileri_uyeler",
                                            "kapilar")}, ensure_ascii=False, indent=1, default=float))
    elif kip == "matlab":
        print(matlab_girdisi())
