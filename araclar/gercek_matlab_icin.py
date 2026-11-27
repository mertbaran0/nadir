"""Gerçek veri arama çekirdeğini (aday_ara: dedispersiyon + yerel taban + kutu S/N, ADAY_KUTULARI) MATLAB'da bağımsız
doğrulamak için: FRB 121102 B1 darbesini içeren gerçek kesit (normalleştirilmiş, ZDMF'li, maskeli; 64 kanal × 655 µs) ve
DM ızgarası CSV'ye yazılır; Python'un DM başına en büyük S/N vektörü ve en iyi aday da yazılır. Orijinal dosyaya yazılmaz.
Bağlı: gercek.kesit, gercek.tarama, moduller.rf.arama.
"""
from __future__ import annotations

import glob
import os
import sys

if __package__ in (None, ""):
    sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import numpy as np

from gercek.kesit import ham_kesit, hazirla
from gercek.tarama import dm_listesi
from moduller.rf.arama import ADAY_KUTULARI, _hazirla, aday_ara, dedisperse
from moduller.rf.ayarlar import ARKA_PLAN_PENCERE_S
from moduller.rf.okuyucu import FilDosyasi
from sentetik.fizik import K_DM

B1_T_S = 61.2631  # katalog: cand_tstart_57644..._tcand_61.2631


def dm_basina_en_buyuk(z, geo, dmler, maske) -> np.ndarray:
    """aday_ara ile aynı: yalnız tüm aktif kanalların katkı verdiği bölge (10. dal)."""
    from sentetik.fizik import dm_gecikme_s
    out = []
    for dm in dmler:
        kay = np.rint(dm_gecikme_s(float(dm), geo.f, geo.f[0]) / geo.tsamp_s).astype(int)
        r, sig = _hazirla(dedisperse(z, float(dm), geo)[: z.shape[1] - int(kay[maske].max())], geo.tsamp_s)
        S = np.concatenate([[0.0], np.cumsum(r)])
        out.append(max(float((S[w:] - S[:-w]).max()) / (sig * np.sqrt(w)) for w in ADAY_KUTULARI if w < r.size))
    return np.array(out)


def disa_aktar(cikti: str) -> dict:
    yol = [y for y in glob.glob(os.path.join("data", "gercek", "acik", "**", "*.fil"), recursive=True) if "57644" in y][0]
    x, geo = ham_kesit(FilDosyasi(yol), B1_T_S - 2.0, B1_T_S + 2.5)
    z, m = hazirla(x, geo, "ileri")
    dmler = dm_listesi(geo, m)
    v = dm_basina_en_buyuk(z, geo, dmler, m)
    b = max(aday_ara(z, geo, dmler, esik=6.0, kanal_maske=m), key=lambda a: a.snr)
    os.makedirs(cikti, exist_ok=True)
    kay = lambda ad, a: np.savetxt(os.path.join(cikti, ad), np.atleast_2d(a), fmt="%.17g", delimiter=",")
    kay("z.csv", z)
    kay("frekans.csv", np.array(geo.f))
    kay("dmler.csv", dmler)
    kay("kutular.csv", np.array(ADAY_KUTULARI, float))
    kay("parametre.csv", np.array([geo.tsamp_s, max(int(round(ARKA_PLAN_PENCERE_S / geo.tsamp_s)), 3), K_DM]))
    kay("beklenen_snr.csv", v)
    kay("beklenen_en_iyi.csv", np.array([b.dm, b.t0_ornek, b.w_ornek, b.snr]))
    return {"n_dm": int(len(dmler)), "boyut": z.shape, "en_iyi": (b.dm, b.t0_ornek, b.w_ornek, b.snr)}


if __name__ == "__main__":
    print(disa_aktar(os.path.join("data", "matlab_gercek")))
