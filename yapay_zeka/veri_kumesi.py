"""İmza tarayıcı için etiketli örnekler: sentetik üreteçte TEK bir tür açılır, o katmanın katkısı (Δ) saf örnektir;
örnek = Δ + η·N(0,1); v2: yarısında η = 0 (ayrıştırıcı çıktıları çoğunlukla gürültüsüzdür). Eğitimde görülmeyen K2 türleri açık küme sınavıdır.
CSV'ye satır satır yazılır, kaldığı yerden devam eder. Bağlı: sentetik, moduller.rf.ozellikler.
"""
from __future__ import annotations

import csv
import os
import sys

if __package__ in (None, ""):
    sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import numpy as np

from moduller.rf.modul import RFGeometri
from moduller.rf.ozellikler import OZELLIK_ADLARI, ozellikler
from sentetik.ayar import DarbeAyari, KazancAyari, KirmiziAyari, Olcek, ParazitK1, ParazitK2, VektorAyari
from sentetik.uretec import uret

OLCEK = Olcek("k8", 256, 1.024e-3, 8.0)
GEO = RFGeometri(OLCEK.tsamp_s, tuple(OLCEK.frekanslar_mhz))
SINIFLAR = ["arka_plan", "rfi_dar", "rfi_genis", "rfi_periyodik", "frb_tek_darbe", "pulsar"]  # = RF_IMZALARI adları
ACIK_SINIFLAR = ["k2_sebeke", "k2_radar", "k2_uydu"]  # eğitimde YOK
ETA_ARALIK = (0.05, 0.5)
ETA_SIFIR_OLASILIK = 0.5  # v2: örneklerin yarısı gürültüsüz (ayrıştırıcı çıktıları çoğunlukla gürültüsüz model/tahmin)
KOLONLAR = ["kume", "sinif", "tohum", "eta"] + OZELLIK_ADLARI


def kume_adi(sinif: str, tohum: int) -> str:
    if sinif in ACIK_SINIFLAR:
        return "acik"
    return ("egitim", "egitim", "egitim", "dogrulama", "sinav")[tohum % 5]


def _logu(rng, a, b):
    return float(np.exp(rng.uniform(np.log(a), np.log(b))))


def _sinif_no(sinif: str) -> int:
    return SINIFLAR.index(sinif) if sinif in SINIFLAR else 100 + ACIK_SINIFLAR.index(sinif)


def ornek_ayari(sinif: str, tohum: int) -> tuple[VektorAyari, list[str], float]:
    """Sınıf için rastgele parametreli tek türlü vektör ayarı, toplanacak katmanlar ve gürültü payı η."""
    rng = np.random.default_rng([tohum, _sinif_no(sinif)])
    T = OLCEK.sure_s
    if sinif == "arka_plan":
        kw = {"kirmizi": KirmiziAyari(float(rng.uniform(1.0, 2.5)), float(rng.uniform(0.2, 2.0)),
                                      float(rng.uniform(0.2, 0.9))),
              "kazanc": KazancAyari(float(rng.uniform(0.05, 0.4)), float(rng.uniform(0.0, 0.1)),
                                    float(rng.uniform(20, 80)), float(rng.uniform(0.0, 0.1)), float(rng.uniform(5, 30)))}
        katman = ["kirmizi", "kazanc"]
    elif sinif in ("rfi_dar", "rfi_genis", "rfi_periyodik"):
        siddet = _logu(rng, 0.3, 3.0)
        if sinif == "rfi_dar":
            p = ParazitK1("dar", siddet, float(rng.uniform(0.01, 0.1)))
        elif sinif == "rfi_genis":
            p = ParazitK1("genis", siddet, float(rng.uniform(0.002, 0.03)))
        else:
            p = ParazitK1("periyodik", siddet, float(rng.uniform(0.02, 0.2)), periyot_s=_logu(rng, 0.05, 2.0))
        kw, katman = {"k1": (p,)}, ["parazit_k1"]
    elif sinif == "frb_tek_darbe":
        d = DarbeAyari("frb", _logu(rng, 10, 1000), _logu(rng, 1e-3, 0.04), float(rng.uniform(10, 60)),
                       ilk_varis_s=float(rng.uniform(1.0, T - 2.0)))
        kw, katman = {"darbeler": (d,)}, ["darbe"]
    elif sinif == "pulsar":
        P = _logu(rng, 0.2, 2.0)
        d = DarbeAyari("pulsar", _logu(rng, 5, 500), min(_logu(rng, 1e-3, 0.02), P / 5), float(rng.uniform(15, 80)),
                       periyot_s=P, ilk_varis_s=float(rng.uniform(0.0, P)))
        kw, katman = {"darbeler": (d,)}, ["darbe"]
    elif sinif == "k2_sebeke":
        kw = {"k2": (ParazitK2("sebeke", _logu(rng, 0.3, 3.0), float(rng.uniform(0.02, 0.2))),)}
        katman = ["parazit_k2"]
    elif sinif == "k2_radar":
        c0 = int(rng.integers(0, 200))
        prm = {"pri_s": _logu(rng, 0.05, 1.0), "kanal_araligi": [c0, int(min(256, c0 + rng.integers(20, 256)))]}
        kw, katman = {"k2": (ParazitK2("radar", _logu(rng, 0.5, 5.0), 0.1, prm),)}, ["parazit_k2"]
    elif sinif == "k2_uydu":
        prm = {"f0_mhz": float(rng.uniform(1360, 1660)), "hiz_mhz_s": float(rng.choice([-1, 1]) * _logu(rng, 0.5, 30)),
               "genislik_kanal": int(rng.integers(1, 6))}
        kw, katman = {"k2": (ParazitK2("uydu", _logu(rng, 0.3, 3.0), 0.1, prm),)}, ["parazit_k2"]
    else:
        raise ValueError(sinif)
    eta = float(rng.uniform(*ETA_ARALIK))
    if rng.uniform() < ETA_SIFIR_OLASILIK:
        eta = 0.0
    return VektorAyari(OLCEK, int(tohum), **kw), katman, eta


