"""Makale şekilleri için bağımlılıksız SVG çizim yardımcıları (bu bilgisayarda matplotlib yok; Windows güvenlik ayarına
dokunulmaz). Çizgi grafik, çubuk grafik, basamak histogram (+ dikey işaret çizgileri) ve ısı haritası. Renkler
renk körlüğüne dayanıklı bir paletten. Bağlı: yalnız numpy ve standart kitaplık.
"""
from __future__ import annotations

from xml.sax.saxutils import escape

import numpy as np

PALET = ("#0072B2", "#D55E00", "#009E73", "#CC79A7", "#E69F00", "#56B4E9", "#000000")
W, H, SOL, SAG, UST, ALT = 640, 380, 70, 160, 40, 55


def _cerceve(baslik, xetiket, yetiket):
    return [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" '
            f'font-family="Helvetica, Arial, sans-serif" font-size="12">',
            f'<rect width="{W}" height="{H}" fill="white"/>',
            f'<text x="{(W - SAG + SOL) / 2}" y="22" text-anchor="middle" font-size="14">{escape(baslik)}</text>',
            f'<text x="{(W - SAG + SOL) / 2}" y="{H - 12}" text-anchor="middle">{escape(xetiket)}</text>',
            f'<text x="16" y="{(H - ALT + UST) / 2}" text-anchor="middle" transform="rotate(-90 16 {(H - ALT + UST) / 2})">'
            f'{escape(yetiket)}</text>']


def _eksen(p, x0, x1, y0, y1, xlog=False, xticks=None, yticks=None, xfmt="{:g}", yfmt="{:g}"):
    tx = (lambda v: np.log10(v)) if xlog else (lambda v: v)
    gx = lambda v: SOL + (W - SOL - SAG) * (tx(v) - tx(x0)) / (tx(x1) - tx(x0))
    gy = lambda v: H - ALT - (H - ALT - UST) * (v - y0) / (y1 - y0)
    for v in (yticks if yticks is not None else np.linspace(y0, y1, 5)):
        p.append(f'<line x1="{SOL}" x2="{W - SAG}" y1="{gy(v):.1f}" y2="{gy(v):.1f}" stroke="#e5e5e5"/>')
        p.append(f'<text x="{SOL - 8}" y="{gy(v) + 4:.1f}" text-anchor="end">{yfmt.format(v)}</text>')
    for v in (xticks if xticks is not None else np.linspace(x0, x1, 6)):
        p.append(f'<line x1="{gx(v):.1f}" x2="{gx(v):.1f}" y1="{H - ALT}" y2="{H - ALT + 5}" stroke="#333"/>')
        p.append(f'<text x="{gx(v):.1f}" y="{H - ALT + 19}" text-anchor="middle">{xfmt.format(v)}</text>')
    p.append(f'<rect x="{SOL}" y="{UST}" width="{W - SOL - SAG}" height="{H - ALT - UST}" fill="none" stroke="#333"/>')
    return gx, gy


def _lejant(p, adlar):
    for j, ad in enumerate(adlar):
        p.append(f'<rect x="{W - SAG + 14}" y="{UST + 20 * j}" width="12" height="12" fill="{PALET[j % len(PALET)]}"/>')
        p.append(f'<text x="{W - SAG + 32}" y="{UST + 20 * j + 10}">{escape(ad)}</text>')


def cizgi(seriler: dict, baslik, xetiket, yetiket, y0=0.0, y1=1.0, xlog=False, xticks=None, yticks=None) -> str:
    """seriler: {ad: (x, y)}."""
    xs = np.concatenate([np.asarray(v[0], float) for v in seriler.values()])
    p = _cerceve(baslik, xetiket, yetiket)
    gx, gy = _eksen(p, xs.min(), xs.max(), y0, y1, xlog, xticks, yticks)
    for j, (ad, (x, y)) in enumerate(seriler.items()):
        r = PALET[j % len(PALET)]
        pts = " ".join(f"{gx(a):.1f},{gy(b):.1f}" for a, b in zip(x, y))
        p.append(f'<polyline fill="none" stroke="{r}" stroke-width="2" points="{pts}"/>')
        p += [f'<circle cx="{gx(a):.1f}" cy="{gy(b):.1f}" r="3.5" fill="{r}"/>' for a, b in zip(x, y)]
    _lejant(p, list(seriler))
    p.append("</svg>")
    return "\n".join(p)


