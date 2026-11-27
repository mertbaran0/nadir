"""34. dal (ön kayıt docs/superpowers/specs/2026-11-18-ayna-arama-design.md): 33. daldaki AYNI ters süpürme eklemelerinde
(aynı tohum, zaman, dünya) zaman-ters klasik arama ("ayna arama") ve aynı kesitlerin eklemesiz sürümünde yanlış bayrak.
Önce eski arama bayrağının birebir yeniden üretildiği doğrulanır. Dedektör kararı 33. dal puanlarından (birleşik p ≤ saf %1
çeyreği). Çıktı data/lovell/pencere/ayna.json. Bağlı: gercek.pencere_lovell, gercek.hizli_pencere (eşdeğer Gram SVD),
gercek.bilinmeyen_lovell_analiz, gercek.geri_bulma.
"""
from __future__ import annotations

import json
import os
import sys

if __package__ in (None, ""):
    sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import numpy as np

from gercek import pencere_lovell as PL


def _dedektor(grup: str, snr: float) -> dict[int, bool]:
    from gercek.bilinmeyen_a3_analiz import ALFA, birlesik_p
    from gercek.bilinmeyen_lovell_analiz import KLASOR, _grup_rolu
    V = np.load(os.path.join(KLASOR, "pencere_lovell.npz"))
    P = np.load(os.path.join(KLASOR, "puanlar_lovell.npz"))
    rol, etiket, s, g = V["rol"], V["etiket"], V["n3_snr"], V["grup"]
    p = birlesik_p({"X": {k: P[k + "X"] for k in "eld"}, "Y": {k: P[k + "Y"] for k in "eld"}}, rol)["birlesik"]
    r = _grup_rolu(rol, g, grup)
    q = float(np.quantile(p[np.char.endswith(r.astype(str), "_saf")], ALFA))
    i = np.flatnonzero((r == "n3_ters_ekli") & (s == snr))
    return {int(str(etiket[j]).split(":")[0]): (bool(p[j] <= q), str(etiket[j]).split(":")[1] == "1") for j in i}


def calistir(snr: float = 60.0, gruplar=("on", "sinama")) -> dict:
    from gercek import hizli_pencere as H
    from gercek.geri_bulma import mcnemar_tek_yonlu
    H.kullan("numpy")                    # eşdeğer Gram SVD (33. dal testleri); arama donmuş fonksiyon
    out = {"snr": snr}
    try:
        for grup in gruplar:
            ded = _dedektor(grup, snr)
            satir = []
            for a in PL.isler():
                if a[0] != "n3" or a[2] != "ters" or a[3] != snr or a[5] != grup:
                    continue
                _, yol, desen, s, i, _, ad, sure = a
                rng = np.random.default_rng([PL.TOHUM, PL.TURLER.index(desen), int(s), i, 0 if grup == "on" else 1])
                t = float(rng.uniform(4.5, sure - 4.5))
                o = PL.odak(yol, t, dunya=int(rng.integers(21, 25)), desen=desen, snr=s, tohum=i, ayna=True)
                nk, eski_arama = ded[i]
                assert o["arama"] == eski_arama, f"{grup} {i}: arama bayrağı yeniden üretilemedi"
                satir.append((nk, o["arama"], o["ayna"], o["ayna_saf"]))
                print(grup, i, "dedektor", nk, "arama", o["arama"], "ayna", o["ayna"], "ayna_saf", o["ayna_saf"], flush=True)
            nk, ar, ay, ays = (np.array(x) for x in zip(*satir))
            out[grup] = {"n": len(satir), "dedektor": int(nk.sum()), "arama": int(ar.sum()), "ayna": int(ay.sum()),
                         "ayna_saf_yanlis": int(ays.sum()), "yalniz_dedektor": int(np.sum(nk & ~ay)),
                         "yalniz_ayna": int(np.sum(ay & ~nk)), "mcnemar_p_dedektor_ustun": mcnemar_tek_yonlu(ay, nk)}
    finally:
        H.kullan(None)
    with open(os.path.join(PL.CIKTI, "ayna.json"), "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=1, default=float)
    return out


if __name__ == "__main__":
    print(json.dumps(calistir(), ensure_ascii=False, indent=1, default=float))
