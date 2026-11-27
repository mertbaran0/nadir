"""Ayırıcı tanı motoru (yol haritası 6c, hipotez üreteci; yöntem: kullanıcının beyin fırtınası 8). Alana bağımsız:
hipotezler (önsel + Occam "tesaduf" cezası) ve testler (maliyet + olabilirlik tablosu) modülden gelir; motor, beklenen
bilgi kazancı / maliyet oranı en yüksek testi seçer, Bayes ile günceller, sonsalı 1e-3'ün altına düşeni eler, en olası
hipotez 0.95'i geçince ya da test kalmayınca durur. BİLİNMİYOR her zaman yarışır (her sonuca eşit olabilirlik).
Dil modeli kullanılmaz; çıktı kanıt değil, sınanmış tahmindir. Bağlı: numpy.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Callable, Mapping

import numpy as np

BILINMIYOR = "BILINMIYOR"
ELEME = 1e-3
DURMA = 0.95
OCCAM = 0.1   # tesaduf başına önsel çarpanı


@dataclass(frozen=True)
class Hipotez:
    ad: str
    onsel: float
    tesaduf: int = 0
    aciklama: str = ""


@dataclass(frozen=True)
class Test:
    ad: str
    maliyet: float
    sonuclar: tuple[str, ...]
    olabilirlik: Mapping[str, Mapping[str, float]]   # {hipotez: {sonuç: P}}
    aciklama: str = ""

    def p(self, hipotez: str, sonuc: str) -> float:
        if hipotez == BILINMIYOR:
            return 1.0 / len(self.sonuclar)
        return float(self.olabilirlik[hipotez][sonuc])


Test.__test__ = False  # pytest bunu test sınıfı sanmasın


def _entropi(p: np.ndarray) -> float:
    p = p[p > 0]
    return float(-(p * np.log2(p)).sum())


class AyiriciTani:
    def __init__(self, hipotezler: list[Hipotez], testler: list[Test], bilinmiyor_onsel: float = 0.05):
        self.H = list(hipotezler)
        self.T = {t.ad: t for t in testler}
        ham = {h.ad: h.onsel * OCCAM ** h.tesaduf for h in self.H}
        z = sum(ham.values())
        self._p = {k: (1 - bilinmiyor_onsel) * v / z for k, v in ham.items()}
        self._p[BILINMIYOR] = bilinmiyor_onsel
        self.yapilan: list[dict] = []

    def sonsal(self) -> dict[str, float]:
        return dict(self._p)

    def elenenler(self) -> list[str]:
        return [k for k, v in self._p.items() if v < ELEME and k != BILINMIYOR]

    def _kazanc(self, t: Test) -> float:
        ad = list(self._p)
        p = np.array([self._p[a] for a in ad])
        h0 = _entropi(p)
        beklenen = 0.0
        for s in t.sonuclar:
            lik = np.array([t.p(a, s) for a in ad])
            ps = float(lik @ p)
            if ps > 0:
                beklenen += ps * _entropi(lik * p / ps)
        return h0 - beklenen

    def siradaki(self) -> Test | None:
        kalan = [t for t in self.T.values() if t.ad not in {y["test"] for y in self.yapilan}]
        if not kalan:
            return None
        return max(kalan, key=lambda t: self._kazanc(t) / t.maliyet)

    def uygula(self, test: str, sonuc: str) -> None:
        t = self.T[test]
        once = self.sonsal()
        yeni = {a: v * t.p(a, sonuc) for a, v in self._p.items()}
        z = sum(yeni.values())
        self._p = {a: v / z for a, v in yeni.items()}
        self.yapilan.append({"test": test, "sonuc": sonuc, "kazanc_bit": None, "once": once, "sonra": self.sonsal()})

    def calistir(self, olc: Callable[[str], str], azami: int | None = None) -> dict:
        """olc(test adı) → sonuç. En olası hipotez DURMA'yı geçene ya da test bitene kadar."""
        while max(self._p.values()) < DURMA and (azami is None or len(self.yapilan) < azami):
            t = self.siradaki()
            if t is None:
                break
            k = self._kazanc(t)
            self.uygula(t.ad, olc(t.ad))
            self.yapilan[-1]["kazanc_bit"] = k
        s = self.sonsal()
        karar = max(s, key=s.get)
        return {"karar": karar, "sonsal": s, "elenen": self.elenenler(),
                "kalanlar": sorted([k for k, v in s.items() if v >= ELEME], key=lambda k: -s[k]),
                "yapilan": [{"test": y["test"], "sonuc": y["sonuc"], "kazanc_bit": y["kazanc_bit"]} for y in self.yapilan],
                "kesin": s[karar] >= DURMA}
