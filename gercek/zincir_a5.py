"""80. dal — zincir adım 5 (A5): 44c'nin bütçesiz fikir motoru kapısı (gercek.fikir_motoru.kapi, değiştirilmeden) zincirin
açıklanamayan bölgelerinde. Bölge: aday merkezli 8 s pencere → çekirdek temizliği → ±2.25 s; ana analiz 64 kanal grubunda
(44c'nin doğrulama ayarı), sağlamlık denetimi tam çözünürlükte. Kümeler: ileri K4, sıfır (T + C K4), pozitif denetim (ters,
dizi). İş başına JSON, kaldığı yerden sürer. Ön kayıt docs/superpowers/specs/2026-12-11-zincir-a5-onkayit.md.
Bağlı: gercek.fikir_motoru, gercek.pencere_lovell, moduller.rf.parca_cekirdek, gercek.bilinmeyen_tur.
Kullanım: py -I -X utf8 gercek/zincir_a5.py ana [isci] | saglam [isci] | degerlendir | matlab
"""
from __future__ import annotations

import glob
import json
import math
import os
import re
import sys

import numpy as np

KOK = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, KOK)

CIKTI = os.path.join(KOK, "data", "zincir80")
ANAHTAR = ["T1+", "T1-", "T2", "T3"]
DOGRU = {"ters": "T1-", "dizi": "T3"}
YARIM_S = 2.25


def seyrelt64(x, m, f):
    """Etkin kanallar bitişik 64 gruba ortalanır; etkin kanalı olmayan grup pasif (sıfır)."""
    x, m, f = np.asarray(x, float), np.asarray(m, bool), np.asarray(f, float)
    gr = np.array_split(np.arange(x.shape[0]), 64)
    xb = np.array([x[g[m[g]]].mean(0) if m[g].any() else np.zeros(x.shape[1]) for g in gr])
    mb = np.array([bool(m[g].any()) for g in gr])
    fb = tuple(float(f[g[m[g]]].mean()) if m[g].any() else float(f[g].mean()) for g in gr)
    return xb, mb, fb


def karar_sablonu(kapilar: list[dict]):
    kab = [(k["kazanc"], ANAHTAR[i]) for i, k in enumerate(kapilar) if k["kabul"]]
    return max(kab)[1] if kab else None


def ikiterim_ust(k: int, n: int, p: float) -> float:
    """P(X ≥ k), X ~ Bin(n, p)."""
    if k <= 0:
        return 1.0
    return float(sum(math.comb(n, i) * p ** i * (1 - p) ** (n - i) for i in range(k, n + 1)))


# ---------------------------------------------------------------- bölgeler ve işler

def _dosyalar() -> dict:
    from gercek.lovell_deney import dosyalar
    return {e["ad"]: e["tam"] for e in dosyalar()}


def k4_bolgeler() -> list[tuple]:
    """(küme, dosya, dünya | None, t_s) — 75b iş dosyalarındaki K4 adayları; sabit sıra (dosya, dünya, zaman)."""
    out = []
    for f in sorted(glob.glob(os.path.join(KOK, "data", "kor75b", "is", "tara_*.json"))):
        m = re.match(r"^tara_(.+)_(\d+|ileri)\.json$", os.path.basename(f))
        k = None if m.group(2) == "ileri" else int(m.group(2))
        kume = "ileri" if k is None else ("sifir" if 33 <= k <= 44 else None)
        if kume is None:
            continue
        for c in json.load(open(f, encoding="utf-8"))["kayit"]:
            if c["kova"].startswith("K4"):
                out.append((kume, m.group(1), k, float(c["t_s"])))
    return sorted(out, key=lambda r: (r[0], r[1], -1 if r[2] is None else r[2], r[3]))


