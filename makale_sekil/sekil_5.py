"""Şekil 5 — Bilinmeyeni arama (olumsuz sonuç): Lovell sınama grubunda beş eklenmiş tür için, türden bağımsız dedektör
(otokodlayıcı, iki temsil birleşik) ve klasik tek darbe aramasının yakalama oranı, S/N 30–120; ters süpürmede ayna arama.
Sayılar: data/lovell/pencere/analiz_sinama.json (ae.egri.birlesik, ae.arama), data/lovell/pencere/ayna.json.
Bağlı: makale_sekil.stil."""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from makale_sekil import stil as S  # noqa: E402

TURLER = [("bilinen", "Known-type burst"), ("trombon", "Chirp-like sweep"), ("dizi", "Periodic train"),
          ("ton", "Narrow-band tone"), ("ters", "Reversed sweep")]


def ciz():
    P = os.path.join(S.KOK, "data", "lovell", "pencere")
    a = json.load(open(os.path.join(P, "analiz_sinama.json"), encoding="utf-8"))["ae"]
    ayna = json.load(open(os.path.join(P, "ayna.json"), encoding="utf-8"))["sinama"]
    det, ara = a["egri"]["birlesik"], a["arama"]
    snr = [30, 60, 120]
    n = 40
    fig = S.sekil(180, 58)
    gen, bos = 0.155, 0.03
    for j, (k, ad) in enumerate(TURLER):
        ax = fig.add_axes([0.07 + j * (gen + bos), 0.24, gen, 0.54])
        yd = [det[k][str(s)] / n for s in snr]
        ya = [ara[k][str(s)] / n for s in snr]
        ax.plot(snr, ya, color=S.KIYAS, marker="s", ms=4.6, lw=1.0, ls=(0, (3, 1.5)), mfc="white", mec=S.KIYAS, mew=1.0, zorder=5)
        ax.plot(snr, yd, color=S.MOTOR, marker="o", ms=3.0, lw=1.4, mec=S.MOTOR, mew=0, zorder=4)
        if k == "ters":
            ax.plot([60], [ayna["ayna"] / ayna["n"]], marker="D", ms=4.8, color=S.UCUNCU, mec="white", mew=0.6,
                    ls="none", zorder=6)
            ax.annotate("Mirror\nsearch", (60, ayna["ayna"] / ayna["n"]), (82, 0.62), fontsize=6, color=S.YAZI,
                        arrowprops=dict(arrowstyle="-", color=S.SOLUK, lw=0.5))
        ax.set_xscale("log")
        ax.set_xticks(snr)
        ax.set_xticklabels([str(s) for s in snr])
        ax.minorticks_off()
        ax.set_xlim(24, 150)
        ax.set_ylim(-0.05, 1.08)
        ax.set_yticks([0, 0.5, 1])
        ax.grid(axis="y", color=S.IZGARA, lw=0.5)
        ax.set_axisbelow(True)
        ax.set_title(ad, fontsize=7)
        if j == 0:
            ax.set_ylabel("Fraction caught (of 40)")
        else:
            ax.set_yticklabels([])
        ax.axvline(60, color=S.SOLUK, lw=0.5, ls=(0, (2, 2)), zorder=1)
    fig.text(0.5, 0.06, "Injected S/N (pre-registered test at S/N 60, dashed)", ha="center", fontsize=7)
    h = [__import__("matplotlib.lines", fromlist=["Line2D"]).Line2D([], [], color=c, marker=m, ms=3.4, lw=1.2,
                                                                     mec="white", label=l)
         for c, m, l in ((S.MOTOR, "o", "Type-agnostic detector (autoencoder)"), (S.KIYAS, "s", "Classic single-pulse search"),
                         (S.UCUNCU, "D", "Classic search on time-reversed data"))]
    h[2].set_linestyle("none")
    h[1].set_linestyle((0, (3, 1.5)))
    h[1].set_markerfacecolor("white")
    h[1].set_markeredgecolor(S.KIYAS)
    h[1].set_label("Classic single-pulse search")
    fig.legend(handles=h, loc="upper center", ncol=3, bbox_to_anchor=(0.5, 1.0), fontsize=6.5)
    return S.kaydet(fig, "sekil5_bilinmeyen")


if __name__ == "__main__":
    print(ciz())
