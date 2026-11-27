"""Kalibrasyon raporu: yanlış alarm (Gumbel uydurma, süreye göre eşik) ve dispersiyon sınavı ROC'u (çalışma noktası)
→ docs/sonuclar/kalibrasyon.md + SVG. Bağlı: kalibrasyon.yanlis_alarm, kalibrasyon.dispersiyon_roc.
"""
from __future__ import annotations

import csv
import os
import sys
from collections import defaultdict

if __package__ in (None, ""):
    sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import numpy as np

from kalibrasyon.dispersiyon_roc import calisma_noktasi, roc
from kalibrasyon.yanlis_alarm import esik, gumbel_uydur

SECIM_FPR = 0.005  # yanlış koruma sınırı (seçim gerekçesi raporda)


def yanlis_alarm_ozeti(yol: str) -> dict:
    d = defaultdict(list)
    with open(yol, encoding="utf-8") as f:
        for r in csv.DictReader(f):
            d[float(r["sure_s"])].append(float(r["max_snr"]))
    out = {}
    for T, v in sorted(d.items()):
        mu, beta = gumbel_uydur(v)
        out[T] = {"n": len(v), "mu": mu, "beta": beta, "en_buyuk": max(v), "esik_1": esik(mu, beta, 0.01),
                  "esik_01": esik(mu, beta, 0.001), "asan_7": float(np.mean(np.array(v) >= 7.0))}
    return out


def _roc_svg(tablo: dict, secili) -> str:
    W, H, m = 420, 360, 50
    gx = lambda f: m + (W - 2 * m) * f
    gy = lambda t: H - m - (H - 2 * m) * t
    p = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" font-family="sans-serif" font-size="12">',
         f'<rect width="{W}" height="{H}" fill="white"/>',
         f'<text x="{W/2}" y="20" text-anchor="middle" font-size="14">Dispersiyon sınavı ROC</text>',
         f'<line x1="{m}" y1="{H-m}" x2="{W-m}" y2="{H-m}" stroke="#333"/><line x1="{m}" y1="{H-m}" x2="{m}" y2="{m}" stroke="#333"/>',
         f'<text x="{W/2}" y="{H-12}" text-anchor="middle">yanlış koruma oranı (parazit)</text>',
         f'<text x="14" y="{H/2}" transform="rotate(-90 14 {H/2})" text-anchor="middle">darbe koruma oranı</text>']
    for v in (0, 0.5, 1):
        p.append(f'<text x="{gx(v)}" y="{H-m+16}" text-anchor="middle">{v}</text>')
        p.append(f'<text x="{m-6}" y="{gy(v)+4}" text-anchor="end">{v}</text>')
    for k, r in tablo.items():
        p.append(f'<circle cx="{gx(r["fpr"]):.1f}" cy="{gy(r["tpr"]):.1f}" r="3" fill="#1f77b4" opacity="0.5"/>')
    (u, g), r = secili
    p.append(f'<circle cx="{gx(r["fpr"]):.1f}" cy="{gy(r["tpr"]):.1f}" r="7" fill="none" stroke="#d62728" stroke-width="2"/>')
    p.append(f'<text x="{gx(r["fpr"])+10:.1f}" y="{gy(r["tpr"])+16:.1f}" fill="#d62728">seçilen ({u}, {g})</text>')
    p.append("</svg>")
    return "\n".join(p)


