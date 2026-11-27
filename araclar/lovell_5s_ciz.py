# 40. dal ek kontrol sekli: araclar/lovell_5s_kontrol.py ciktilarindan (%TEMP%/k5) iki zamanin DM 560 hizali dinamik spektrumu.
# Neden: katalog zamani ile sinyal arasindaki 5.00 s farki gozle gostermek. Bagli: matplotlib, sentetik.fizik.
import sys, os
KOK = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, KOK)
import numpy as np, matplotlib
matplotlib.use("Agg"); import matplotlib.pyplot as plt
from sentetik.fizik import dm_gecikme_s
K = os.path.join(os.environ.get("TEMP", "."), "k5")
f = np.load(os.path.join(K, "f.npy")); m = np.load(os.path.join(K, "m.npy")); ts = 0.000768
fig, ax = plt.subplots(2, 2, figsize=(9, 6), gridspec_kw={"height_ratios": [1, 3]}, sharex=True)
for j, (ad, t) in enumerate((("fz52", 52.0758), ("fz57", 57.075))):
    z = np.load(os.path.join(K, ad + ".npy"))
    kay = np.rint(dm_gecikme_s(560.0, f, f[0]) / ts).astype(int)
    n = z.shape[1]; h = np.zeros_like(z)
    for c in np.flatnonzero(m):
        h[c, :n - kay[c]] = z[c, kay[c]:]
    c0 = n // 2; w = int(0.1 / ts)
    blok = h[:, c0 - w:c0 + w]
    blok = blok[: (blok.shape[0] // 25) * 25].reshape(-1, 25, blok.shape[1]).mean(1)
    blok = blok[:, : (blok.shape[1] // 2) * 2].reshape(blok.shape[0], -1, 2).mean(2)
    x = (np.arange(blok.shape[1]) * 2 - w) * ts * 1e3
    seri = h[m].sum(0)[c0 - w:c0 + w]; seri = seri[: len(seri) // 2 * 2].reshape(-1, 2).mean(1)
    ax[0, j].plot(x, (seri - np.median(seri)) / (1.4826 * np.median(np.abs(seri - np.median(seri)))), "k", lw=0.8)
    ax[0, j].set_title(f"t = {t} s (DM 560)" + ("  — arama adayı" if j == 0 else "  — katalog zamanı"))
    ax[0, j].set_ylabel("S/N (kaba)")
    v = np.percentile(np.abs(blok), 99)
    ax[1, j].imshow(blok, aspect="auto", cmap="gray_r", vmin=-v, vmax=v, extent=[x[0], x[-1], f[-1], f[0]])
    ax[1, j].set_xlabel("zaman (ms, merkeze göre)"); ax[1, j].set_ylabel("frekans (MHz)")
fig.suptitle("Lovell 57762_12049_…_000022: katalog 57.075 s, sinyal 52.076 s (5.00 s fark)")
fig.tight_layout(); fig.savefig(os.path.join(KOK, "docs", "sonuclar", "sekil", "lovell_57762_5s.png"), dpi=110)
