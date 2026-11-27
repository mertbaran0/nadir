"""Şekil 3 — Arecibo FRB 20121102A: gökyüzü etiketi olmadan eğitilen ağın geri kazanımı ve örnek girdiler.
Sayılar: data/gercek/derin_ag/sonuc.json (119, 105, 100), docs/sonuclar/frb121102.md (80). Resimler: resimler.npz.
Bağlı: makale_sekil.stil."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import json  # noqa: E402

import numpy as np  # noqa: E402

from makale_sekil import stil as S  # noqa: E402

D = os.path.join(S.KOK, "data", "gercek", "derin_ag")


def ciz():
    s = json.load(open(os.path.join(D, "sonuc.json"), encoding="utf-8"))
    satir = [("CNN, spectrum + DM–time\n(this work)", s["H12"]["cnn"], S.MOTOR),
             ("Feature network (MLP)", s["H12"]["mlp"], S.NOTR),
             ("CNN, spectrum only", s["ft"]["cnn"], S.NOTR),
             ("Conventional baseline\n(re-implemented)", 80, S.NOTR)]
    n = 133
    fig = S.sekil(180, 72)
    ax = fig.add_axes([0.205, 0.22, 0.30, 0.66])
    for i, (ad, k, c) in enumerate(satir):
        y = len(satir) - 1 - i
        ax.barh(y, k, height=0.62, color=c, edgecolor="white", linewidth=0)
        lo, hi = S.wilson(k, n)
        ax.plot([lo * n, hi * n], [y, y], color=S.YAZI, lw=0.8)
        ax.text(3, y, f"{k}/{n}", va="center", fontsize=6.5, color="white" if c == S.MOTOR else S.YAZI)
    ax.set_yticks(range(len(satir)))
    ax.set_yticklabels([a for a, _, _ in reversed(satir)])
    ax.set_xlim(0, n + 7)
    ax.axvline(n, color=S.SOLUK, lw=0.6, ls=(0, (2, 2)))
    ax.text(n, len(satir) - 0.45, "133", fontsize=6, color=S.YAZI2, ha="center")
    ax.set_xlabel("Catalogued bursts recovered\n" r"at 1 false alarm $\mathrm{h}^{-1}$ (95% Wilson interval)")
    ax.tick_params(axis="y", length=0)
    ax.spines["left"].set_visible(False)
    S.harf(ax, "a")

    R = np.load(os.path.join(D, "resimler.npz"))
    P = np.load(os.path.join(D, "puanlar.npz"))["tam"]
    X, kay, snr = R["X"], R["kaynak"], R["snr"]
    ok = np.isfinite(P)
    sec = {
        "Catalogued burst\n(forward data)": np.flatnonzero((kay == "ileri_aday") & ok & (snr > 10) & (snr < 14) & (P > 0.99)),
        "Null-world candidate\n(negative)": np.flatnonzero((kay == "dunya_aday") & ok & (snr > 7) & (snr < 9)),
        "Injected burst\n(positive)": np.flatnonzero((kay == "ekleme") & (snr > 10) & (snr < 14)),
    }
    for j, (ad, idx) in enumerate(sec.items()):
        i = int(idx[len(idx) // 2])
        for r, (ch, yl) in enumerate(((0, "Frequency row"), (1, "DM offset row"))):
            a = fig.add_axes([0.58 + j * 0.137, 0.55 - r * 0.40, 0.12, 0.32])
            im = X[i, ch].astype(np.float32)
            v = np.percentile(np.abs(im), 99.5)
            a.imshow(im, cmap="Greys", vmin=-v * 0.3, vmax=v, aspect="auto", interpolation="nearest")
            a.set_xticks([]); a.set_yticks([])
            for sp in a.spines.values():
                sp.set_visible(True); sp.set_color(S.IZGARA)
            if r == 0:
                a.set_title(ad, fontsize=6.5, color=S.YAZI)
                bos = np.flatnonzero(im.std(1) < 1e-9)
                bos = bos[bos >= 32]
                if len(bos):
                    a.text(im.shape[1] / 2, bos.mean(), "Masked channels", ha="center", va="center", fontsize=5.5,
                           color=S.YAZI2)
            if j == 0:
                a.set_ylabel(["Spectrum\n(DM-aligned)", "DM–time\n" r"($\pm 50\ \mathrm{pc\,cm^{-3}}$)"][r], fontsize=6.5)
            if j == 0 and r == 0:
                S.harf(a, "b")
    fig.text(0.58 + 0.205, 0.06, "Time (64 bins, centred on candidate)", ha="center", fontsize=6.5, color=S.YAZI2)
    return S.kaydet(fig, "sekil3_arecibo")


if __name__ == "__main__":
    print(ciz())
