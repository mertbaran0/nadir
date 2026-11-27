"""Katalog dışı adayların doğrulama testleri (sınıflandırıcıdan bağımsız; ham 81.92 µs veri, seyreltme yok):
(1) tam çözünürlükte ince DM ızgarasıyla yeniden arama, (2) alt bant tutarlılığı (bant 4'e bölünür: kaç alt bantta aynı
anda anlamlı), (3) DM kümelenmesinin ampirik boş dağılımla (yanlış adayların ölçülen DM'leri) anlamlılığı. Testlerin gücü
kontrol gruplarında (katalogla eşleşen darbeler / ters adaylar) ölçülür. Bağlı: moduller.rf.arama, gercek.tarama, kiyas.
"""
from __future__ import annotations

from math import comb

import numpy as np

from gercek.tarama import normallestir
from kiyas.yontemler import zdmf
from moduller.rf.arama import _hazirla, dedisperse
from sentetik.fizik import K_DM, dm_gecikme_s

TAM_KUTULAR = (1, 2, 3, 4, 6, 9, 14, 20, 30, 45, 68, 100, 150, 225, 340)  # 81.92 µs örnek (en geniş ≈ 28 ms)
ZAMAN_TOLERANS_S = 0.02
ALTBANT = 4
ALTBANT_ESIK = 5.0  # saf gürültüde (sentetik, 96 ölçüm) en yüksek 4.3 → 5 (kontrol gruplarına bakmadan seçildi)


def _kesit(dosya, t_s: float, dm_ust: float, yon: str = "ileri", yontem: str = "zdmf"):
    """Kesit ve "sanal" başlangıç zamanı: (t_s − t_bas)/tsamp adayın kesitteki indeksi. Ters yönde (negatif kontrol)
    pencere adayın öncesine uzanır ve zaman çevrilir; döndürülen t_bas o çevrilmiş eksene göredir."""
    g = dosya.geometri
    supurme = K_DM * dm_ust * (g.f.min() ** -2 - g.f.max() ** -2)
    t0, t1 = (t_s - 0.4, t_s + supurme + 0.6) if yon == "ileri" else (t_s - supurme - 0.6, t_s + 0.4)
    t0, t1 = max(t0, 0.0), min(t1, dosya.sure_s)
    bas = int(t0 / g.tsamp_s)
    n = int((t1 - t0) / g.tsamp_s)
    z, m = normallestir(dosya.parca(bas, n))
    t_bas = bas * g.tsamp_s
    if yon == "ters":
        z = z[:, ::-1].copy()
        t_bas = 2 * t_s - t_bas - (z.shape[1] - 1) * g.tsamp_s
    if yontem == "zdmf":
        z = zdmf(z)
    else:  # 13. dal: ör. svd_prizma
        from kiyas.yontemler import YONTEMLER
        z = np.array(YONTEMLER[yontem](z, g), dtype=np.float64)
    z[~m] = 0.0
    return z, m, t_bas, g


