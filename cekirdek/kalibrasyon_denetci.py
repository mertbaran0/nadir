"""Kalibrasyon denetçisi (41. dal; tasarım docs/superpowers/specs/2026-11-19-bilim-dongusu-design.md, Bölüm B): sıfır
dünya ailelerini her koşuda kendiliğinden sınar (a: sinyal sızdırıyor mu, b: aletin parazit davranışını koruyor mu, c: kendi
içinde tutarlı mı), geçersizi siler, uyuşmazlıkta hızı aralık olarak bildirir ve bir kalibrasyon sertifikası üretir.
Fizik bilmez; yalnız numpy.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from math import comb, lgamma

import numpy as np


@dataclass
class Aile:
    """Bir sıfır dünya ailesi. Puanlar: dedektörün dünya adaylarına verdiği puanlar (eşik ve denetim kümeleri ayrı).
    sizinti: (sızan, eklenen) — ailede bulunan eklenmiş bilinen sinyal sayısı. alet_*: parazit tarafı bölgesindeki
    adayların bir özelliği (ör. S/N), gerçek veride ve ailenin dünyalarında; uzunluk = sayım."""
    ad: str
    yok_ettigi: tuple[str, ...]
    esik_puan: np.ndarray
    esik_saat: float
    denetim_puan: np.ndarray | None = None
    denetim_saat: float = 0.0
    sizinti: tuple[int, int] | None = None
    alet_gercek: np.ndarray | None = None
    alet_dunya: np.ndarray | None = None
    alet_gercek_saat: float = 0.0
    alet_dunya_saat: float = 0.0
    notlar: list[str] = field(default_factory=list)

    def __post_init__(self):
        # Puanlar float64'e çevrilir: float32 dizi ile float64 eşik NumPy 2'de float32 hassasiyetinde karşılaştırılır ve
        # eşiği belirleyen aday yanlışlıkla eşik üstü sayılır (41. dal S2'de bulundu).
        for ad in ("esik_puan", "denetim_puan", "alet_gercek", "alet_dunya"):
            v = getattr(self, ad)
            if v is not None:
                setattr(self, ad, np.asarray(v, np.float64))


def esik_kur(puan: np.ndarray, saat: float, saatte: float = 1.0) -> float:
    """En çok saatte·saat kadar puanın aşabildiği en küçük eşik (gercek.siniflandirici.puan_esigi ile aynı kural)."""
    puan = np.asarray(puan, float)
    izin = int(np.floor(saatte * saat))
    if puan.size <= izin:
        return 0.0
    s = np.sort(puan)[::-1]
    return float(np.nextafter(s[izin], np.inf))


def binom_iki_yonlu(k: int, n: int, p: float) -> float:
    """Kesin iki yönlü binom p değeri (olasılığı gözlenenden büyük olmayan sonuçların toplamı)."""
    if n == 0:
        return 1.0
    if n <= 500:
        pm = [comb(n, i) * p ** i * (1 - p) ** (n - i) for i in range(n + 1)]
    else:  # büyük sayımlarda taşmayı önlemek için logaritma uzayı
        if p <= 0.0 or p >= 1.0:
            pm = [1.0 if i == (0 if p <= 0 else n) else 0.0 for i in range(n + 1)]
        else:
            i = np.arange(n + 1)
            lg = np.vectorize(lgamma)
            lp = lgamma(n + 1) - lg(i + 1) - lg(n - i + 1) + i * np.log(p) + (n - i) * np.log1p(-p)
            pm = list(np.exp(lp))
    return float(min(1.0, sum(x for x in pm if x <= pm[k] * (1 + 1e-9))))


def ks_iki_ornek(x: np.ndarray, y: np.ndarray) -> float:
    """İki örnek Kolmogorov–Smirnov, asimptotik iki yönlü p (Kolmogorov dağılımı serisi)."""
    x, y = np.sort(np.asarray(x, float)), np.sort(np.asarray(y, float))
    n, m = x.size, y.size
    if n == 0 or m == 0:
        return 1.0
    t = np.concatenate([x, y])
    d = float(np.max(np.abs(np.searchsorted(x, t, "right") / n - np.searchsorted(y, t, "right") / m)))
    z = np.sqrt(n * m / (n + m)) * d
    if z < 1e-8:
        return 1.0
    k = np.arange(1, 101)
    return float(np.clip(2 * np.sum((-1.0) ** (k - 1) * np.exp(-2 * k ** 2 * z ** 2)), 0.0, 1.0))


def _gamma_cdf_tam(a: int, x: float) -> float:
    """Tam sayı biçimli gamma dağılımının CDF'si: P(a, x) = 1 − e^{−x} Σ_{i<a} x^i / i! (taşmasın diye log uzayında)."""
    if x <= 0:
        return 0.0
    i = np.arange(a)
    lt = i * np.log(x) - x - np.array([lgamma(j + 1) for j in range(a)])
    m = lt.max()
    return float(1.0 - np.exp(m) * np.sum(np.exp(lt - m)))


