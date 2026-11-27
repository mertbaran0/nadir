"""Kalıntı muayenesi çekirdeği (42. dal; tasarım docs/superpowers/specs/2026-11-19-kalinti-muayenesi-design.md): "?" için
doktor gibi düşünen motorun alandan bağımsız parçaları — karo p'lerinin Fisher birleştirmesi, sıfır dünyalarla deneysel p,
Benjamini–Hochberg, olağandışı bölgeler (4-komşu), dönüşüm bulgusu (korundu/bozuldu/belirsiz), Laplace'lı olabilirlik
tabloları ve ayırıcı tanı motoruyla teşhis. Bağlı: numpy, cekirdek.hipotez.
"""
from __future__ import annotations

from collections import Counter
from math import exp, lgamma, log

import numpy as np

from cekirdek.hipotez import BILINMIYOR, AyiriciTani, Hipotez, Test


def fisher_p(p) -> float:
    """Fisher: X = −2 Σ ln p ~ χ²(2k); çift serbestlik derecesinde kapalı biçim: sf = e^{−x/2} Σ_{i<k} (x/2)^i / i!."""
    p = np.clip(np.asarray(p, float), 1e-300, 1.0)
    k = p.size
    if k == 0:
        return 1.0
    h = -np.sum(np.log(p))                 # x/2
    terimler = [i * log(h) - h - lgamma(i + 1) if h > 0 else (0.0 if i == 0 else -np.inf) for i in range(k)]
    m = max(terimler)
    return float(min(1.0, exp(m) * sum(exp(t - m) for t in terimler)))


def deneysel_p(deger: float, null) -> float:
    """(1 + #{null ≥ değer}) / (1 + n): sıfır dünyalardan kalibre p; alt sınırı 1/(n+1)."""
    null = np.asarray(null, float)
    return float((1 + np.sum(null >= deger)) / (1 + null.size))


def bh(p, q: float = 0.05) -> np.ndarray:
    """Benjamini–Hochberg; girdi şekliyle aynı mantıksal maske döner."""
    p = np.asarray(p, float)
    if p.size == 0:
        return np.zeros(p.shape, bool)
    duz = p.ravel()
    sira = np.argsort(duz)
    n = duz.size
    gecen = duz[sira] <= q * np.arange(1, n + 1) / n
    out = np.zeros(n, bool)
    if gecen.any():
        out[sira[: int(np.max(np.flatnonzero(gecen))) + 1]] = True
    return out.reshape(p.shape)


def bolgeler(maske) -> list[list[tuple[int, int]]]:
    """2B mantıksal maskenin 4-komşu bağlı bileşenleri."""
    m = np.asarray(maske, bool)
    gor = np.zeros_like(m)
    out = []
    for i, j in zip(*np.nonzero(m)):
        if gor[i, j]:
            continue
        yigin, parca = [(i, j)], []
        gor[i, j] = True
        while yigin:
            a, b = yigin.pop()
            parca.append((int(a), int(b)))
            for da, db in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                x, y = a + da, b + db
                if 0 <= x < m.shape[0] and 0 <= y < m.shape[1] and m[x, y] and not gor[x, y]:
                    gor[x, y] = True
                    yigin.append((x, y))
        out.append(parca)
    return out


def bulgu_sinifi(oran: float, null_oranlar, alt: float = 5.0, ust: float = 25.0) -> str:
    """Dönüşümden sonraki/önceki istatistik oranı, sıfır dünya bölgelerindeki oranların dağılımıyla: alt yüzdelikten küçükse
    "bozuldu", üst yüzdelikten büyük ya da eşitse "korundu", arası "belirsiz"."""
    null = np.asarray(null_oranlar, float)
    null = null[np.isfinite(null)]
    if not np.isfinite(oran) or null.size < 5:
        return "belirsiz"
    if oran < np.percentile(null, alt):
        return "bozuldu"
    if oran >= np.percentile(null, ust):
        return "korundu"
    return "belirsiz"


def desen_tablosu(sayim: dict[str, Counter], sonuclar: list[str]) -> dict[str, dict[str, float]]:
    """Olabilirlik tablosu: P(sonuç | H) = (sayım + 1) / (toplam + |sonuçlar|)."""
    out = {}
    for h, c in sayim.items():
        n = sum(c[s] for s in sonuclar)
        out[h] = {s: (c[s] + 1) / (n + len(sonuclar)) for s in sonuclar}
    return out


def teshis(bulgular: dict[str, str], tablolar: dict[str, dict[str, dict[str, float]]],
           onsel: dict[str, float] | None = None, bilinmiyor_onsel: float = 0.05) -> dict:
    """Bulgular (test → sonuç) ayırıcı tanı motoruna verilir. Her test bir kez, bilgi kazancı sırasıyla. Dönüş: karar,
    sonsal, yapılan testler ve en ayırt edici test (sonsala en büyük katkıyı yapan)."""
    hipotezler = sorted({h for t in tablolar.values() for h in t})
    testler = [Test(ad, 1.0, tuple(next(iter(t.values())).keys()), t) for ad, t in tablolar.items() if ad in bulgular]
    H = [Hipotez(h, (onsel or {}).get(h, 1.0)) for h in hipotezler]
    motor = AyiriciTani(H, testler, bilinmiyor_onsel)

    def olc(ad):
        return bulgular[ad] if bulgular[ad] in motor.T[ad].sonuclar else motor.T[ad].sonuclar[0]
    r = motor.calistir(olc, azami=len(testler))
    for t in testler:                                   # durma eşiğine rağmen tüm bulgular kayda girsin
        if t.ad not in {y["test"] for y in r["yapilan"]}:
            motor.uygula(t.ad, olc(t.ad))
    s = motor.sonsal()
    karar = max(s, key=s.get)
    katkı = {}
    for y in motor.yapilan:
        once, sonra = y["once"], y["sonra"]
        katkı[y["test"]] = abs(sonra.get(karar, 0) - once.get(karar, 0))
    return {"karar": karar, "sonsal": s, "yapilan": [{"test": y["test"], "sonuc": y["sonuc"]} for y in motor.yapilan],
            "en_ayirt_edici": max(katkı, key=katkı.get) if katkı else None, "bilinmiyor": s.get(BILINMIYOR, 0.0)}
