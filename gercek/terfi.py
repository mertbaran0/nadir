"""46b terfi deneyi (ön kayıt docs/superpowers/specs/2026-11-23-terfi-onkayit.md): gözlem başına dört şablonlu kapı (44c gibi)
+ serbest iz; sıfır gözlemlerde kalibrasyon izleri; ayrı onay verisinde T5 (terfi edilen biçim) kapısı. İş başına JSON
(araclar/yerel_46b.py). Bağlı: gercek.fikir_motoru, moduller.rf.iz, moduller.rf.sablonlar.
"""
from __future__ import annotations

import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from cekirdek.fikir import Fikir  # noqa: E402
from gercek.fikir_motoru import SINANABILIR, bolge_sec, bos_dunyalar_80, kapi  # noqa: E402
from gercek.kalinti_muayene import ekle, sentetik_arka_plan, sentetik_geo  # noqa: E402
from moduller.rf.iz import bicim_tam, iz, tanimlayici  # noqa: E402
from moduller.rf.sablonlar import uydur  # noqa: E402


def gozlem(tur: str | None, tohum: int, snr: float = 30.0):
    geo = sentetik_geo()
    rng = np.random.default_rng(tohum)
    x, m = sentetik_arka_plan(16.0, tohum, geo)
    merkez = None
    if tur:
        merkez = int(rng.integers(int(2 / geo.tsamp_s), x.shape[1] - int(2 / geo.tsamp_s)))
        x = ekle(x, m, geo, tur, snr, merkez, int(rng.integers(1 << 30)))
    blok, _, _ = bolge_sec(x, m, geo, merkez)
    return blok, m, geo


def _iz(blok, m, geo) -> dict:
    d, puan = iz(blok, m)
    return {"iz_puan": puan, "tanimlayici": tanimlayici(d, geo.tsamp_s).tolist(),
            "bicim": bicim_tam(d, geo.tsamp_s).tolist()}


def gozlem_isi(tur: str | None, tohum: int) -> dict:
    """A ve P1: dört şablonlu kapı (80 C dünyası, α/4) + iz. K4 ⇔ hiçbir şablon kabul edilmedi."""
    blok, m, geo = gozlem(tur, tohum)
    kap = [kapi(Fikir(s, p, "", "tam"), blok, m, geo, k=4, bos=bos_dunyalar_80) for s, p in SINANABILIR]
    for k in kap:
        k.pop("bos", None)
    return {"tur": tur, "tohum": tohum, "kapilar": kap, "K4": not any(k["kabul"] for k in kap), **_iz(blok, m, geo)}


def kalibrasyon_isi(tohum: int) -> dict:
    blok, m, geo = gozlem(None, tohum)
    return {"tur": None, "tohum": tohum, **_iz(blok, m, geo)}


def b_isi(tur: str, tohum: int, bicim: list[float]) -> dict:
    """B: T5 kapısı (tek sınama, α = 0.05, 80 C dünyası) ve T1 (iki işaret) kazançları (karar korunuyor mu)."""
    blok, m, geo = gozlem(tur, tohum)
    k5 = kapi(Fikir("T5", {"bicim": list(bicim)}, "", "terfi"), blok, m, geo, k=1, bos=bos_dunyalar_80)
    k5.pop("bos", None)
    k5["fikir"]["param"] = {"bicim": "(oneri.json)"}
    t1 = {str(i): uydur("T1", blok, m, geo, {"isaret": i}) for i in (1, -1)}
    return {"tur": tur, "tohum": tohum, "T5": k5,
            "T1_kazanc": {i: u["kazanc"] for i, u in t1.items()},
            "korunum": max([k5["korunum"]] + [u["korunum"] for u in t1.values()])}


def isler(asama: str) -> list[tuple]:
    if asama == "kal":
        return [("kal", None, 49600 + i) for i in range(80)]
    if asama == "a":
        return [("gulumseme", "gulumseme", 49000 + i) for i in range(30)] + [("sifir", None, 49100 + i) for i in range(30)]
    if asama == "p1":
        return [("sifir", None, 49700 + i) for i in range(40)]
    if asama == "b":
        return ([("gulumseme", "gulumseme", 49200 + i) for i in range(20)] + [("sifir", None, 49300 + i) for i in range(20)]
                + [("bilinen", "bilinen", 49400 + i) for i in range(20)] + [("ters", "ters", 49500 + i) for i in range(20)])
    raise ValueError(asama)