def _gamma_ters(a: int, q: float) -> float:
    lo, hi = 0.0, max(10.0, 4.0 * a + 40.0)
    for _ in range(200):
        orta = 0.5 * (lo + hi)
        if _gamma_cdf_tam(a, orta) < q:
            lo = orta
        else:
            hi = orta
    return 0.5 * (lo + hi)


def poisson_araligi(k: int, guven: float = 0.95) -> tuple[float, float]:
    """Kesin (Garwood) iki yönlü Poisson güven aralığı (sayım için; saate bölmek çağırana kalır)."""
    a = 1.0 - guven
    lo = 0.0 if k == 0 else _gamma_ters(int(k), a / 2)
    return lo, _gamma_ters(int(k) + 1, 1 - a / 2)


def _hiz_binom(k1: int, s1: float, k2: int, s2: float) -> float:
    """İki sayımın süreye göre uyumu: koşullu binom, iki yönlü."""
    if s1 <= 0 or s2 <= 0:
        return 1.0
    return binom_iki_yonlu(int(k2), int(k1 + k2), s2 / (s1 + s2))


def sinama_a(aile: Aile, tavan: tuple[int, int]) -> str:
    """Sinyal yokluğu: sızıntı oranı ön kayıtlı tavanı (sızan/eklenen) aşmamalı."""
    if aile.sizinti is None:
        return "yok"
    s, n = aile.sizinti
    if n <= 0:
        return "yok"
    return "kaldi" if s / n > tavan[0] / tavan[1] else "gecti"


def sinama_b(aile: Aile, alfa: float) -> str:
    """Alet korunumu: parazit bölgesindeki aday hızı (koşullu binom) ve özellik dağılımı (KS), gerçek veri ile dünyalarda
    ayırt edilemez olmalı."""
    if aile.alet_gercek is None or aile.alet_dunya is None or aile.alet_gercek_saat <= 0 or aile.alet_dunya_saat <= 0:
        return "yok"
    g, d = np.asarray(aile.alet_gercek, float), np.asarray(aile.alet_dunya, float)
    p_hiz = _hiz_binom(g.size, aile.alet_gercek_saat, d.size, aile.alet_dunya_saat)
    p_dag = ks_iki_ornek(g, d)
    return "kaldi" if min(p_hiz, p_dag) < alfa else "gecti"


def sinama_c(aile: Aile, esik: float, alfa: float) -> tuple[str, float]:
    """İç tutarlılık: eşik kümesindeki ve denetim kümesindeki eşik üstü hız uyumlu olmalı."""
    if aile.denetim_puan is None or aile.denetim_saat <= 0 or aile.esik_saat <= 0:
        return "yetersiz", float("nan")
    kB = int(np.sum(np.asarray(aile.esik_puan) >= esik))
    kC = int(np.sum(np.asarray(aile.denetim_puan) >= esik))
    p = _hiz_binom(kB, aile.esik_saat, kC, aile.denetim_saat)
    return ("kaldi" if p < alfa else "gecti"), p


def _kume_uclari(aile: Aile, esik: float) -> tuple[float, float]:
    """Kümeler ayrı ayrı: (en küçük küme hızı, en büyük küme Poisson üst sınırı). (c)'den kalan ailede aralığın iki
    kümeyi de kapsaması için (tasarım B.6-5)."""
    alt, ust = [], []
    for p, sa in ((aile.esik_puan, aile.esik_saat), (aile.denetim_puan, aile.denetim_saat)):
        if p is None or sa <= 0:
            continue
        k = int(np.sum(np.asarray(p) >= esik))
        alt.append(k / sa)
        ust.append(poisson_araligi(k)[1] / sa)
    return (min(alt), max(ust)) if alt else (float("nan"), float("nan"))


def _aile_hizi(aile: Aile, esik: float) -> tuple[float, float, float, int, float]:
    """(hız, alt, üst, sayım, saat): eşik ve denetim kümeleri birlikte; saat 0 olan küme dışlanır."""
    k, s = 0, 0.0
    if aile.esik_saat > 0:
        k += int(np.sum(np.asarray(aile.esik_puan) >= esik))
        s += aile.esik_saat
    if aile.denetim_puan is not None and aile.denetim_saat > 0:
        k += int(np.sum(np.asarray(aile.denetim_puan) >= esik))
        s += aile.denetim_saat
    if s <= 0:
        return float("nan"), float("nan"), float("nan"), k, s
    lo, hi = poisson_araligi(k)
    return k / s, lo / s, hi / s, k, s