def ornek(sinif: str, tohum: int) -> tuple[np.ndarray, float]:
    ayar, katman, eta = ornek_ayari(sinif, tohum)
    s = uret(ayar)
    delta = sum(s.katmanlar[k][0] for k in katman)
    gurultu = np.random.default_rng([tohum, _sinif_no(sinif), 999]).normal(size=delta.shape)
    return delta + eta * gurultu, eta


def satir(is_: tuple[str, int]) -> list:
    sinif, tohum = is_
    x, eta = ornek(sinif, tohum)
    return [kume_adi(sinif, tohum), sinif, tohum, eta] + [repr(float(v)) for v in ozellikler(x, GEO)]


def kume_uret(yol: str, n_sinif: int, n_acik: int, isci: int = 1) -> int:
    """Eksik (sınıf, tohum) satırlarını ekler; eklenen satır sayısını döndürür."""
    var = set()
    if os.path.isfile(yol):
        with open(yol, encoding="utf-8") as f:
            var = {(r["sinif"], int(r["tohum"])) for r in csv.DictReader(f)}
    isler = [(s, t) for s in SINIFLAR for t in range(n_sinif)] + [(s, t) for s in ACIK_SINIFLAR for t in range(n_acik)]
    isler = [i for i in isler if i not in var]
    if not isler:
        return 0
    os.makedirs(os.path.dirname(os.path.abspath(yol)), exist_ok=True)
    yeni = not os.path.isfile(yol)
    with open(yol, "a", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        if yeni:
            w.writerow(KOLONLAR)
        if isci > 1:
            from concurrent.futures import ProcessPoolExecutor
            with ProcessPoolExecutor(isci) as ex:
                for r in ex.map(satir, isler, chunksize=4):
                    w.writerow(r)
                    f.flush()
        else:
            for i in isler:
                w.writerow(satir(i))
                f.flush()
    return len(isler)


def kume_oku(yol: str) -> dict:
    with open(yol, encoding="utf-8") as f:
        r = list(csv.DictReader(f))
    return {"kume": np.array([a["kume"] for a in r]), "sinif": np.array([a["sinif"] for a in r]),
            "tohum": np.array([int(a["tohum"]) for a in r]),
            "X": np.array([[float(a[k]) for k in OZELLIK_ADLARI] for a in r])}


if __name__ == "__main__":
    n = int(sys.argv[1]) if len(sys.argv) > 1 else 400
    print("eklenen:", kume_uret(os.path.join("data", "yapay_zeka", "ornekler.csv"), n, n // 2,
                                isci=max((os.cpu_count() or 4) - 2, 1)))