def tam_cozunurluk(dosya, t_s: float, dm: float, dm_yari: float = 15.0, yon: str = "ileri", yontem: str = "zdmf") -> dict:
    """Aday çevresinde (±ZAMAN_TOLERANS_S) ince DM ızgarasıyla en iyi kutu S/N'si; t_s bandın tepesindeki merkez."""
    z, m, t_bas, g = _kesit(dosya, t_s, dm + dm_yari, yon, yontem)
    f = g.f[m]
    adim = g.tsamp_s / (K_DM * (f.min() ** -2 - f.max() ** -2))
    i0 = int(round((t_s - t_bas) / g.tsamp_s))
    tol = int(round(ZAMAN_TOLERANS_S / g.tsamp_s))
    en = {"snr": -np.inf}
    for d in np.arange(max(dm - dm_yari, 0.0), dm + dm_yari + adim, adim):
        # yalnız tüm aktif kanalların katkı verdiği bölge (kuyrukta eksik kanal → küçük σ → şişmiş S/N)
        gecerli = z.shape[1] - int(np.ceil(dm_gecikme_s(float(d), f, g.f[0]).max() / g.tsamp_s))
        r, sig = _hazirla(dedisperse(z, float(d), g)[:gecerli], g.tsamp_s)
        if sig <= 0:
            continue
        S = np.concatenate([[0.0], np.cumsum(r)])
        for w in TAM_KUTULAR:
            a, b = max(i0 - tol - w // 2, 0), min(i0 + tol - w // 2, r.size - w)
            if b <= a:
                continue
            s = (S[a + w:b + w] - S[a:b]) / (sig * np.sqrt(w))
            j = int(np.argmax(s))
            if s[j] > en["snr"]:
                en = {"snr": float(s[j]), "dm": float(d), "w_s": w * g.tsamp_s,
                      "t_s": t_bas + (a + j + w / 2) * g.tsamp_s}
    return en


def altbant_tutarlilik(dosya, t_s: float, dm: float, w_s: float, yon: str = "ileri", yontem: str = "zdmf") -> dict:
    """Aktif bant ALTBANT parçaya bölünür; her parçada (adayın DM'inde hizalı) beklenen zamanda, parçanın kendi genişliğiyle
    (≤ 4w; kanal içi yayılma alt bantta farklı) en iyi kutu S/N'si.
    anlamli: S/N ≥ ALTBANT_ESIK olan parça sayısı; yayilim_w: anlamlı parçaların varış zamanlarının std'si / genişlik."""
    z, m, t_bas, g = _kesit(dosya, t_s, dm, yon, yontem)
    w = max(int(round(w_s / g.tsamp_s)), 1)
    n = z.shape[1]
    kay = np.rint(dm_gecikme_s(dm, g.f, g.f[0]) / g.tsamp_s).astype(int)
    merkez = int(round((t_s - t_bas) / g.tsamp_s))
    ara = 2 * w + 2
    snr, konum = [], []
    for grup in np.array_split(np.flatnonzero(m), ALTBANT):
        s = np.zeros(n)
        for c in grup:
            if kay[c] < n:
                s[: n - kay[c]] += z[c, kay[c]:]
        s = s[: n - int(kay[grup].max())]  # yalnız tüm kanalların katkı verdiği bölge
        disari = np.ones(s.size, bool)
        disari[max(merkez - 6 * w - 50, 0):merkez + 6 * w + 50] = False
        med = float(np.median(s[disari]))
        sig = max(1.4826 * float(np.median(np.abs(s[disari] - med))), 1e-12)
        S = np.concatenate([[0.0], np.cumsum(s - med)])
        en, yer = -np.inf, merkez
        for ww in (k for k in TAM_KUTULAR if k <= 4 * w):  # alt bandın kendi (kanal içi yayılmalı) genişliği
            a, b = max(merkez - ara - ww // 2, 0), min(merkez + ara - ww // 2, s.size - ww)
            if b <= a:
                continue
            v = (S[a + ww:b + ww] - S[a:b]) / (sig * np.sqrt(ww))
            j = int(np.argmax(v))
            if v[j] > en:
                en, yer = float(v[j]), a + j + ww / 2
        snr.append(en)
        konum.append(yer)
    snr, konum = np.array(snr), np.array(konum)
    an = snr >= ALTBANT_ESIK
    return {"altbant_snr": snr.round(2).tolist(), "anlamli": int(an.sum()),
            "yayilim_w": float(konum[an].std() / w) if an.sum() > 1 else 0.0}


def ampirik_p(dms, bos_dms, pencere: tuple[float, float]) -> tuple[float, float]:
    """Adayların k'sı pencerede; yanlış adaylarda pencere kesri q (ölçülen). P(≥ k | Binom(n, q)) ve beklenen n·q."""
    dms, bos = np.asarray(dms, float), np.asarray(bos_dms, float)
    n = dms.size
    k = int(np.sum((dms >= pencere[0]) & (dms <= pencere[1])))
    q = float(np.mean((bos >= pencere[0]) & (bos <= pencere[1]))) if bos.size else 0.0
    p = sum(comb(n, i) * q ** i * (1 - q) ** (n - i) for i in range(k, n + 1))
    return float(p), n * q
