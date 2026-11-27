"""Aday özellikleri (aday sınıflandırıcının girdisi): adayın DM'inde dedisperse edilmiş kesite birkaç bakış açısıyla
bakar — DM eğrisi, alt bantlar, tayf, yerel gürültü, yalıtım, genişlik. Adayın S/N'si ve DM'i doğrudan girmez
(eklenen darbelerin seçilen dağılımına bağlı kısayol olmasın). Sıfır-DM özelliği yok: ZDMF sonrası veride hep ≈ 0. Bağlı: moduller.rf.arama, sentetik.fizik.
"""
from __future__ import annotations

import numpy as np

from moduller.rf.arama import dedisperse
from sentetik.fizik import dm_gecikme_s

OZELLIKLER = ["dm_egri_3", "dm_egri_10", "dm_egri_30", "altbant_en_pay", "altbant_sayi",
              "altbant_yayilim", "tayf_acf1", "tayf_kesir", "gurultu_basiklik", "gurultu_kuyruk", "yalitim", "log_w"]
ALT_BANT = 4
ARAMA_PAYI = 50   # örnek: yanlış DM'de varışın kayabileceği pencere


def _sigma(seri: np.ndarray, haric: slice) -> tuple[float, float]:
    m = np.ones(seri.size, bool)
    m[haric] = False
    r = seri[m] if m.sum() > 20 else seri
    med = float(np.median(r))
    return med, max(1.4826 * float(np.median(np.abs(r - med))), 1e-12)


def _kutu(seri: np.ndarray, w: int, a: int, b: int, med: float, sig: float) -> tuple[float, int]:
    """[a, b) aralığında başlayan w genişlikli kutuların en büyük S/N'si ve başlangıcı."""
    a, b = max(a, 0), min(b, seri.size - w)
    if b <= a:
        return 0.0, a
    S = np.concatenate([[0.0], np.cumsum(seri - med)])
    s = (S[a + w:b + w] - S[a:b]) / (sig * np.sqrt(w))
    i = int(np.argmax(s))
    return float(s[i]), a + i


def aday_ozellikleri(z: np.ndarray, maske: np.ndarray, geo, dm: float, t0: int, w: int) -> np.ndarray:
    w = max(int(w), 1)
    n = z.shape[1]
    pul = slice(max(t0 - w - ARAMA_PAYI, 0), min(t0 + 2 * w + ARAMA_PAYI, n))
    seri = dedisperse(z, dm, geo)
    med, sig = _sigma(seri, pul)
    en, t0 = _kutu(seri, w, t0 - w, t0 + w + 1, med, sig)
    en = max(en, 1e-6)

    def dm_oran(ddm):
        v = []
        for d in (dm - ddm, dm + ddm):
            s = dedisperse(z, max(d, 0.0), geo)
            m2, g2 = _sigma(s, pul)
            v.append(_kutu(s, w, t0 - ARAMA_PAYI, t0 + ARAMA_PAYI, m2, g2)[0])
        return float(np.mean(v)) / en

    # kanal başına hizalanmış darbe penceresi → tayf ve alt bantlar
    kay = np.rint(dm_gecikme_s(dm, geo.f, geo.f[0]) / geo.tsamp_s).astype(int)
    aktif = np.flatnonzero(maske)
    tayf = np.zeros(z.shape[0])
    for c in aktif:
        a = t0 + kay[c]
        if 0 <= a and a + w <= n:
            r = np.delete(z[c], np.s_[max(a - 3 * w, 0):a + 4 * w]) if n > 10 * w else z[c]
            mc = float(np.median(r))
            sc = max(1.4826 * float(np.median(np.abs(r - mc))), 1e-12)
            tayf[c] = (z[c, a:a + w].sum() - w * mc) / (sc * np.sqrt(w))
    gruplar = np.array_split(aktif, ALT_BANT) if aktif.size >= ALT_BANT else [aktif]
    alt = np.array([tayf[g].sum() / np.sqrt(max(g.size, 1)) for g in gruplar])
    pay = np.abs(alt) / max(np.abs(alt).sum(), 1e-12)
    varis = []
    for g in gruplar:
        if g.size == 0:
            continue
        sg = np.zeros(n)
        for c in g:
            sh = kay[c]
            if sh < n:
                sg[: n - sh] += z[c, sh:]
        mg, gg = _sigma(sg, pul)
        varis.append(_kutu(sg, w, t0 - 3 * w, t0 + 3 * w + 1, mg, gg)[1])
    yayilim = float(np.std(varis)) / w if len(varis) > 1 else 0.0
    ta = tayf[aktif]
    acf = float(np.corrcoef(ta[:-1], ta[1:])[0, 1]) if ta.size > 2 and ta.std() > 0 else 0.0

    disari = np.ones(n, bool)
    disari[pul] = False
    r = seri[disari] - med if disari.sum() > 20 else seri - med
    v = float(np.mean(r * r))
    basik = float(np.log(max(np.mean(r ** 4) / v ** 2, 1e-6))) if v > 0 else float(np.log(3.0))
    kuyruk = float(np.sqrt(v)) / sig

    yan = max(_kutu(seri, w, t0 - 2 * w, t0 - 2 * w + 1, med, sig)[0], _kutu(seri, w, t0 + 2 * w, t0 + 2 * w + 1, med, sig)[0])

    d = {"dm_egri_3": dm_oran(3.0), "dm_egri_10": dm_oran(10.0), "dm_egri_30": dm_oran(30.0),
         "altbant_en_pay": float(pay.max()), "altbant_sayi": float(np.sum(alt > 2.0)), "altbant_yayilim": yayilim,
         "tayf_acf1": acf, "tayf_kesir": float(np.mean(ta > 2.0)) if ta.size else 0.0,
         "gurultu_basiklik": basik, "gurultu_kuyruk": kuyruk, "yalitim": yan / en,
         "log_w": float(np.log10(w * geo.tsamp_s))}
    return np.array([d[k] for k in OZELLIKLER])
