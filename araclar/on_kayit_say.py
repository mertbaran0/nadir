"""Ön kayıt kaydını (D = durduruldu, toplama girmez) (docs/makale/on_kayit_kaydi.md) sayar: kaç kapı, kaçı tuttu/tutmadı/sınırda/kısmen, kaç ayrı ön kayıt.
Neden: makaledeki "N pre-registered gates, M failed" cümlesi elle değil tablodan gelsin. Bağlı: yalnız standart kitaplık.
"""
from __future__ import annotations

import os
import sys


def say(metin: str) -> dict:
    out = {"toplam": 0, "T": 0, "X": 0, "S": 0, "K": 0, "D": 0}
    kayitlar = set()
    for satir in metin.splitlines():
        h = [x.strip() for x in satir.strip().strip("|").split("|")]
        if len(h) != 6 or h[4] not in ("T", "X", "S", "K", "D"):
            continue
        if h[4] != "D":
            out["toplam"] += 1
        out[h[4]] += 1
        kayitlar.add(h[1].split(" (")[0].replace(" Ek 1", "").replace(" Ek", ""))
    out["on_kayit"] = len(kayitlar)
    return out


if __name__ == "__main__":
    kok = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    yol = sys.argv[1] if len(sys.argv) > 1 else os.path.join(kok, "docs", "makale", "on_kayit_kaydi.md")
    print(say(open(yol, encoding="utf-8").read()))
