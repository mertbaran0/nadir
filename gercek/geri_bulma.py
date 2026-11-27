"""Geri bulma sınavı (12. dal, ön kayıt: docs/superpowers/specs/2026-11-10-svd-prizma-design.md): gerçek veriye bilinen
darbeler eklenir, TAM arama zinciri (parça → normalleştir → ekle → temizle → aday_ara → aday kuralları) çalışır ve her
yöntemin kendi ters zaman eşiğinde kaç eklemenin bulunduğu ölçülür — "aynı yanlış alarm hızında duyarlılık", katalogdan
bağımsız. Orijinal dosyaya yazılmaz. Bağlı: gercek.tarama, gercek.kesit, gercek.kiyas, gercek.rapor, moduller.rf.arama.
"""
from __future__ import annotations

import csv
import json
import os
import sys
from math import comb

if __package__ in (None, ""):
    sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import numpy as np

from gercek.kesit import EklenenDarbe, darbe_ekle
from gercek.kiyas import ESLESME_TOLERANS_S, Aday, aday_oku, birlestir, esik_sec, gecerli
from gercek.tarama import (DM_ARALIK, KAYIT_ESIGI, PARCA_S, SEYRELTME, dm_listesi, normallestir, ortusme_ornek,
                           seyrelt, temizle)
from moduller.rf.arama import aday_ara
from moduller.rf.modul import RFGeometri

DUZEYLER = (6, 7, 8, 9, 10, 12, 15, 20)
DM_EKLEME = (455.0, 645.0)
KATALOG_PAYI_S = 2.0
BAS_PAYI_S, SON_PAYI_S = 2.0, 11.0   # son pay: 8 s parça + ~2 s süpürme örtüşmesi + pay (tasarımdaki 8 s'den sıkı)
YONTEMLER = ("zdmf", "svd_prizma", "svd_zdmf")
KOK = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CIKTI = os.path.join(KOK, "data", "gercek", "svd")


def ekleme_listesi(sureler: dict, katalog_zaman: dict, n_duzey: int = 50, tohum: int = 2027) -> list[dict]:
    rng = np.random.default_rng(tohum)
    gunler = sorted(sureler)
    out = []
    for s in DUZEYLER:
        for i in range(n_duzey):
            g = gunler[int(rng.integers(len(gunler)))]
            ofset = float(rng.uniform(0.5, 7.5))
            kat = np.asarray(katalog_zaman.get(g, []), dtype=float)
            while True:
                tau = float(rng.uniform(BAS_PAYI_S + 7.5, sureler[g] - SON_PAYI_S))
                if kat.size == 0 or np.min(np.abs(kat - tau)) > KATALOG_PAYI_S:
                    break
            out.append({"kimlik": f"s{s}_{i}", "gun": g, "tau": tau, "ofset": ofset,
                        "dm": float(rng.uniform(*DM_EKLEME)),
                        "w_s": float(np.exp(rng.uniform(np.log(1e-3), np.log(1e-2)))),
                        "f_merkez": float(rng.uniform(1150, 1775)),
                        "fwhm": float(np.exp(rng.uniform(np.log(80), np.log(1000)))), "snr": s})
    return out


def bulma_snr(dosya, e: dict, yontemler) -> dict:
    """Eklemeyi içeren parçayı tarama ile aynı biçimde ara; eklenen varışa ±50 ms içindeki, kurallara uyan adayların en
    yüksek S/N'si (yoksa 0). Ekleme normalleştirmeden sonra, temizlemeden önce."""
    from gercek.rapor import F_ALT_AKTIF, F_UST, W_MAX_S
    g0 = dosya.geometri
    geo = RFGeometri(g0.tsamp_s * SEYRELTME, g0.f_mhz)
    kendi = int(round(PARCA_S / geo.tsamp_s))
    ovl = ortusme_ornek(geo)
    bas = int(round((e["tau"] - e["ofset"]) / geo.tsamp_s))
    x = seyrelt(dosya.parca(bas * SEYRELTME, (kendi + ovl) * SEYRELTME), SEYRELTME)
    z, maske = normallestir(x)
    merkez = int(round(e["ofset"] / geo.tsamp_s))
    d = EklenenDarbe(e["dm"], merkez, e["w_s"], e["f_merkez"], e["fwhm"], e["snr"])
    z = z + darbe_ekle(z, geo, maske, d)
    z[~maske] = 0.0
    tau = (bas + merkez) * geo.tsamp_s
    out = {}
    for y in yontemler:
        t = temizle(z, geo, y)
        t[~maske] = 0.0
        en = 0.0
        for b in aday_ara(t, geo, dm_listesi(geo, maske), esik=KAYIT_ESIGI, kanal_maske=maske):
            a = Aday((bas + b.t0_ornek + b.w_ornek / 2.0) * geo.tsamp_s, b.dm, b.w_ornek * geo.tsamp_s, b.snr)
            if abs(a.t_s - tau) <= ESLESME_TOLERANS_S and gecerli(a, DM_ARALIK, W_MAX_S, dosya.sure_s, F_UST, F_ALT_AKTIF):
                en = max(en, a.snr)
        out[y] = en
    return out


