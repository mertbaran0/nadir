"""Aggarwal ve ark. 2021 FRB 121102 darbe kataloğunu okur (all_bursts_bary.csv; satır = darbe bileşeni). Her darbe için
tespit zamanı (dosya başından saniye, bandın tepesine göre), Heimdall DM'i ve S/N'si `cand_id` alanından alınır;
çok bileşenli darbeler (B3.1, B3.2) tek darbe sayılır. Bağlı: csv, re.
"""
from __future__ import annotations

import csv
import os
import re
from dataclasses import dataclass

KATALOG_YOLU = os.path.join("data", "gercek", "katalog", "all_bursts_bary.csv")
_DESEN = re.compile(r"^cand_tstart_([0-9.]+)_tcand_([0-9.]+)_dm_([0-9.]+)_snr_([0-9.]+)$")


@dataclass(frozen=True)
class Darbe:
    kimlik: str
    gun: str            # MJD gün (dosya seçimi): "57644" / "57645"
    tstart_mjd: float
    t_s: float          # dosya başından, bandın tepesinde
    dm: float           # Heimdall arama DM'i
    snr: float          # Heimdall S/N
    bilesen: int


def katalog_oku(yol: str = KATALOG_YOLU) -> list[Darbe]:
    with open(yol, encoding="utf-8") as f:
        satirlar = list(csv.DictReader(f))
    gruplar: dict[str, list[dict]] = {}
    for r in satirlar:
        m = _DESEN.match(r["cand_id"])
        if not m:
            raise ValueError(f"cand_id ayrıştırılamadı: {r['cand_id']!r}")
        gruplar.setdefault(r["bidx"].split(".")[0], []).append(m.groups())
    out = []
    for k, g in gruplar.items():
        if len(set(g)) != 1:
            raise ValueError(f"{k}: bileşenlerin cand_id'leri farklı")
        ts, tc, dm, snr = g[0]
        out.append(Darbe(k, ts.split(".")[0], float(ts), float(tc), float(dm), float(snr), len(g)))
    return sorted(out, key=lambda b: (b.tstart_mjd, b.t_s))