def pozitif_isler(adlar: list[str]) -> list[tuple]:
    """(tür, dosya, dünya, tohum): ters 10 + dizi 10; dosya sabit sırayla (i mod n), dünya 29 + i mod 4."""
    adlar = sorted(adlar)
    return [("ters" if i < 10 else "dizi", adlar[i % len(adlar)], 29 + i % 4, 80000 + i) for i in range(20)]


def bolgeler() -> list[dict]:
    from gercek.pencere_lovell import hazirla
    D = _dosyalar()
    out = [{"kume": k, "dosya": f, "dunya": w, "t_s": t, "tur": None, "tohum": None} for k, f, w, t in k4_bolgeler()]
    for tur, f, w, s in pozitif_isler(list(D)):
        d, _, _ = hazirla(D[f])
        out.append({"kume": "pozitif", "dosya": f, "dunya": w, "t_s": round(d.sure_s / 2, 4), "tur": tur, "tohum": s})
    return out


def saglam_bolgeler(B: list[dict]) -> list[dict]:
    ileri = [b for b in B if b["kume"] == "ileri"]
    T = [b for b in B if b["kume"] == "sifir" and b["dunya"] <= 40][:3]
    return ileri + T


def bolge_kes(b: dict):
    """Tam çözünürlüklü bölge: (blok, m, geo). Pozitifte desen temizlemeden önce ham pencereye eklenir."""
    from gercek.dunya import permutasyon
    from gercek.pencere_lovell import _oku, hazirla
    from moduller.rf.parca_cekirdek import parca_cekirdek
    d, geo, u = hazirla(_dosyalar()[b["dosya"]])
    a0 = min(max(b["t_s"] - 4.0, 0.0), max(d.sure_s - 8.0, 0.0))   # dosya kenarında pencere kayar, merkez adayda kalır
    z, m = _oku(d, u, a0, 8.0)
    if b["dunya"] is not None:
        p = permutasyon(z.shape[0], np.flatnonzero(m), int(b["dunya"]), True)
        z, m = z[p], m[p]
    t_ham = d.geometri.tsamp_s
    c = int((b["t_s"] - int(a0 / t_ham) * t_ham) / geo.tsamp_s)
    if b["tur"]:
        from gercek.bilinmeyen_tur import desen
        z = np.asarray(z, float) + desen(b["tur"], z.shape, geo, m, c, 30.0, dm=565.0, tohum=int(b["tohum"]))
    r = parca_cekirdek(np.asarray(z, float), m, geo, esik=6.0)
    x = np.where(m[:, None], r["temiz"], 0.0)
    h = int(YARIM_S / geo.tsamp_s)
    return x[:, max(c - h, 0):c + h], m, geo


def _ad(b: dict, coz: str, i: int) -> str:
    w = "ileri" if b["dunya"] is None else b["dunya"]
    e = b["tur"] or b["kume"]
    return f"{coz}_{e}_{b['dosya']}_{w}_{b['t_s']:.4f}_{ANAHTAR[i]}"


def is_(a) -> dict:
    """a = (bölge, çözünürlük 'sey' | 'tam', şablon sırası). Sonuç diske yazılır."""
    b, coz, i = a
    yol = os.path.join(CIKTI, "is", _ad(b, coz, i) + ".json")
    if os.path.isfile(yol):
        return json.load(open(yol, encoding="utf-8"))
    from cekirdek.fikir import Fikir
    from gercek.fikir_motoru import SINANABILIR, bos_dunyalar_80, kapi
    from moduller.rf.modul import RFGeometri
    blok, m, geo = bolge_kes(b)
    if coz == "sey":
        blok, m, fb = seyrelt64(blok, m, geo.f)
        geo = RFGeometri(geo.tsamp_s, fb)
    s, p = SINANABILIR[i]
    k = kapi(Fikir(s, p, "", "tam"), blok, m, geo, k=4, bos=bos_dunyalar_80)
    o = {"bolge": b, "coz": coz, "sablon": ANAHTAR[i], "kabul": bool(k["kabul"]), "p": k["p"], "kazanc": float(k["kazanc"]),
         "korunum": float(k["korunum"]), "bos": [float(v) for v in k["bos"]], "param": k["param"], "durum": k["durum"],
         "sekil": list(blok.shape)}
    os.makedirs(os.path.dirname(yol), exist_ok=True)
    tmp = yol + ".tmp"
    json.dump(o, open(tmp, "w", encoding="utf-8"), ensure_ascii=False, default=float)
    os.replace(tmp, yol)
    return o


