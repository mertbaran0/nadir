"""Extended Data Şekil 1 — Ayırıcı tanı: mantık taşınır, olabilirlik tablosu yereldir. (a) Her test için P(evet | H1 gerçek
darbe) ve P(evet | H4 gürültü/sıfır dünya), Arecibo ve Lovell tablolarında; (b) Lovell'de liste darbeleri (G) ve sıfır dünya
adaylarında (S) testlerin "evet" payı ve sonuç T1/T2. Veri: moduller/rf/tani_olabilirlik*.json, data/lovell/tani/sonuc.json.
Bağlı: makale_sekil.stil."""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from matplotlib.lines import Line2D  # noqa: E402

from makale_sekil import stil as S  # noqa: E402

TESTLER = [("kimlik", "identity (DM 540–600)"), ("dm0", "zero-DM excess"), ("tek_kanal", "single channel"),
           ("sinir", "chunk boundary")]


def ciz():
    T = {ad: json.load(open(os.path.join(S.KOK, "moduller", "rf", f), encoding="utf-8"))["L"]
         for ad, f in (("Arecibo", "tani_olabilirlik.json"), ("Lovell", "tani_olabilirlik_lovell.json"))}
    son = json.load(open(os.path.join(S.KOK, "data", "lovell", "tani", "sonuc.json"), encoding="utf-8"))
    fig = S.sekil(180, 62)
    ax = fig.add_axes([0.175, 0.2, 0.27, 0.62])
    for i, (k, ad) in enumerate(TESTLER):
        y = len(TESTLER) - 1 - i
        for alet, dy, mk in (("Arecibo", 0.14, "o"), ("Lovell", -0.14, "s")):
            h1 = T[alet][k]["H1"]["evet"]
            h4 = T[alet][k]["H4"]["evet"]
            ax.plot([h4, h1], [y + dy] * 2, color=S.IZGARA, lw=2.2, zorder=1, solid_capstyle="round")
            ax.plot([h1], [y + dy], marker=mk, ms=4, color=S.MOTOR, ls="none", zorder=3, mec="white", mew=0.5)
            ax.plot([h4], [y + dy], marker=mk, ms=4, color=S.KIYAS, ls="none", zorder=3, mec="white", mew=0.5)
            ax.text(1.02, y + dy, alet, fontsize=5.6, va="center", color=S.YAZI2)
    ax.set_yticks(range(len(TESTLER)))
    ax.set_yticklabels([a for _, a in reversed(TESTLER)])
    ax.set_xlim(0, 1.0)
    ax.set_xlabel("P(test = yes | hypothesis), likelihood table")
    ax.tick_params(axis="y", length=0)
    ax.spines["left"].set_visible(False)
    ax.legend(handles=[Line2D([], [], color=S.MOTOR, marker="o", ls="none", ms=4, label="H1 real burst"),
                       Line2D([], [], color=S.KIYAS, marker="o", ls="none", ms=4, label="H4 noise / null world"),
                       Line2D([], [], color=S.SOLUK, marker="o", ls="none", ms=4, label="Arecibo"),
                       Line2D([], [], color=S.SOLUK, marker="s", ls="none", ms=4, label="Lovell")],
              loc="lower left", bbox_to_anchor=(0.04, 1.0), ncol=2, fontsize=5.8, handletextpad=0.2, columnspacing=0.8)
    S.harf(ax, "a")

    a2 = fig.add_axes([0.70, 0.2, 0.28, 0.62])
    tp = son["test_paylari"]
    sira = [k for k, _ in TESTLER if k in tp]
    for i, k in enumerate(sira):
        y = len(sira) - 1 - i
        for kume, dy, c in (("G", 0.16, S.MOTOR), ("S", -0.16, S.NOTR)):
            a2.barh(y + dy, tp[k][kume], height=0.3, color=c, linewidth=0)
            a2.text(tp[k][kume] + 0.015, y + dy, f"{tp[k][kume]:.2f}", va="center", fontsize=5.8, color=S.YAZI)
    a2.set_yticks(range(len(sira)))
    a2.set_yticklabels([dict(TESTLER)[k] for k in reversed(sira)])
    a2.set_xlim(0, 1.15)
    a2.set_xlabel('Fraction answering "yes" (Lovell)')
    a2.tick_params(axis="y", length=0)
    a2.spines["left"].set_visible(False)
    a2.legend(handles=[Line2D([], [], color=S.MOTOR, lw=5, label=f"Listed bursts ($n = {son['n']['G']}$)"),
                       Line2D([], [], color=S.NOTR, lw=5, label=f"Null-world candidates ($n = {son['n']['S']}$)")],
              loc="lower left", bbox_to_anchor=(0.0, 1.0), ncol=1, fontsize=5.8)
    S.harf(a2, "b")
    return S.kaydet(fig, "ek_sekil1_tani")


if __name__ == "__main__":
    print(ciz())