def cubuk(etiketler, degerler, baslik, yetiket, y1=None, vurgu=None, not_=None) -> str:
    n = len(etiketler)
    y1 = y1 or max(degerler) * 1.15
    p = _cerceve(baslik, "", yetiket)
    gx, gy = _eksen(p, 0, n, 0, y1, xticks=[], yticks=np.linspace(0, y1, 5), yfmt="{:.0f}")
    gw = (W - SOL - SAG) / n
    for i, (e, v) in enumerate(zip(etiketler, degerler)):
        r = PALET[1] if vurgu is not None and i == vurgu else PALET[0]
        x = SOL + gw * i + gw * 0.15
        p.append(f'<rect x="{x:.1f}" y="{gy(v):.1f}" width="{gw * 0.7:.1f}" height="{gy(0) - gy(v):.1f}" fill="{r}"/>')
        p.append(f'<text x="{x + gw * 0.35:.1f}" y="{gy(v) - 5:.1f}" text-anchor="middle">{v:g}</text>')
        for k, parca in enumerate(str(e).split("\n")):
            p.append(f'<text x="{x + gw * 0.35:.1f}" y="{H - ALT + 16 + 13 * k}" text-anchor="middle" font-size="10">'
                     f'{escape(parca)}</text>')
    if not_:
        p.append(f'<text x="{W - SAG + 14}" y="{UST + 10}" font-size="11">{escape(not_)}</text>')
    p.append("</svg>")
    return "\n".join(p)


def histogram(kenar, seriler: dict, baslik, xetiket, yetiket, cizgiler=(), xlog=False, ylog=False, xticks=None) -> str:
    """Basamak histogram(lar). seriler: {ad: sayımlar}; cizgiler: [(x, etiket)] dikey kesikli çizgiler."""
    kenar = np.asarray(kenar, float)
    tum = np.concatenate([np.asarray(v, float) for v in seriler.values()])
    f = (lambda v: np.log10(np.maximum(v, 0.5))) if ylog else (lambda v: v)
    y0, y1 = (f(0.5), f(tum.max()) * 1.05) if ylog else (0.0, tum.max() * 1.1)
    p = _cerceve(baslik, xetiket, yetiket)
    yt = np.arange(np.floor(y0), np.ceil(y1) + 1) if ylog else None
    gx, gy = _eksen(p, kenar[0], kenar[-1], y0, y1, xlog, xticks, yt, yfmt="1e{:.0f}" if ylog else "{:g}")
    for j, (ad, n) in enumerate(seriler.items()):
        pts = []
        for a, b, v in zip(kenar[:-1], kenar[1:], np.asarray(n, float)):
            pts += [(gx(a), gy(f(v))), (gx(b), gy(f(v)))]
        p.append(f'<polyline fill="none" stroke="{PALET[j % len(PALET)]}" stroke-width="1.2" points="'
                 + " ".join(f"{a:.1f},{b:.1f}" for a, b in pts) + '"/>')
    for x, et in cizgiler:
        p.append(f'<line x1="{gx(x):.1f}" x2="{gx(x):.1f}" y1="{UST}" y2="{H - ALT}" stroke="#888" stroke-dasharray="4 3"/>')
        p.append(f'<text x="{gx(x) + 3:.1f}" y="{UST + 12}" font-size="10" transform="rotate(90 {gx(x) + 3:.1f} {UST + 12})">'
                 f'{escape(et)}</text>')
    _lejant(p, list(seriler))
    p.append("</svg>")
    return "\n".join(p)


def isi(resimler: list, basliklar: list, ust_baslik: str, hucre: int = 3, sinir: float = 5.0) -> str:
    """Yan yana ısı haritaları (her biri 2D dizi), [-sinir, sinir] aralığında maviden kırmızıya."""
    a = [np.clip(np.asarray(r, float), -sinir, sinir) for r in resimler]
    gen = sum(r.shape[1] * hucre + 20 for r in a) + 20
    yuk = max(r.shape[0] for r in a) * hucre + 60
    p = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{gen}" height="{yuk}" viewBox="0 0 {gen} {yuk}" '
         f'font-family="Helvetica, Arial, sans-serif" font-size="11">', f'<rect width="{gen}" height="{yuk}" fill="white"/>',
         f'<text x="{gen / 2}" y="16" text-anchor="middle" font-size="13">{escape(ust_baslik)}</text>']
    x0 = 20
    for r, b in zip(a, basliklar):
        p.append(f'<text x="{x0 + r.shape[1] * hucre / 2}" y="34" text-anchor="middle">{escape(b)}</text>')
        for i in range(r.shape[0]):
            for j in range(r.shape[1]):
                v = r[i, j] / sinir
                rr, gg, bb = (255, int(255 * (1 - v)), int(255 * (1 - v))) if v >= 0 else (int(255 * (1 + v)), int(255 * (1 + v)), 255)
                p.append(f'<rect x="{x0 + j * hucre}" y="{42 + i * hucre}" width="{hucre}" height="{hucre}" '
                         f'fill="rgb({rr},{gg},{bb})"/>')
        x0 += r.shape[1] * hucre + 20
    p.append("</svg>")
    return "\n".join(p)
