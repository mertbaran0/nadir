"""Makale şekillerinin ortak biçimi (Nature Astronomy: ≤ 180 mm genişlik, ≥ 300 dpi; vektör PDF + PNG).
Neden: altı şekil aynı renk, yazı ve kayıt kuralını kullansın. Renkler dataviz başvuru paletinden (açık zemin; ilk üç
kategorik yuva tüm çiftlerde renk körlüğü denetiminden geçti). Bağlı: matplotlib, scipy.
"""
from __future__ import annotations

import os

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from scipy import stats  # noqa: E402

KOK = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CIKTI = os.path.join(KOK, "docs", "makale", "sekiller")

# Roller (açık zemin). MOTOR = bu çalışmanın yöntemi; KIYAS = karşılaştırılan yöntem; UCUNCU = üçüncü seri.
ZEMIN = "#fcfcfb"
YAZI = "#0b0b0b"
YAZI2 = "#52514e"
SOLUK = "#8a8984"
IZGARA = "#e4e3df"
NOTR = "#b9b8b2"
MOTOR = "#2a78d6"
KIYAS = "#eb6834"
UCUNCU = "#1baf7a"
UYARI = "#e34948"   # yalnız "kapı tutmadı" işareti için, simgeyle birlikte


def _ayarla():
    matplotlib.rcParams.update({
        "font.family": "DejaVu Sans", "font.size": 7, "axes.titlesize": 7.5, "axes.labelsize": 7,
        "xtick.labelsize": 6.5, "ytick.labelsize": 6.5, "legend.fontsize": 6.5,
        "axes.edgecolor": SOLUK, "axes.linewidth": 0.6, "axes.labelcolor": YAZI, "text.color": YAZI,
        "xtick.color": YAZI2, "ytick.color": YAZI2, "xtick.major.width": 0.6, "ytick.major.width": 0.6,
        "xtick.major.size": 2.5, "ytick.major.size": 2.5,
        "axes.spines.top": False, "axes.spines.right": False, "axes.grid": False,
        "grid.color": IZGARA, "grid.linewidth": 0.5,
        "figure.facecolor": "white", "axes.facecolor": "white", "savefig.facecolor": "white",
        "legend.frameon": False, "mathtext.fontset": "cm", "mathtext.rm": "serif", "pdf.fonttype": 42, "ps.fonttype": 42, "lines.linewidth": 1.2,
    })


def sekil(gen_mm: float, yuk_mm: float, **kw):
    """Milimetre boyutlu şekil; genişlik 180 mm'yi aşamaz (çift sütun)."""
    if gen_mm > 180:
        raise ValueError("Nature Astronomy: en çok 180 mm genişlik")
    _ayarla()
    return plt.figure(figsize=(gen_mm / 25.4, yuk_mm / 25.4), **kw)


def harf(ax, h: str):
    ax.text(-0.02, 1.02, h, transform=ax.transAxes, fontsize=9, fontweight="bold", va="bottom", ha="right")


def kaydet(fig, ad: str, klasor: str | None = None) -> list[str]:
    klasor = klasor or CIKTI
    os.makedirs(klasor, exist_ok=True)
    yollar = [os.path.join(klasor, f"{ad}.pdf"), os.path.join(klasor, f"{ad}.png")]
    fig.savefig(yollar[0])
    fig.savefig(yollar[1], dpi=300)
    plt.close(fig)
    return yollar


def wilson(k: int, n: int, z: float = 1.959964) -> tuple[float, float]:
    p = k / n
    d = 1 + z * z / n
    m = (p + z * z / (2 * n)) / d
    h = z * ((p * (1 - p) / n + z * z / (4 * n * n)) ** 0.5) / d
    return max(0.0, m - h), min(1.0, m + h)


def poisson(k: int, guven: float = 0.95) -> tuple[float, float]:
    """Kesin (Garwood) iki yönlü Poisson aralığı."""
    a = 1 - guven
    lo = 0.0 if k == 0 else stats.chi2.ppf(a / 2, 2 * k) / 2
    return float(lo), float(stats.chi2.ppf(1 - a / 2, 2 * k + 2) / 2)