def _is(a):
    from moduller.rf.okuyucu import FilDosyasi
    yol, e, yontemler = a
    r = bulma_snr(FilDosyasi(yol), e, yontemler)
    return [[e["kimlik"], e["gun"], repr(e["tau"]), repr(e["dm"]), e["snr"], y, repr(v)] for y, v in r.items()]


def sinav(yollar: dict, eklemeler: list[dict], yontemler, cikti: str, isci: int = 1) -> int:
    var = set()
    if os.path.isfile(cikti):
        with open(cikti, encoding="utf-8") as f:
            var = {r["kimlik"] for r in csv.DictReader(f)}
    isler = [(yollar[e["gun"]], e, list(yontemler)) for e in eklemeler if e["kimlik"] not in var]
    if not isler:
        return 0
    os.makedirs(os.path.dirname(os.path.abspath(cikti)), exist_ok=True)
    yeni = not os.path.isfile(cikti)
    with open(cikti, "a", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        if yeni:
            w.writerow(["kimlik", "gun", "tau", "dm", "hedef_snr", "yontem", "bulunan_snr"])
        if isci > 1:
            from concurrent.futures import ProcessPoolExecutor
            with ProcessPoolExecutor(isci) as ex:
                for rows in ex.map(_is, isler, chunksize=2):
                    w.writerows(rows)
                    f.flush()
        else:
            for a in isler:
                w.writerows(_is(a))
                f.flush()
    return len(isler)


def mcnemar_tek_yonlu(a: np.ndarray, b: np.ndarray) -> float:
    """H: b, a'dan çok bulur. Kesin binom: uyumsuz çiftlerde b>a sayısı k, toplam n → P(X ≥ k), X~Bin(n, 1/2)."""
    a, b = np.asarray(a, bool), np.asarray(b, bool)
    k, n = int(np.sum(b & ~a)), int(np.sum(a != b))
    if n == 0:
        return 1.0
    return float(sum(comb(n, i) for i in range(k, n + 1)) / 2 ** n)


def snr50(duzey, oran) -> float:
    """%50 bulma S/N'si: düzeyler arası doğrusal ara değer; ilk düzey zaten ≥ 0.5 ise o düzey (üst sınır); hiç
    ulaşılmazsa nan."""
    d, o = np.asarray(duzey, float), np.asarray(oran, float)
    if o[0] >= 0.5:
        return float(d[0])
    for i in range(1, d.size):
        if o[i] >= 0.5:
            return float(d[i - 1] + (0.5 - o[i - 1]) * (d[i] - d[i - 1]) / (o[i] - o[i - 1]))
    return float("nan")


def esikler(yontem: str, sureler: dict) -> tuple[float, dict]:
    """Ters taramadan (aday kurallarıyla) birleşik ve gün başına eşik — saatte ≤ 1 yanlış alarm."""
    from gercek.rapor import SAATTE_YANLIS, TARAMA, _suz
    ters = {g: _suz(birlestir(aday_oku(os.path.join(KOK, TARAMA, f"{g}_{yontem}_ters.csv"))), s, True)
            for g, s in sureler.items()}
    tum = [x for v in ters.values() for x in v]
    return (esik_sec(tum, sum(sureler.values()) / 3600, SAATTE_YANLIS),
            {g: esik_sec(v, sureler[g] / 3600, SAATTE_YANLIS) for g, v in ters.items()})


def rapor(cikti_csv: str, sureler: dict) -> dict:
    sat = {}
    with open(cikti_csv, encoding="utf-8") as f:
        for r in csv.DictReader(f):
            sat.setdefault(r["yontem"], {})[r["kimlik"]] = (int(r["hedef_snr"]), float(r["bulunan_snr"]))
    kim = sorted(sat["zdmf"])
    sonuc = {"yontem": {}}
    bul = {}
    for y in YONTEMLER:
        esik, gunluk = esikler(y, sureler)
        b = np.array([sat[y][k][1] >= esik for k in kim])
        h = np.array([sat[y][k][0] for k in kim])
        oran = [float(b[h == s].mean()) for s in DUZEYLER]
        bul[y] = b
        sonuc["yontem"][y] = {"esik": esik, "gunluk_esik": gunluk, "bulunan": int(b.sum()), "toplam": len(kim),
                              "oran": dict(zip(map(str, DUZEYLER), oran)), "snr50": snr50(DUZEYLER, oran)}
    sonuc["H1_p"] = mcnemar_tek_yonlu(bul["zdmf"], bul["svd_prizma"])
    sonuc["H2_p"] = mcnemar_tek_yonlu(bul["svd_prizma"], bul["svd_zdmf"])
    sonuc["H1"] = "KABUL" if sonuc["H1_p"] < 0.01 else "RED"
    sonuc["H2"] = "KABUL" if sonuc["H2_p"] < 0.01 else "RED"
    return sonuc


def rapor_yaz(s: dict) -> str:
    Y = s["yontem"]
    md = ["# SVD prizma — sabit yanlış alarmda geri bulma (12. dal)", "",
          "Ön kayıt (sonuçlardan önce commit edildi): `docs/superpowers/specs/2026-11-10-svd-prizma-design.md`. "
          "Kod: `gercek/geri_bulma.py`. Gerçek veriye (FRB 121102, 2 gün) 400 darbe eklendi (8 S/N düzeyi × 50; DM 455–645); "
          "tam arama zinciri; bulundu = eklenen varışa ±50 ms içinde, aday kurallarına uyan ve S/N'si yöntemin ters zaman "
          "eşiğini (saatte ≤ 1 yanlış alarm) aşan aday.", "",
          "| Yöntem | Eşik (birleşik) | Eşik 57644 / 57645 | " + " | ".join(f"S/N {d}" for d in DUZEYLER) +
          " | Toplam bulunan | S/N50 |",
          "|---|---|---|" + "---|" * len(DUZEYLER) + "---|---|"]
    for y in YONTEMLER:
        o = Y[y]
        g = " / ".join(f"{v:.1f}" for _, v in sorted(o["gunluk_esik"].items()))
        md.append(f"| {y} | {o['esik']:.1f} | {g} | " + " | ".join(f"{o['oran'][str(d)]:.2f}" for d in DUZEYLER) +
                  f" | {o['bulunan']}/{o['toplam']} | {o['snr50']:.1f} |")
    md += ["", f"**H1** (svd_prizma, zdmf'den çok bulur; McNemar tek yönlü, p < 0.01): p = {s['H1_p']:.2e} → **{s['H1']}**.",
           f"**H2** (svd_zdmf, svd_prizma'dan çok bulur): p = {s['H2_p']:.2e} → **{s['H2']}**"
           + (" (daha basit olan svd_prizma tercih edilir)." if s["H2"] == "RED" else "."), "",
           "Not: S/N düzeyi, eklenen darbenin ideal (beyaz gürültüde) kutu S/N'sidir; gerçek veride bulunan S/N temizleme ve "
           "gürültü yapısına göre farklıdır. S/N50: %50 bulma oranının düzeyler arası doğrusal ara değeri.", "",
           "Yorum (sonuçlar görüldükten sonra): `docs/sonuclar/svd_prizma_yorum.md`.", ""]
    yol = os.path.join(KOK, "docs", "sonuclar", "svd_prizma.md")
    with open(yol, "w", encoding="utf-8") as f:
        f.write("\n".join(md))
    return yol


if __name__ == "__main__":
    from gercek.katalog import katalog_oku
    from gercek.zemin_yarisi import _sureler_yollar
    sureler, yollar = _sureler_yollar()
    kat = {}
    for d in katalog_oku():
        kat.setdefault(d.gun, []).append(d.t_s)
    c = os.path.join(CIKTI, "geri_bulma.csv")
    adim = sys.argv[1] if len(sys.argv) > 1 else "hepsi"
    if adim in ("hepsi", "sinav"):
        print("yeni ekleme:", sinav(yollar, ekleme_listesi(sureler, kat), YONTEMLER, c,
                                    isci=max((os.cpu_count() or 4) - 2, 1)), flush=True)
    if adim in ("hepsi", "rapor"):
        s = rapor(c, sureler)
        with open(os.path.join(CIKTI, "ozet.json"), "w", encoding="utf-8") as f:
            json.dump(s, f, ensure_ascii=False, indent=1)
        print(rapor_yaz(s))