def denetle(aileler: list[Aile], birincil: str = "C", tavan: tuple[int, int] = (4, 80), alfa: float = 0.01,
            saatte: float = 1.0) -> dict:
    """Karar döngüsü (tasarım B.2 ve B.6): (a) ya da (b)'den kalan aile silinir (kayıtta kalır); eşik birincil aileden
    kurulur ve sabit kalır; (c)'den kalan aile ya da aileler arası uyuşmazlık durumu "aralikli" yapar; hiç aile kalmazsa
    "yok". Hız, kalan aileler üzerinden aralık olarak bildirilir."""
    kayit, uyarilar = {}, []
    for a in aileler:
        da, db = sinama_a(a, tavan), sinama_b(a, alfa)
        sil = "a" if da == "kaldi" else ("b" if db == "kaldi" else "")
        kayit[a.ad] = {"yok_ettigi": list(a.yok_ettigi), "a": da, "b": db, "c": None, "c_p": None, "hiz": None,
                       "hiz_alt": None, "hiz_ust": None, "sayim": None, "saat": None, "silindi": bool(sil),
                       "gerekce": sil}
        if da == "yok" and db == "yok":
            uyarilar.append(f"{a.ad}: (a) ve (b) için veri yok; aile sınanmadan kullanıldı")
        elif da == "yok":
            uyarilar.append(f"{a.ad}: (a) sızıntı ölçülmedi; aile sinyal yokluğu sınanmadan kullanıldı")
    kalan = [a for a in aileler if not kayit[a.ad]["silindi"]]
    if not kalan:
        return {"durum": "yok", "birincil": None, "esik": None, "hiz": None, "aileler": kayit,
                "uyarilar": uyarilar + ["geçerli aile kalmadı; kova terfisi kapalı"]}
    adlar = sorted(a.ad for a in kalan if a.esik_saat > 0)
    if not adlar:
        return {"durum": "yok", "birincil": None, "esik": None, "hiz": None, "aileler": kayit,
                "uyarilar": uyarilar + ["eşik kümesi süresi olan aile yok; kova terfisi kapalı"]}
    b_ad = birincil if birincil in adlar else adlar[0]
    if b_ad != birincil:
        uyarilar.append(f"birincil aile {birincil} silindi ya da yok; yerine {b_ad}")
    b = next(a for a in kalan if a.ad == b_ad)
    esik = esik_kur(b.esik_puan, b.esik_saat, saatte)
    if np.asarray(b.esik_puan).size <= int(np.floor(saatte * b.esik_saat)):
        uyarilar.append("eşik tabana dayandı (eşik kümesinde izin verilenden az aday)")
    aralikli = False
    for a in kalan:
        dc, pc = sinama_c(a, esik, alfa)
        h, lo, hi, k, s = _aile_hizi(a, esik)
        ka, ku = _kume_uclari(a, esik)
        kayit[a.ad].update({"c": dc, "c_p": pc, "hiz": h, "hiz_alt": lo, "hiz_ust": hi, "sayim": k, "saat": s,
                            "kume_alt": ka, "kume_ust": ku})
        aralikli |= dc == "kaldi"
    gecerli = [kayit[a.ad] for a in kalan if np.isfinite(kayit[a.ad]["hiz"])]
    if not gecerli:
        return {"durum": "yok", "birincil": b_ad, "esik": esik, "hiz": None, "aileler": kayit,
                "uyarilar": uyarilar + ["hızı hesaplanabilen aile yok; kova terfisi kapalı"]}
    if max(r["hiz_alt"] for r in gecerli) > min(r["hiz_ust"] for r in gecerli):
        aralikli = True
        uyarilar.append("aileler arası hızlar uyuşmuyor")
    hiz = {"nokta": kayit[b_ad]["hiz"], "alt": min(min(r["hiz"], r["kume_alt"]) for r in gecerli),
           "ust": max(max(r["hiz_ust"], r["kume_ust"]) for r in gecerli)}
    return {"durum": "aralikli" if aralikli else "gecerli", "birincil": b_ad, "esik": esik, "hiz": hiz,
            "aileler": kayit, "uyarilar": uyarilar}


def cetvel(sertifika: dict, k: int, saat: float) -> dict:
    """Fiziksel boş (ör. DM yan bantları) yalnız cetveldir: sertifikayı değiştirmez, aralıkla uyumunu söyler."""
    if saat <= 0:
        return {"hiz": float("nan"), "aralik": (float("nan"), float("nan")), "uyumlu": False}
    lo, hi = poisson_araligi(int(k))
    out = {"hiz": k / saat, "aralik": (lo / saat, hi / saat), "uyumlu": False}
    if sertifika.get("hiz"):
        out["uyumlu"] = bool(out["aralik"][0] <= sertifika["hiz"]["ust"] and out["aralik"][1] >= sertifika["hiz"]["alt"])
    return out


def terfi_izni(sertifika: dict) -> bool:
    """Kalibrasyon "yok" ise hiçbir aday K1/K2'ye terfi edemez."""
    return sertifika.get("durum") in ("gecerli", "aralikli")
