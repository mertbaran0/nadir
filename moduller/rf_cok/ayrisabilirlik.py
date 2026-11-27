"""Ayrıştırılabilirlik (kör nokta) hesabı: parazitin hüzme kazanç vektörü g ile gök kaynağının hüzme deseni G(θ) arasındaki
açı ve koşul sayısı. Paralel → bu gözlemler parazit ile gök kaynağını AYIRAMAZ. Öneri: açıyı en çok büyütecek ek hüzme.
Bağlı: numpy, moduller.rf_cok.ayarlar.
"""
from __future__ import annotations

import numpy as np

from moduller.rf_cok.ayarlar import ACI_MIN_DERECE, KOSUL_MAX


def _aci(a: np.ndarray, b: np.ndarray) -> float:
    na, nb = np.linalg.norm(a), np.linalg.norm(b)
    if na == 0 or nb == 0:
        return 0.0
    c = min(abs(float(a @ b)) / (na * nb), 1.0)
    return float(np.degrees(np.arccos(c)))


def ayrisabilirlik(g: np.ndarray, G: np.ndarray) -> dict:
    """Açı (derece) ve birim sütunlu A = [g, G] matrisinin koşul sayısı κ = √((1+cos)/(1−cos))."""
    g, G = np.asarray(g, float), np.asarray(G, float)
    aci = _aci(g, G)
    cosv = np.cos(np.radians(aci))
    kosul = float(np.sqrt((1 + cosv) / (1 - cosv))) if cosv < 1 else float("inf")
    ok = aci >= ACI_MIN_DERECE and kosul <= KOSUL_MAX
    return {"aci_derece": aci, "kosul": kosul, "ayrisabilir": bool(ok), "G_norm": float(np.linalg.norm(G)),
            "oneri": None if ok else "ayrıştırılamaz: g ile G(θ) neredeyse paralel; kaynağa yakın ek hüzme gerekir"}


def oneri_konum(g: np.ndarray, G: np.ndarray, theta: np.ndarray, sigma_b: float,
                adaylar: np.ndarray) -> tuple[np.ndarray, float]:
    """Her aday ek hüzme konumu b* için: parazit ona ≈ 1 kazançla, kaynak exp(−|θ−b*|²/2σ_b²) ile girer.
    Açıyı en çok büyüten konum ve yeni açı."""
    en_k, en_a = None, -1.0
    for b in np.asarray(adaylar, float):
        Gb = float(np.exp(-np.sum((theta - b) ** 2) / (2 * sigma_b**2)))
        a = _aci(np.append(g, 1.0), np.append(G, Gb))
        if a > en_a:
            en_k, en_a = b, a
    return en_k, en_a
