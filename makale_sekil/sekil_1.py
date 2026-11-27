"""Şekil 1 — Motorun mimarisi: modül (fizik) → çekirdek döngüsü (ayrıştır, korunum denetimi, BİLİNMİYOR'a karşı puanla,
kovalar) ← sıfır dünyalar (eşik); altta denetim izi (ön kayıt, sayı denetimi, bağımsız MATLAB sürümü). Şema; veri yok.
Bağlı: makale_sekil.stil."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch  # noqa: E402

from makale_sekil import stil as S  # noqa: E402


def _kutu(ax, x, y, w, h, baslik, satirlar, renk=S.YAZI2, dolgu="white", kalin=0.8):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.004,rounding_size=0.012", fc=dolgu, ec=renk, lw=kalin))
    ax.text(x + 0.012, y + h - 0.03, baslik, fontsize=7, fontweight="bold", va="top", color=S.YAZI)
    for i, s in enumerate(satirlar):
        ax.text(x + 0.012, y + h - 0.085 - i * 0.052, s, fontsize=6.2, va="top", color=S.YAZI2)


def _ok(ax, a, b, renk=S.SOLUK, stil="-|>", ls="-"):
    ax.add_patch(FancyArrowPatch(a, b, arrowstyle=stil, mutation_scale=7, color=renk, lw=0.9, linestyle=ls,
                                 shrinkA=1, shrinkB=1))


def ciz():
    fig = S.sekil(180, 82)
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(0, 1); ax.set_ylim(0, 1); ax.axis("off")

    _kutu(ax, 0.015, 0.50, 0.2, 0.44, "Module (physics)",
          ["Reader → observation", "Decomposers", "Signature table", "Null-world transform", "Diagnosis likelihoods",
           "Radio: Arecibo, Lovell, GBT", "Particle: CMS; optical: Kepler"])

    _kutu(ax, 0.265, 0.22, 0.425, 0.72, "Core loop (identical for every module)", [], renk=S.MOTOR, kalin=1.2)
    adim = [("1  Decompose", "Extract one component (e.g. low-rank floor, pulse, peak)"),
            ("2  Conservation check", r"Original $=\Sigma$ components $+$ residual ($\leq 10^{-10}$), else roll back"),
            ("3  Score against signatures", "Every interpretation competes with UNKNOWN"),
            ("4  Evidence bucket", "Defined · tested · untested · unexplained; full history"),
            ("5  Stop rule", "Residual consistent with noise, or trial budget spent")]
    for i, (b, t) in enumerate(adim):
        y = 0.80 - i * 0.115
        ax.add_patch(FancyBboxPatch((0.285, y - 0.075), 0.375, 0.085, boxstyle="round,pad=0.003,rounding_size=0.008",
                                    fc="#eef4fc", ec="none"))
        ax.text(0.297, y - 0.012, b, fontsize=6.6, fontweight="bold", va="top", color=S.YAZI)
        ax.text(0.297, y - 0.044, t, fontsize=6.0, va="top", color=S.YAZI2)
        if i < len(adim) - 1:
            _ok(ax, (0.4725, y - 0.076), (0.4725, y - 0.114), renk=S.MOTOR)
    _ok(ax, (0.672, 0.80 - 4 * 0.115 - 0.03), (0.672, 0.78), renk=S.MOTOR, stil="-|>")
    ax.text(0.676, 0.52, "Repeat", fontsize=6, color=S.MOTOR, rotation=90, va="center")

    _kutu(ax, 0.765, 0.50, 0.22, 0.44, "Null worlds",
          ["Copies of the data in which", "the sought signal cannot exist", "but the instrument survives:",
           "· channel-block permutation", "· time reversal; epoch order", "· event mixing (collider)",
           r"Thresholds at 1 false alarm $\mathrm{h}^{-1}$"])
    _kutu(ax, 0.765, 0.22, 0.22, 0.24, "Physical null (check)",
          ["DM sidebands: real-data", "false alarms the null", "worlds cannot model"])

    _ok(ax, (0.215, 0.72), (0.265, 0.72))
    _ok(ax, (0.765, 0.72), (0.69, 0.72))
    _ok(ax, (0.765, 0.34), (0.69, 0.34), ls=(0, (2, 2)))
    ax.text(0.24, 0.735, "Data", fontsize=6, ha="center", color=S.YAZI2)
    ax.text(0.7275, 0.735, "Thresholds", fontsize=5.6, ha="center", color=S.YAZI2)

    ax.add_patch(FancyBboxPatch((0.015, 0.02), 0.97, 0.15, boxstyle="round,pad=0.004,rounding_size=0.012",
                                fc="#f4f3f0", ec="none"))
    ax.text(0.03, 0.14, "Audit trail", fontsize=7, fontweight="bold", va="top")
    ax.text(0.03, 0.105, "Pre-registered gates (177, 48 failed, all listed) · headline numbers re-read "
            "from saved outputs\nMajor algorithms implemented a second time in MATLAB · 704 automated tests",
            fontsize=6.2, va="top", color=S.YAZI2)
    _ok(ax, (0.4775, 0.22), (0.4775, 0.165))
    ax.text(0.03, 0.47, "A module is accepted only\nif every part is present", fontsize=5.8, color=S.SOLUK, va="top")
    return S.kaydet(fig, "sekil1_mimari")


if __name__ == "__main__":
    print(ciz())