def rapor_yaz(ya_yol: str, roc_yol: str, cikti: str) -> str:
    os.makedirs(cikti, exist_ok=True)
    md = ["# Eşik kalibrasyonu (6. dal)", "",
          "Gerçek değeri bilinen sentetik veride (`kucuk`: 256 kanal, 1.024 ms, beyaz gürültü). Kod: `kalibrasyon/`.", ""]
    if os.path.isfile(ya_yol):
        ya = yanlis_alarm_ozeti(ya_yol)
        md += ["## 1. Tek darbe aramasının yanlış alarm eşiği", "",
               "Saf gürültüde kör aramanın (DM 0–3100, 18 kutu genişliği) dosya başına en yüksek S/N'si; Gumbel uydurması.",
               "", "| Süre (s) | Vektör | μ | β | Görülen en büyük | S/N ≥ 7 olan dosya | Eşik (%1 yanlış alarm) | Eşik (%0.1) |",
               "|---|---|---|---|---|---|---|---|"]
        for T, o in ya.items():
            md.append(f"| {T:g} | {o['n']} | {o['mu']:.2f} | {o['beta']:.2f} | {o['en_buyuk']:.2f} | {o['asan_7']:.0%} | "
                      f"**{o['esik_1']:.2f}** | {o['esik_01']:.2f} |")
        md.append("")
    if os.path.isfile(roc_yol):
        with open(roc_yol, encoding="utf-8") as f:
            oz = [{**r, "s0": float(r["s0"]), "sdm": float(r["sdm"]), "gecikme": float(r["gecikme"])}
                  for r in csv.DictReader(f)]
        t = roc(oz)
        secili = calisma_noktasi(t, SECIM_FPR)
        (u, g), r = secili
        su_an = t.get((0.1, 2.0))
        with open(os.path.join(cikti, "kalibrasyon_roc.svg"), "w", encoding="utf-8") as f:
            f.write(_roc_svg(t, secili))
        n_d = sum(o["etiket"] == "darbe" for o in oz)
        n_p = sum(o["etiket"] == "parazit" for o in oz)
        md += ["## 2. Dispersiyon sınavı (korumalı geniş bant parazit)", "",
               f"Etiketli olaylar: {n_d} darbe, {n_p} parazit (gürültü olayları dışarıda). Izgara: üstünlük × alt bant gecikmesi.",
               "", "![ROC](kalibrasyon_roc.svg)", "",
               "| Eşikler (üstünlük, gecikme) | Darbe koruma (TPR) | Yanlış koruma (FPR) |", "|---|---|---|"]
        if su_an:
            md.append(f"| önceki keyfi (0.1, 2.0) | {su_an['tpr']:.3f} | {su_an['fpr']:.4f} |")
        for fm in (0.001, 0.005, 0.01):
            (uu, gg), rr = calisma_noktasi(t, fm)
            isaret = "**" if fm == SECIM_FPR else ""
            md.append(f"| {isaret}FPR ≤ {fm:.1%} → ({uu}, {gg}){isaret} | {isaret}{rr['tpr']:.3f}{isaret} | {isaret}{rr['fpr']:.4f}{isaret} |")
        md += ["", f"Seçim: FPR ≤ {SECIM_FPR:.1%} noktası — darbe korumasını belirgin artırır, ızgara kenarında değildir; "
               "FPR ≤ %1 noktası gecikme eşiğini 0'a indirerek kuralı fiilen \"gecikme negatif değilse koru\" yapar (fazla gevşek)."]
        md.append("")
        kosul_tpr = defaultdict(list)
        for o in oz:
            if o["etiket"] == "darbe":
                kosul_tpr[o["kosul"]].append(GK(o, u, g))
        md += ["Seçilen eşiklerde koşul başına darbe koruma oranı:", "", "| Koşul | Olay | Korunan |", "|---|---|---|"]
        for k, v in sorted(kosul_tpr.items()):
            md.append(f"| {k} | {len(v)} | {np.mean(v):.2f} |")
        md.append("")
    yol = os.path.join(cikti, "kalibrasyon.md")
    with open(yol, "w", encoding="utf-8") as f:
        f.write("\n".join(md))
    return yol


def GK(o, u, g):
    from moduller.rf.ayristiricilar.genis_parazit import GenisParazitKorumali
    return GenisParazitKorumali.korunur(o["s0"], o["sdm"], o["gecikme"], u, g)


if __name__ == "__main__":
    print(rapor_yaz(os.path.join("data", "kalibrasyon", "yanlis_alarm.csv"),
                    os.path.join("data", "kalibrasyon", "dispersiyon_olaylari.csv"), os.path.join("docs", "sonuclar")))
