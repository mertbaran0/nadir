"""Bilinmeyen dedektörü ("doğal katil hücre"; beyin fırtınası 10, kullanıcının fikri; tasarım
docs/superpowers/specs/2026-11-12-bilinmeyen-dedektoru-design.md): "normal"i öğrenmiş bir model, ne olduğunu bilmeden
"bu benim dilimde ifade edilemiyor" der. Alana bağımsız; yalnız numpy. Temel çizgi PCA: yeniden inşa x̂ (korunum:
x = x̂ + kalıntı), yeniden inşa hatası ve gizil uzaklık ("olasılık çölü"); sıfır dünyalarla kalibre p ve FAR. Normal model
YALNIZ sıfır dünyalarla eğitilir (gerçek veri yalnız puanlanır). Bağlı: numpy.
"""
from __future__ import annotations

import json

import numpy as np


class PCANormal:
    """Doğrusal "normal sözlük": ortalama + ilk k temel bileşen (açıklanan varyans payına göre k)."""

    tur = "pca"

    def __init__(self, aciklanan: float = 0.95, en_cok_k: int | None = None):
        self.aciklanan, self.en_cok_k = aciklanan, en_cok_k
        self.mu = self.W = self.lam = None
        self.k = 0
        self.sekil = self.pencere = self.sd = None     # Revizyon 1: yerel kalıntı puanı

    def uydur(self, X: np.ndarray) -> "PCANormal":
        X = np.asarray(X, np.float64)
        self.mu = X.mean(0)
        _, s, Vt = np.linalg.svd(X - self.mu, full_matrices=False)
        ev = s ** 2 / max(len(X) - 1, 1)
        oran = np.cumsum(ev) / max(ev.sum(), 1e-300)
        k = int(np.searchsorted(oran, self.aciklanan) + 1)
        if self.en_cok_k:
            k = min(k, self.en_cok_k)
        self.k, self.W, self.lam = k, Vt[:k], np.maximum(ev[:k], 1e-12)
        return self

    def gizil(self, X) -> np.ndarray:
        return (np.atleast_2d(np.asarray(X, np.float64)) - self.mu) @ self.W.T

    def yeniden_insa(self, X) -> np.ndarray:
        return self.mu + self.gizil(X) @ self.W

    def hata(self, X) -> np.ndarray:
        """Yeniden inşa hatası: örnek başına ortalama kare kalıntı."""
        X = np.atleast_2d(np.asarray(X, np.float64))
        return np.mean((X - self.yeniden_insa(X)) ** 2, axis=1)

    def gizil_uzaklik(self, X) -> np.ndarray:
        """Gizil uzayda (bileşen varyanslarıyla ölçekli) uzaklık: normal "şehir merkezi"nden ne kadar uzak."""
        H = self.gizil(X)
        return np.sqrt(np.sum(H ** 2 / self.lam, axis=1))

    def yerel_ayarla(self, X, sekil, pencere: int = 4) -> "PCANormal":
        """Revizyon 1 (30. dal; kullanıcının "tuhaflığın tam konumu"): piksel başına kalıntı sapması (normal örneklerden)."""
        X = np.atleast_2d(np.asarray(X, np.float64))
        R = X - self.yeniden_insa(X)
        self.sekil, self.pencere = tuple(int(v) for v in sekil), int(pencere)
        self.sd = np.maximum(R.std(axis=0), 1e-9)
        return self

    def yerel_puan(self, X) -> np.ndarray:
        """En tuhaf yerel bölge: ölçekli kalıntının pencere × pencere toplamı / pencere (saf gürültüde ~N(0,1)); en büyüğü."""
        X = np.atleast_2d(np.asarray(X, np.float64))
        Z = ((X - self.yeniden_insa(X)) / self.sd).reshape(len(X), -1, *self.sekil[-2:])
        p = self.pencere
        S = np.pad(Z.cumsum(-1).cumsum(-2), ((0, 0), (0, 0), (1, 0), (1, 0)))
        kutu = S[..., p:, p:] - S[..., :-p, p:] - S[..., p:, :-p] + S[..., :-p, :-p]
        return kutu.reshape(len(X), -1).max(axis=1) / p

    def harita(self, x, sekil=None) -> np.ndarray:
        """Kalıntı ısı haritası |x − x̂| (isteğe bağlı özgün biçimine döndürülür)."""
        x = np.asarray(x, np.float64).ravel()
        r = np.abs(x - self.yeniden_insa(x)[0])
        return r.reshape(sekil) if sekil is not None else r

    def sozluk(self) -> dict:
        d = {"tur": self.tur, "aciklanan": self.aciklanan, "en_cok_k": self.en_cok_k, "k": self.k,
             "mu": self.mu.tolist(), "W": self.W.tolist(), "lam": self.lam.tolist()}
        if self.sd is not None:
            d.update(sekil=list(self.sekil), pencere=self.pencere, sd=self.sd.tolist())
        return d


class Kalibrasyon:
    """Sıfır dünya (B) örneklerinden: puanların yüzdelik sırası → birleşik puan s = max(F_hata, F_uzaklık[, F_yerel]);
    p = B'de s'yi aşan payı (+1 düzeltmesiyle); FAR = B'de p'si en az o kadar küçük olanların saatlik hızı."""

    def uydur(self, model, Xb, saat: float) -> "Kalibrasyon":
        self.e_b = np.sort(model.hata(Xb))
        self.d_b = np.sort(model.gizil_uzaklik(Xb))
        self.l_b = np.sort(model.yerel_puan(Xb)) if getattr(model, "sd", None) is not None else None
        self.saat = float(saat)
        self.s_b = np.sort(self._s(model, Xb))
        return self

    def _s(self, model, X) -> np.ndarray:
        fe = np.searchsorted(self.e_b, model.hata(X), side="right") / len(self.e_b)
        fd = np.searchsorted(self.d_b, model.gizil_uzaklik(X), side="right") / len(self.d_b)
        s = np.maximum(fe, fd)
        if self.l_b is not None:
            s = np.maximum(s, np.searchsorted(self.l_b, model.yerel_puan(X), side="right") / len(self.l_b))
        return s

    def p(self, model, X) -> np.ndarray:
        s = self._s(model, X)
        n = len(self.s_b)
        return (1 + n - np.searchsorted(self.s_b, s, side="left")) / (n + 1)

    def far_saatte(self, model, X) -> np.ndarray:
        s = self._s(model, X)
        return (len(self.s_b) - np.searchsorted(self.s_b, s, side="left")) / self.saat


def kaydet(yol: str, model) -> None:
    with open(yol, "w", encoding="utf-8") as f:
        json.dump(model.sozluk(), f)


def yukle(yol: str):
    with open(yol, encoding="utf-8") as f:
        d = json.load(f)
    if d["tur"] != "pca":
        raise ValueError(f"bilinmeyen model türü: {d['tur']}")
    m = PCANormal(d["aciklanan"], d["en_cok_k"])
    m.k, m.mu, m.W, m.lam = d["k"], np.array(d["mu"]), np.array(d["W"]), np.array(d["lam"])
    if "sd" in d:
        m.sekil, m.pencere, m.sd = tuple(d["sekil"]), d["pencere"], np.array(d["sd"])
    return m
