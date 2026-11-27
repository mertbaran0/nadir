"""Ekleme sınavı (11. dal): gerçek veriye bilinen darbeler eklenir (düşük DM 20–100 ve yüksek DM 450–650; S/N 15),
her temizleme yöntemi uygulanır, ekleme konumunda kutu S/N'si ölçülür. Düşük DM'de ZDMF gibi "ortak kısmı sil"
yöntemleri darbeyi zayıflatır — zemin yöntemlerinin bu bedeli ödeyip ödemediği burada ölçülür. Aynı eklemeler tüm
yöntemlere aynen uygulanır; orijinal dosyaya yazılmaz. Bağlı: gercek.kesit, gercek.tarama, kiyas.yontemler.
"""
from __future__ import annotations

import csv
import os
import sys

if __package__ in (None, ""):
    sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import numpy as np

from gercek.kesit import EklenenDarbe, darbe_ekle, ham_kesit
from gercek.tarama import normallestir
from moduller.rf.arama import ADAY_KUTULARI, _hazirla, dedisperse
from sentetik.fizik import K_DM, dm_gecikme_s

HEDEF_SNR = 15.0
ARA = 10  # örnek: ekleme konumu çevresinde arama


def ekleme_listesi(sureler: dict, n_dusuk: int = 200, n_yuksek: int = 100, tohum: int = 2026) -> list[dict]:
    rng = np.random.default_rng(tohum)
    gunler = sorted(sureler)
    out = []
    for tur, n, (lo, hi) in (("dusuk", n_dusuk, (20.0, 100.0)), ("yuksek", n_yuksek, (450.0, 650.0))):
        for i in range(n):
            g = gunler[int(rng.integers(len(gunler)))]
            out.append({"kimlik": f"{tur}{i}", "tur": tur, "gun": g,
                        "tau": float(rng.uniform(3.0, sureler[g] - 4.0)), "dm": float(rng.uniform(lo, hi)),
                        "w_s": float(np.exp(rng.uniform(np.log(1e-3), np.log(1e-2)))),
                        "f_merkez": float(rng.uniform(1150, 1775)), "fwhm": float(np.exp(rng.uniform(np.log(80), np.log(1000)))),
                        "snr": HEDEF_SNR})
    return out


def olc(dosya, e: dict, yontemler: list[str]) -> dict:
    """Eklemeyi bir kez yap, her yöntemle temizle, ekleme konumunda (bilinen DM) en iyi kutu S/N'si."""
    from kiyas.yontemler import YONTEMLER
    g0 = dosya.geometri
    supurme = K_DM * e["dm"] * (g0.f.min() ** -2 - g0.f.max() ** -2)
    x, geo = ham_kesit(dosya, e["tau"] - 1.0, e["tau"] + supurme + 1.0)
    z, m = normallestir(x)
    merkez = int(round(1.0 / geo.tsamp_s))
    d = EklenenDarbe(e["dm"], merkez, e["w_s"], e["f_merkez"], e["fwhm"], e["snr"])
    z = z + darbe_ekle(z, geo, m, d)
    z[~m] = 0.0
    kay = np.rint(dm_gecikme_s(e["dm"], geo.f, geo.f[0]) / geo.tsamp_s).astype(int)
    gecerli = z.shape[1] - int(kay[m].max())
    out = {}
    for y in yontemler:
        t = np.array(YONTEMLER[y](z, geo), dtype=np.float64)
        t[~m] = 0.0
        r, sig = _hazirla(dedisperse(t, e["dm"], geo)[:gecerli], geo.tsamp_s)
        S = np.concatenate([[0.0], np.cumsum(r)])
        en = -np.inf
        for w in ADAY_KUTULARI:
            a, b = max(merkez - ARA - w // 2, 0), min(merkez + ARA - w // 2, r.size - w)
            if b > a and sig > 0:
                en = max(en, float(((S[a + w:b + w] - S[a:b]) / (sig * np.sqrt(w))).max()))
        out[y] = en
    return out


def _is(a):
    from moduller.rf.okuyucu import FilDosyasi
    yol, e, yontemler = a
    r = olc(FilDosyasi(yol), e, yontemler)
    return [[e["kimlik"], e["tur"], e["gun"], repr(e["tau"]), repr(e["dm"]), y, repr(v)] for y, v in r.items()]


def sinav(yollar: dict, eklemeler: list[dict], yontemler: list[str], cikti: str, isci: int = 1) -> int:
    var = set()
    if os.path.isfile(cikti):
        with open(cikti, encoding="utf-8") as f:
            var = {r["kimlik"] for r in csv.DictReader(f)}
    isler = [(yollar[e["gun"]], e, yontemler) for e in eklemeler if e["kimlik"] not in var]
    if not isler:
        return 0
    os.makedirs(os.path.dirname(os.path.abspath(cikti)), exist_ok=True)
    yeni = not os.path.isfile(cikti)
    with open(cikti, "a", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        if yeni:
            w.writerow(["kimlik", "tur", "gun", "tau", "dm", "yontem", "snr"])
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


def sonuc_oku(yol: str) -> dict:
    """{(tur, yöntem): [S/N, ...]}"""
    out: dict = {}
    with open(yol, encoding="utf-8") as f:
        for r in csv.DictReader(f):
            out.setdefault((r["tur"], r["yontem"]), []).append(float(r["snr"]))
    return out
