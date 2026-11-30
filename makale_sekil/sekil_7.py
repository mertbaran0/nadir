"""Şekil 7 (v6'da Şekil 2) — Taze sıfır dünyalarda eşit yanlış alarm: (a) 72. dal, dört yöntem (ağ, S/N kuralı, FETCH a,
temiz veride Heimdall + FETCH a), 24 sınama darbesinden bulunan; (b) 74. dal işlem merdiveni (L0 ham, L1 kanal maskesi,
L2 normalleştirme, L3 + Gram-SVD) ve FETCH'e verilen görüntü (temizlenmemiş F, temiz Ft), ardışık basamaklar arasında
tek yönlü McNemar P. Sayılar: data/standart72/sonuc.json, data/merdiven74/a_sonuc.json. Bağlı: makale_sekil.stil."""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from makale_sekil import stil as S  # noqa: E402


def _j(*p):
    return json.load(open(os.path.join(S.KOK, "data", *p), encoding="utf-8"))


def _cubuk(ax, sat, renkler):
    for i, ((ad, k, n), c) in enumerate(zip(sat, renkler)):
        y = len(sat) - 1 - i
        lo, hi = S.wilson(k, n)
        ax.barh(y, k, color=c, height=0.62, lw=0)
        ax.plot([lo * n, hi * n], [y, y], color=S.YAZI2, lw=0.8)
        ax.text(0.4, y, str(k), va="center", ha="left", fontsize=6.5, color="white", fontweight="bold")
    ax.set_yticks(range(len(sat)))
    ax.set_yticklabels([s[0] for s in reversed(sat)])
    ax.set_xlim(0, 24.5)
    ax.set_xticks([0, 6, 12, 18, 24])
    ax.set_xlabel("Held-out bursts recovered (of 24; 95% Wilson)")
    ax.tick_params(axis="y", length=0)
    ax.spines["left"].set_visible(False)


def ciz():
    fig = S.sekil(180, 70)
    s72 = _j("standart72", "sonuc.json")["yontem"]
    sat = [("Network (engine)", s72["N"]["sinama"]["bulunan"], 24),
           ("S/N rule (engine)", s72["S"]["sinama"]["bulunan"], 24),
           ("FETCH on engine candidates", s72["F_a"]["sinama"]["bulunan"], 24),
           ("Heimdall+FETCH, cleaned", s72["H_a"]["sinama"]["bulunan"], 24)]
    a = fig.add_axes([0.2, 0.2, 0.26, 0.66])
    _cubuk(a, sat, [S.MOTOR, S.MOTOR, S.KIYAS, S.KIYAS])
    a.set_title("Thresholds on fresh null worlds (1 h$^{-1}$)", fontsize=6.8)
    S.harf(a, "a")

    d = _j("merdiven74", "a_sonuc.json")
    y = d["yontem"]
    sat = [("L0 raw", y["L0"]["bulunan"], 24), ("L1 + channel mask", y["L1"]["bulunan"], 24),
           ("L2 + normalization", y["L2"]["bulunan"], 24), ("L3 + Gram-SVD cleaning", y["L3"]["bulunan"], 24),
           ("FETCH, uncleaned images (F)", y["F"]["bulunan"], 24), ("FETCH, cleaned images (Ft)", y["Ft"]["bulunan"], 24)]
    b = fig.add_axes([0.7, 0.2, 0.26, 0.66])
    _cubuk(b, sat, [S.KIYAS] * 4 + [S.NOTR] * 2)
    b.set_title("Processing ladder: Heimdall + FETCH a", fontsize=6.8)
    for (g, y0) in (("M1", 4.5), ("M2", 3.5), ("M3", 2.5), ("M4", 0.5)):
        p = d[g]["P_tek"]
        tut = d[g]["karar"] == "TUTTU"
        b.text(24.4, y0, f"{g}: $P = {p:.2g}$", va="center", ha="right", fontsize=5.8,
               color=S.YAZI if tut else S.YAZI2, fontweight="bold" if tut else "normal")
    S.harf(b, "b")
    return S.kaydet(fig, "sekil7_merdiven")


if __name__ == "__main__":
    print(ciz())
