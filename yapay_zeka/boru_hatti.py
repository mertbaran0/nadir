"""Boru hattı kümesi: tek türlü vektörde (gürültü dahil) RF ayrıştırıcıları sırayla çalışır; gerçek katkıyla (Δ) en çok
ilişkili bileşen o türün etiketini alır. Kural tabanlı puanlayıcı (provenance'a bakar) ile öğrenen puanlayıcı (yalnız
veriye bakar) burada yan yana sınanır; K2 vektörlerinde doğru cevap BİLİNMİYOR'dur. Bağlı: moduller.rf, yapay_zeka.veri_kumesi.
"""
from __future__ import annotations

import csv
import os
import sys

if __package__ in (None, ""):
    sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import numpy as np

from moduller.rf.ozellikler import OZELLIK_ADLARI, ozellikler
from sentetik.uretec import uret
from yapay_zeka.veri_kumesi import ACIK_SINIFLAR, GEO, SINIFLAR, ornek_ayari

ESLESME_KORELASYON = 0.3  # bileşen gerçek katkıyla en az bu kadar ilişkiliyse o türün temsilcisi sayılır (keyfi)
TOHUM_KAYMA = 5000  # saf örnek kümesinden ayrı tohumlar (geliştirme kümesi; v1 → v2 teşhisinde görüldü)
SINAV_TOHUM_KAYMA = 9000  # son değerlendirme: v2 tasarlanırken HİÇ görülmedi
KOLONLAR = ["sinif", "tohum", "ayristirici", "dm", "korelasyon", "eslesen"] + OZELLIK_ADLARI


def ayristiricilar():
    from moduller.rf.ayristiricilar.arka_plan import ArkaPlan
    from moduller.rf.ayristiricilar.dar_parazit import DarParazit
    from moduller.rf.ayristiricilar.genis_parazit import GenisParazitKorumali
    from moduller.rf.ayristiricilar.periyodik_parazit import PeriyodikParazit
    from moduller.rf.ayristiricilar.pulsar import Pulsar
    from moduller.rf.ayristiricilar.tek_darbe import TekDarbe
    g = GEO
    return [DarParazit(g), ArkaPlan(g), GenisParazitKorumali(g), PeriyodikParazit(g), TekDarbe(g), Pulsar(g)]


def _kor(a: np.ndarray, b: np.ndarray) -> float:
    na, nb = np.linalg.norm(a), np.linalg.norm(b)
    return float((a.ravel() @ b.ravel()) / (na * nb)) if na > 0 and nb > 0 else 0.0


def vektor_bilesenleri(sinif: str, tohum: int, kayma: int = TOHUM_KAYMA) -> list[list]:
    """Vektördeki her bileşen için bir satır; en ilişkili (≥ eşik) bileşen 'eslesen' işaretlenir."""
    ayar, katman, _ = ornek_ayari(sinif, tohum + kayma)
    s = uret(ayar)
    gercek = sum(s.katmanlar[k][0] for k in katman)
    kalan = np.array(s.veri[0], dtype=np.float64)
    satirlar = []
    for d in ayristiricilar():
        if not d.applicable(kalan)[0]:
            continue
        c = d.extract(kalan, {})
        a = np.asarray(c.materialize(), dtype=np.float64)
        kalan = kalan - a
        dm = c.params.get("dm")
        satirlar.append([sinif, tohum, d.name, "" if dm is None else float(dm), _kor(a, gercek), False]
                        + [repr(float(v)) for v in ozellikler(a, GEO)])
    if satirlar:
        i = int(np.argmax([r[4] for r in satirlar]))
        if satirlar[i][4] >= ESLESME_KORELASYON:
            satirlar[i][5] = True
    if not any(r[5] for r in satirlar):  # hiçbir bileşen yakalayamadı: kayıt olsun diye boş satır
        satirlar.append([sinif, tohum, "", "", 0.0, False] + [""] * len(OZELLIK_ADLARI))
    return satirlar


def _is(a):
    return vektor_bilesenleri(*a)


def kume_uret(yol: str, n_sinif: int, n_acik: int, isci: int = 1, kayma: int = TOHUM_KAYMA) -> int:
    var = set()
    if os.path.isfile(yol):
        with open(yol, encoding="utf-8") as f:
            var = {(r["sinif"], int(r["tohum"])) for r in csv.DictReader(f)}
    isler = [(s, t) for s in SINIFLAR for t in range(n_sinif)] + [(s, t) for s in ACIK_SINIFLAR for t in range(n_acik)]
    isler = [(s, t, kayma) for s, t in isler if (s, t) not in var]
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
                for rows in ex.map(_is, isler):
                    w.writerows(rows)
                    f.flush()
        else:
            for i in isler:
                w.writerows(_is(i))
                f.flush()
    return len(isler)


def kume_oku(yol: str) -> list[dict]:
    with open(yol, encoding="utf-8") as f:
        return list(csv.DictReader(f))


if __name__ == "__main__":
    n = int(sys.argv[1]) if len(sys.argv) > 1 else 30
    sinav = "--sinav" in sys.argv
    print("eklenen:", kume_uret(os.path.join("data", "yapay_zeka", "boru_hatti_sinav.csv" if sinav else "boru_hatti.csv"),
                                n, n, isci=max((os.cpu_count() or 4) - 2, 1),
                                kayma=SINAV_TOHUM_KAYMA if sinav else TOHUM_KAYMA))