def bolge_isi(a) -> list[dict]:
    """a = (bölge, çözünürlük): dört şablon aynı süreçte, sırayla. T1+, T1− ve T3 aynı dünyalarda T1 aramasını
    paylaşır (sablonlar._T1_ONBELLEK); sonuç ayrı ayrı çalıştırmakla aynıdır, yalnız iş tekrarlanmaz."""
    b, coz = a
    return [is_((b, coz, i)) for i in (0, 1, 3, 2)]


def calistir(coz: str, isci: int) -> int:
    from concurrent.futures import ProcessPoolExecutor
    for k in ("OMP_NUM_THREADS", "MKL_NUM_THREADS", "OPENBLAS_NUM_THREADS"):
        os.environ[k] = "1"
    B = bolgeler()
    if coz == "tam":
        B = saglam_bolgeler(B)
    n = 0
    with ProcessPoolExecutor(isci) as ex:
        for oo in ex.map(bolge_isi, [(b, coz) for b in B]):
            for o in oo:
                n += 1
                b = o["bolge"]
                print(f"{n}/{4 * len(B)} {coz} {b['tur'] or b['kume']} {b['dosya']} {b['dunya']} {o['sablon']} "
                      f"p={o['p']} kabul={o['kabul']}", flush=True)
    return n


# ---------------------------------------------------------------- değerlendirme

def _sonuclar(coz: str) -> dict:
    """(bölge anahtarı) → 4 kapı sonucu (ANAHTAR sırasıyla)."""
    out: dict = {}
    for f in glob.glob(os.path.join(CIKTI, "is", f"{coz}_*.json")):
        o = json.load(open(f, encoding="utf-8"))
        b = o["bolge"]
        key = (b["kume"], b["tur"], b["dosya"], b["dunya"], b["t_s"])
        out.setdefault(key, [None] * 4)[ANAHTAR.index(o["sablon"])] = o
    return {k: v for k, v in out.items() if all(x is not None for x in v)}


