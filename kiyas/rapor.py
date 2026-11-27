"""Kıyas raporu: sonuclar.csv → yöntem × DM (darbe genişliğine göre ayrık) özet tablo (Fp, doğru geri kazanım, şişme,
yenme, medyan S/N oranı, kalan parazit, süre) ve bağımlılıksız SVG grafikler; Markdown rapor dosyası.
Bağlı: kiyas.olcum (ölçüt tanımları), standart kütüphane.
"""
from __future__ import annotations

import csv
import os
import sys
from collections import defaultdict

if __package__ in (None, ""):
    sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import numpy as np

from kiyas.olcum import ozetle

SIRA = ["ham", "iqrm", "zdmf", "iqrm_zdmf", "rf_korumali"]
RENK = {"ham": "#888888", "iqrm": "#1f77b4", "zdmf": "#d62728", "iqrm_zdmf": "#9467bd", "rf_korumali": "#2ca02c"}


def _oku(csv_yolu: str) -> list[dict]:
    with open(csv_yolu, encoding="utf-8") as f:
        return list(csv.DictReader(f))


def ozet_tablo(csv_yolu: str, parazit: set[str] | None = None) -> dict:
    gruplar: dict[tuple, list[dict]] = defaultdict(list)
    for r in _oku(csv_yolu):
        if parazit is None or r["parazit"] in parazit:
            gruplar[(r["yontem"], float(r["w_ms"]), float(r["dm"]))].append(r)
    out = {}
    for k, rs in gruplar.items():
        snr = np.array([float(r["snr"]) for r in rs])
        ref = np.array([float(r["snr_ref"]) for r in rs])
        o = ozetle(snr, ref)
        o["oran_medyan"] = float(np.median(snr / np.where(ref > 0, ref, np.nan)))
        o["kalan_parazit"] = float(np.mean([float(r["kalan_parazit"]) for r in rs]))
        o["sure_s"] = float(np.mean([float(r["sure_s"]) for r in rs]))
        o["n"] = len(rs)
        out[k] = o
    return out


def _svg(t: dict, w_ms: float, olcut: str, baslik: str) -> str:
    dmler = sorted({k[2] for k in t if k[1] == w_ms})
    yontemler = [y for y in SIRA if any(k[0] == y and k[1] == w_ms for k in t)]
    W, H, sol, alt, ust, sag = 640, 360, 60, 50, 40, 150
    gx = lambda i: sol + (W - sol - sag) * (i / max(len(dmler) - 1, 1))
    gy = lambda v: H - alt - (H - alt - ust) * v
    p = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" font-family="sans-serif" font-size="12">',
         f'<rect width="{W}" height="{H}" fill="white"/>',
         f'<text x="{W/2}" y="20" text-anchor="middle" font-size="14">{baslik}</text>']
    for v in (0, 0.25, 0.5, 0.75, 1.0):
        p.append(f'<line x1="{sol}" x2="{W-sag}" y1="{gy(v)}" y2="{gy(v)}" stroke="#ddd"/>')
        p.append(f'<text x="{sol-8}" y="{gy(v)+4}" text-anchor="end">{v:.2f}</text>')
    for i, dm in enumerate(dmler):
        p.append(f'<text x="{gx(i)}" y="{H-alt+18}" text-anchor="middle">{dm:g}</text>')
    p.append(f'<text x="{(W-sag+sol)/2}" y="{H-12}" text-anchor="middle">DM (pc/cm³)</text>')
    for j, y in enumerate(yontemler):
        pts = [(gx(i), gy(t[(y, w_ms, dm)][olcut])) for i, dm in enumerate(dmler) if (y, w_ms, dm) in t]
        p.append(f'<polyline fill="none" stroke="{RENK.get(y, "#000")}" stroke-width="2" points="'
                 + " ".join(f"{a:.1f},{b:.1f}" for a, b in pts) + '"/>')
        for a, b in pts:
            p.append(f'<circle cx="{a:.1f}" cy="{b:.1f}" r="3" fill="{RENK.get(y, "#000")}"/>')
        p.append(f'<rect x="{W-sag+15}" y="{ust+18*j}" width="12" height="12" fill="{RENK.get(y, "#000")}"/>')
        p.append(f'<text x="{W-sag+32}" y="{ust+18*j+10}">{y}</text>')
    p.append("</svg>")
    return "\n".join(p)


def rapor_yaz(csv_yolu: str, cikti_dizini: str, deney: str) -> str:
    os.makedirs(cikti_dizini, exist_ok=True)
    t = ozet_tablo(csv_yolu)
    satir = _oku(csv_yolu)
    n_vektor = len({r["kimlik"] for r in satir})
    genislikler = sorted({k[1] for k in t})
    md = [f"# Kıyas sonuçları — {deney}", "",
          f"Kaynak: `{csv_yolu}` · {n_vektor} vektör · {len(satir)} satır (darbe × yöntem).", "",
          "Ölçütler (`kiyas/olcum.py`): **Fp** = bilinen konumda S/N ≥ 7 olan darbe oranı; **doğru** = S/N'si parazitsiz "
          "referansın 0.8–1.25 katında olan darbe oranı; **şişme** (> 1.25: parazitle karışmış, ayrıştırılamamış) ve "
          "**yenme** (< 0.8: darbe kaybı); **kalan** = darbe izleri dışında DM 0 serisinde > 5σ örnek sayısı (ortalama).", ""]
    for w in genislikler:
        for olcut, ad in (("fp", "Fp"), ("dogru_geri_kazanim", "Doğru geri kazanım")):
            dosya = f"{deney}_w{w:g}ms_{olcut}.svg"
            with open(os.path.join(cikti_dizini, dosya), "w", encoding="utf-8") as f:
                f.write(_svg(t, w, olcut, f"{ad} — W = {w:g} ms (tüm parazit senaryoları)"))
            md.append(f"![{ad} W={w:g} ms]({dosya})")
        md += ["", f"## W = {w:g} ms", "",
               "| Yöntem | DM | Fp | Doğru | Şişme | Yenme | S/N oranı (medyan) | Kalan parazit | Süre (s) |",
               "|---|---|---|---|---|---|---|---|---|"]
        for y in SIRA:
            for dm in sorted({k[2] for k in t if k[1] == w}):
                o = t.get((y, w, dm))
                if o:
                    md.append(f"| {y} | {dm:g} | {o['fp']:.2f} | {o['dogru_geri_kazanim']:.2f} | {o['sisme']:.2f} | "
                              f"{o['yenme']:.2f} | {o['oran_medyan']:.2f} | {o['kalan_parazit']:.0f} | {o['sure_s']:.1f} |")
        md.append("")
    yol = os.path.join(cikti_dizini, f"{deney}.md")
    with open(yol, "w", encoding="utf-8") as f:
        f.write("\n".join(md))
    return yol


if __name__ == "__main__":
    deney = sys.argv[1]
    print(rapor_yaz(os.path.join("data", "kiyas", deney, "sonuclar.csv"), os.path.join("docs", "sonuclar"), deney))
