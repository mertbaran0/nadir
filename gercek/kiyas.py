"""Tarama adaylarını yayımlanmış katalogla kıyaslar: parça sınırındaki çift adayları birleştirir, adayları katalog
darbeleriyle bire bir eşler (|Δt| ≤ tolerans), S/N eşiğine göre geri kazanım eğrisi çıkarır ve eşiği ters zaman
(negatif kontrol) adaylarından seçer — katalog eşik seçiminde kullanılmaz. Bağlı: gercek.katalog.
"""
from __future__ import annotations

import csv
from dataclasses import dataclass

import numpy as np

ESLESME_TOLERANS_S = 0.05
BIRLESTIRME_S = 0.084  # en geniş kutu (128 × 655 µs)


@dataclass(frozen=True)
class Aday:
    t_s: float
    dm: float
    w_s: float
    snr: float


def aday_oku(yol: str) -> list[Aday]:
    with open(yol, encoding="utf-8") as f:
        return [Aday(float(r["t_s"]), float(r["dm"]), float(r["w_s"]), float(r["snr"]))
                for r in csv.DictReader(f) if r["t_s"]]


def birlestir(adaylar: list[Aday], bosluk_s: float = BIRLESTIRME_S) -> list[Aday]:
    """Zamanda bosluk_s'den yakın adaylar tek olay: en yüksek S/N'li kalır."""
    a = sorted(adaylar, key=lambda x: x.t_s)
    out: list[Aday] = []
    grup: list[Aday] = []
    for x in a:
        if grup and x.t_s - grup[-1].t_s > bosluk_s:
            out.append(max(grup, key=lambda y: y.snr))
            grup = []
        grup.append(x)
    if grup:
        out.append(max(grup, key=lambda y: y.snr))
    return out


def eslestir(katalog, adaylar: list[Aday], tolerans_s: float = ESLESME_TOLERANS_S) -> dict:
    """Bire bir: en yakın çiftler önce. {katalog kimliği: aday}."""
    ciftler = []
    zaman = np.array([a.t_s for a in adaylar])
    for d in katalog:
        if zaman.size == 0:
            break
        yakin = np.flatnonzero(np.abs(zaman - d.t_s) <= tolerans_s)
        ciftler += [(abs(zaman[j] - d.t_s), d.kimlik, int(j)) for j in yakin]
    out, kullanilan = {}, set()
    for _, k, j in sorted(ciftler):
        if k not in out and j not in kullanilan:
            out[k] = adaylar[j]
            kullanilan.add(j)
    return out


def egri(katalog, adaylar: list[Aday], esikler) -> dict:
    out = {}
    for e in esikler:
        ust = [a for a in adaylar if a.snr >= e]
        es = eslestir(katalog, ust)
        out[e] = {"bulunan": len(es), "geri_kazanim": len(es) / max(len(katalog), 1),
                  "katalog_disi": len(ust) - len(es)}
    return out


def esik_sec(ters_adaylar: list[Aday], sure_saat: float, saatte: float = 1.0, izgara=None) -> float:
    """Ters zaman adaylarında yanlış alarm hızı ≤ saatte olan en küçük eşik."""
    izgara = np.round(np.arange(6.0, 30.01, 0.1) if izgara is None else np.asarray(izgara), 1)
    s = np.array([a.snr for a in ters_adaylar])
    for e in izgara:
        if np.sum(s >= e) <= saatte * sure_saat:
            return float(e)
    return float(izgara[-1])


DM_SINIR_PAYI = 2.0  # pc/cm³: en iyi DM arama sınırına bu kadar yakınsa tepe aralığın içinde değil (önceden seçildi)


def gecerli(a: Aday, dm_aralik: tuple[float, float], w_max_s: float, sure_s: float, f_ust: float, f_alt: float) -> bool:
    """Önceden tanımlı, fiziksel gerekçeli aday kuralları (ters zaman kontrolündeki yanlış adayların izlerinden; katalog
    kullanılmadı): (1) DM tepesi arama aralığının içinde olmalı, (2) genişlik en geniş kutudan küçük olmalı (aksi hâlde
    tepe kapsanmıyor / yavaş taban), (3) adayın DM'indeki frekans süpürmesi dosyanın içinde bitmeli (eksik süpürme)."""
    from sentetik.fizik import K_DM
    if a.dm <= dm_aralik[0] + DM_SINIR_PAYI or a.dm >= dm_aralik[1] - DM_SINIR_PAYI:
        return False
    if a.w_s >= w_max_s * 0.999:
        return False
    supurme = K_DM * a.dm * (f_alt ** -2 - f_ust ** -2)
    return a.t_s + supurme + a.w_s <= sure_s