def degerlendir() -> dict:
    S = _sonuclar("sey")
    sifir = {k: v for k, v in S.items() if k[0] == "sifir"}
    poz = {k: v for k, v in S.items() if k[0] == "pozitif"}
    ileri = {k: v for k, v in S.items() if k[0] == "ileri"}
    yanlis = sum(any(x["kabul"] for x in v) for v in sifir.values())
    P1 = ikiterim_ust(yanlis, len(sifir), 0.05)
    dogru = {t: sum(karar_sablonu(v) == DOGRU[t] for k, v in poz.items() if k[1] == t) for t in DOGRU}
    n_poz = {t: sum(1 for k in poz if k[1] == t) for t in DOGRU}
    oran = sum(dogru.values()) / max(len(poz), 1)
    kor = max(x["korunum"] for v in S.values() for x in v) if S else float("nan")
    o = {"n": {"sifir": len(sifir), "pozitif": len(poz), "ileri": len(ileri)},
         "sifir_kabul_bolge": yanlis, "sifir_sablon_kabul": {a: sum(v[i]["kabul"] for v in sifir.values())
                                                             for i, a in enumerate(ANAHTAR)},
         "pozitif_dogru": dogru, "pozitif_n": n_poz,
         "pozitif_karar": {f"{k[1]} {k[2]} d{k[3]}": karar_sablonu(v) for k, v in poz.items()},
         "ileri": [{"bolge": f"{k[2]} t={k[4]}", "karar": karar_sablonu(v),
                    "p": {ANAHTAR[i]: v[i]["p"] for i in range(4)}} for k, v in ileri.items()],
         "kapilar": {"F1": {"yanlis_kabul": yanlis, "n": len(sifir), "P": P1, "karar": "TUTTU" if P1 >= 0.01 else "TUTMADI"},
                     "F2": {"dogru": sum(dogru.values()), "n": len(poz), "oran": oran,
                            "karar": "TUTTU" if oran >= 0.8 else "TUTMADI"},
                     "F3": {"en_buyuk": kor, "karar": "TUTTU" if kor < 1e-9 else "TUTMADI"}}}
    Tm = _sonuclar("tam")
    if Tm:
        es = [(S[k][i]["kabul"], Tm[k][i]["kabul"]) for k in Tm if k in S for i in range(4)]
        ayni = sum(a == b for a, b in es)
        o["kapilar"]["F4"] = {"ayni": ayni, "n": len(es), "karar": "TUTTU" if len(es) == 16 and ayni >= 15 else
                              ("BEKLIYOR" if len(es) < 16 else "TUTMADI")}
        o["saglamlik"] = [{"bolge": f"{k[0]} {k[2]} d{k[3]} t={k[4]}", "sey": [S[k][i]["p"] for i in range(4)],
                           "tam": [Tm[k][i]["p"] for i in range(4)]} for k in Tm if k in S]
    os.makedirs(CIKTI, exist_ok=True)
    json.dump(o, open(os.path.join(CIKTI, "sonuc.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1, default=float)
    return o


def matlab_girdisi(hedef: str | None = None) -> str:
    """matlab/zincir80_capraz.m girdisi: kapi.csv satır = (bölge, şablon): [bölge no, küme (1 sıfır, 2 pozitif ters,
    3 pozitif dizi, 4 ileri), şablon (1–4), kazanç, 80 sıfır kazancı], tam.csv aynı biçim (sağlamlık), beklenen_py.csv
    [F1 yanlış kabul, F1 P, F2 doğru, n pozitif, F4 aynı, F4 n]."""
    o = json.load(open(os.path.join(CIKTI, "sonuc.json"), encoding="utf-8"))
    h = hedef or os.path.join(CIKTI, "matlab")
    os.makedirs(h, exist_ok=True)
    kod = lambda k: {"sifir": 1, "ileri": 4}.get(k[0], 2 if k[1] == "ters" else 3)  # noqa: E731
    for coz, ad in (("sey", "kapi.csv"), ("tam", "tam.csv")):
        R = _sonuclar(coz)
        sira = sorted(R, key=str)
        no = {k: j + 1 for j, k in enumerate(sorted(_sonuclar("sey"), key=str))}
        np.savetxt(os.path.join(h, ad), [[no.get(k, 0), kod(k), i + 1, R[k][i]["kazanc"], *R[k][i]["bos"]]
                                        for k in sira for i in range(4)] or np.zeros((0, 84)), delimiter=",", fmt="%.17g")
    f4 = o["kapilar"].get("F4", {"ayni": 0, "n": 0})
    np.savetxt(os.path.join(h, "beklenen_py.csv"), [[o["kapilar"]["F1"]["yanlis_kabul"], o["kapilar"]["F1"]["P"],
                                                    o["kapilar"]["F2"]["dogru"], o["kapilar"]["F2"]["n"], f4["ayni"],
                                                    f4["n"]]], delimiter=",", fmt="%.17g")
    return h


if __name__ == "__main__":
    kip = sys.argv[1] if len(sys.argv) > 1 else "degerlendir"
    if kip in ("ana", "saglam"):
        print(calistir("sey" if kip == "ana" else "tam", int(sys.argv[2]) if len(sys.argv) > 2 else 4))
    elif kip == "degerlendir":
        print(json.dumps(degerlendir(), ensure_ascii=False, indent=1, default=float))
    elif kip == "matlab":
        print(matlab_girdisi())
