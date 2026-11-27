"""Ortak zemin ayırma yöntemleri (11. dal, beyin fırtınası 1): gerçek veride tüm kanallarda sürekli birlikte dalgalanan
zemini, aranan dispers darbeye zarar vermeden ayırmanın farklı "bakış açıları". Her yöntem bileşen + temiz döndürür
(korunum: x = temiz + bileşen); maskeli (tümü sıfır) kanallara dokunulmaz. Sabitler sonuçlardan önce seçildi (tasarım:
docs/superpowers/specs/2026-11-09-zemin-yarisi-design.md). Bağlı: numpy, sentetik.olcum (kayan medyan).
"""
from __future__ import annotations

import numpy as np
from numpy.lib.stride_tricks import sliding_window_view

from sentetik.olcum import kayan_medyan

HIZLI_PENCERE_S = 0.25   # hızlı avcı: kanal başına taban penceresi
KALBUR_S = 0.1           # kalbur: bundan geniş yapılar tutulur (en geniş darbe + kanal içi yayılma ~40 ms)
ETIKET_Z = 3.0           # etiketle: ortak zeminin sağlam z-değeri bu sınırı aşan örnekler maskelenir


def _aktif(x: np.ndarray) -> np.ndarray:
    return np.any(x != 0, axis=1)


def _ortak(x: np.ndarray, a: np.ndarray) -> np.ndarray:
    return np.median(x[a], axis=0)


def medyan_zemin(x, geo):
    """Antikor: ortak zemin = aktif kanalların MEDYANI (birkaç kanaldaki darbe 'yabancı' kalır); kanal kazancı EKK."""
    a = _aktif(x)
    b = np.zeros_like(x)
    if a.sum() < 3:
        return b
    r = _ortak(x, a)
    rr = float(r @ r)
    if rr > 0:
        b[a] = ((x[a] @ r) / rr)[:, None] * r[None, :]
    return b


def komsu_fark(x, geo):
    """Diferansiyel: her aktif kanaldan (aktif sırada) komşularının ortalaması çıkarılır — ortak kip bastırma."""
    a = np.flatnonzero(_aktif(x))
    b = np.zeros_like(x)
    for i, c in enumerate(a):
        kom = [a[j] for j in (i - 1, i + 1) if 0 <= j < a.size]
        b[c] = x[kom].mean(axis=0)
    return b


def svd_prizma(x, geo):
    """Prizma: aktif kanal × zaman SVD; tekil değeri beyaz gürültünün Marchenko–Pastur üst sınırını (σ(√C+√T)) aşan
    kipler zemin sayılır. σ, kanal başına ardışık fark MAD'inden (yavaş zeminden etkilenmez)."""
    a = _aktif(x)
    b = np.zeros_like(x)
    X = x[a]
    if X.shape[0] < 3:
        return b
    d = np.diff(X, axis=1)
    sig = float(np.median(1.4826 * np.median(np.abs(d - np.median(d, axis=1, keepdims=True)), axis=1))) / np.sqrt(2)
    U, S, Vt = np.linalg.svd(X, full_matrices=False)
    k = int(np.sum(S > sig * (np.sqrt(X.shape[0]) + np.sqrt(X.shape[1]))))
    if k:
        b[a] = (U[:, :k] * S[:k]) @ Vt[:k]
    return b


def hizli_avci(x, geo):
    """Avcı: zeminden hızlı ol — kanal başına kısa pencereli kayan medyan taban."""
    a = np.flatnonzero(_aktif(x))
    b = np.zeros_like(x)
    p = max(int(round(HIZLI_PENCERE_S / geo.tsamp_s)), 3)
    for c in a:
        b[c] = kayan_medyan(x[c], p)
    return b


def _acilis(v: np.ndarray, L: int) -> np.ndarray:
    """Morfolojik açılış (önce en küçük, sonra en büyük süzgeç; kenarlar uç değerle doldurulur)."""
    h = L // 2
    p = np.pad(v, (h, L - 1 - h), mode="edge")
    e = sliding_window_view(p, L).min(axis=-1)
    p2 = np.pad(e, (L - 1 - h, h), mode="edge")
    return sliding_window_view(p2, L).max(axis=-1)


def kalbur(x, geo):
    """Anne/yavru koyun: kanal başına beyaz top-hat — KALBUR_S'den geniş parlak yapılar (zemin) bileşene, dar olanlar
    (darbe) temize. Gürültüye karşı açılış hafif düzleştirilmiş seride (yapı elemanının 1/10'u) hesaplanır."""
    a = np.flatnonzero(_aktif(x))
    b = np.zeros_like(x)
    L = max(int(round(KALBUR_S / geo.tsamp_s)), 3)
    k = max(L // 10, 1)
    for c in a:
        v = np.convolve(x[c], np.ones(k) / k, mode="same") if k > 1 else x[c]
        b[c] = _acilis(v, L)
    return b


def etiketle(x, geo):
    """Virüs: ortak zeminin sağlam z-değeri ETIKET_Z'yi aşan örnekler tüm aktif kanallarda maskelenir (silinmez:
    maskelenen değerler bileşende saklanır)."""
    a = _aktif(x)
    b = np.zeros_like(x)
    if a.sum() < 3:
        return b
    r = _ortak(x, a)
    med = float(np.median(r))
    s = max(1.4826 * float(np.median(np.abs(r - med))), 1e-12)
    m = np.abs(r - med) / s > ETIKET_Z
    b[np.ix_(a, m)] = x[np.ix_(a, m)]
    return b


YONTEMLER = {"medyan_zemin": medyan_zemin, "komsu_fark": komsu_fark, "svd_prizma": svd_prizma,
             "hizli_avci": hizli_avci, "kalbur": kalbur, "etiketle": etiketle}


def ayir(ad: str, x: np.ndarray, geo) -> tuple[np.ndarray, np.ndarray]:
    """(temiz, bileşen); temiz + bileşen = x; maskeli kanallar 0 kalır."""
    x = np.asarray(x, dtype=np.float64)
    b = YONTEMLER[ad](x, geo)
    b[~_aktif(x)] = 0.0
    return x - b, b
