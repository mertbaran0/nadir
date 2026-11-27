"""Aday sınıflandırıcının veri kümesi — KATALOG KULLANILMAZ. Her gün için:
- ters_aday (0): ters zaman taramasının adayları (kurallardan geçen, S/N ≥ 6) — kesinlikle darbe değil;
- ekleme (1): ters zaman verisine eklenen sentetik dispers darbelerden aramada aday olanlar;
- ileri_aday (−1, etiketsiz): ileri taramanın adayları — yalnız sınav (katalogla sonra eşlenir).
İki eğitim sınıfı da ters veriden: model ileri/ters farkını kısayol olarak öğrenemez. Kaldığı yerden devam eder.
Bağlı: gercek.kesit, gercek.aday_ozellik, gercek.kiyas, gercek.tarama, moduller.rf.okuyucu.
"""
from __future__ import annotations

import csv
import os
import sys

if __package__ in (None, ""):
    sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import numpy as np

from gercek.aday_ozellik import OZELLIKLER, aday_ozellikleri
from gercek.kesit import EklenenDarbe, ham_kesit, hazirla
from gercek.kiyas import Aday, aday_oku, birlestir, gecerli
from gercek.tarama import DM_ARALIK, dm_listesi
from moduller.rf.arama import ADAY_KUTULARI, aday_ara
from moduller.rf.okuyucu import FilDosyasi
from sentetik.fizik import K_DM

YARIM_PENCERE_S = 2.5
EN_AZ_SNR = 6.0
F_UST, F_ALT_AKTIF = 1774.53125, 1124.53125
KOLONLAR = ["gun", "kaynak", "sinif", "anahtar", "t_s", "dm", "w_s", "snr"] + OZELLIKLER


def _w_max(geo) -> float:
    return max(ADAY_KUTULARI) * geo.tsamp_s


def ozellik_satiri(dosya: FilDosyasi, a: Aday, yon: str, yontem: str = "zdmf") -> list | None:
    """Kayıtlı bir adayın (ileri ya da ters tarama) kesitini alıp özelliklerini hesaplar."""
    t0, t1 = a.t_s - YARIM_PENCERE_S, a.t_s + YARIM_PENCERE_S
    if t0 < 0 or t1 > dosya.sure_s:
        return None
    x, geo = ham_kesit(dosya, t0, t1)
    z, m = hazirla(x, geo, yon, yontem=yontem)
    o = int(round(YARIM_PENCERE_S / geo.tsamp_s))
    from gercek.dunya import yon_coz
    if yon_coz(yon)[0]:
        o = z.shape[1] - 1 - o
    w = max(int(round(a.w_s / geo.tsamp_s)), 1)
    return list(aday_ozellikleri(z, m, geo, a.dm, o - w // 2, w))


def ekleme_satiri(dosya: FilDosyasi, gun: str, i: int, yontem: str = "zdmf", yon: str = "ters",
                  tohum: int = 77) -> list | None:
    """Kontrol verisine (varsayılan: ters; 15. dal: sıfır dünya "d<k>") rastgele bir darbe ekler; aramada aday olursa
    ve kurallardan geçerse özellik satırı."""
    rng = np.random.default_rng([int(gun), i, tohum])
    tau = float(rng.uniform(YARIM_PENCERE_S + 1, dosya.sure_s - YARIM_PENCERE_S - 1))
    x, geo = ham_kesit(dosya, tau - YARIM_PENCERE_S, tau + YARIM_PENCERE_S)
    dm = float(rng.uniform(455, 645))
    supurme = K_DM * dm * (F_ALT_AKTIF ** -2 - F_UST ** -2) / geo.tsamp_s
    merkez = int(x.shape[1] // 2 - supurme // 2)
    d = EklenenDarbe(dm, merkez, float(np.exp(rng.uniform(np.log(5e-4), np.log(0.015)))),
                     float(rng.uniform(1150, 1775)), float(np.exp(rng.uniform(np.log(80), np.log(1000)))),
                     float(np.exp(rng.uniform(np.log(6), np.log(30)))))
    z, m = hazirla(x, geo, yon, ekle=d, yontem=yontem)
    ad = [a for a in aday_ara(z, geo, dm_listesi(geo, m), esik=EN_AZ_SNR, kanal_maske=m)
          if abs(a.t0_ornek + a.w_ornek / 2 - merkez) <= max(a.w_ornek, 10)]
    if not ad:
        return None
    b = max(ad, key=lambda a: a.snr)
    aa = Aday(tau, b.dm, b.w_ornek * geo.tsamp_s, b.snr)
    if not gecerli(aa, DM_ARALIK, _w_max(geo), dosya.sure_s, F_UST, F_ALT_AKTIF):
        return None
    return [gun, "ekleme", 1, f"e{i}", repr(tau), repr(b.dm), repr(aa.w_s), repr(b.snr)] + \
        [repr(float(v)) for v in aday_ozellikleri(z, m, geo, b.dm, b.t0_ornek, b.w_ornek)]


def _is(a):
    yol, gun, tur, i, aday = a[:5]
    yontem = a[5] if len(a) > 5 else "zdmf"
    d = FilDosyasi(yol)
    if tur == "ekleme":
        r = ekleme_satiri(d, gun, i, yontem)
        return r or [gun, "ekleme_yok", 1, f"e{i}", "", "", "", ""] + [""] * len(OZELLIKLER)
    f = ozellik_satiri(d, aday, "ters" if tur == "ters_aday" else "ileri", yontem)
    sinif = 0 if tur == "ters_aday" else -1
    if f is None:
        return [gun, tur + "_kenar", sinif, f"{tur[0]}{i}", "", "", "", ""] + [""] * len(OZELLIKLER)
    return [gun, tur, sinif, f"{tur[0]}{i}", repr(aday.t_s), repr(aday.dm), repr(aday.w_s), repr(aday.snr)] + \
        [repr(float(v)) for v in f]


def adaylar(yol_csv: str, sure_s: float, tsamp_dec: float) -> list[Aday]:
    return [a for a in birlestir(aday_oku(yol_csv)) if a.snr >= EN_AZ_SNR
            and gecerli(a, DM_ARALIK, max(ADAY_KUTULARI) * tsamp_dec, sure_s, F_UST, F_ALT_AKTIF)]


def kume_uret(yol_fil: str, gun: str, tarama_dizini: str, cikti: str, n_ekleme: int, yontem: str = "zdmf",
              isci: int = 1) -> int:
    d = FilDosyasi(yol_fil)
    ts = d.geometri.tsamp_s * 8
    isler = []
    for tur, yon in (("ters_aday", "ters"), ("ileri_aday", "ileri")):
        for i, a in enumerate(adaylar(os.path.join(tarama_dizini, f"{gun}_{yontem}_{yon}.csv"), d.sure_s, ts)):
            isler.append((yol_fil, gun, tur, i, a, yontem))
    isler += [(yol_fil, gun, "ekleme", i, None, yontem) for i in range(n_ekleme)]
    var = set()
    if os.path.isfile(cikti):
        with open(cikti, encoding="utf-8") as f:
            var = {(r["gun"], r["anahtar"]) for r in csv.DictReader(f)}
    anahtar = lambda a: f"{a[2][0]}{a[3]}" if a[2] != "ekleme" else f"e{a[3]}"
    isler = [a for a in isler if (gun, anahtar(a)) not in var]
    if not isler:
        return 0
    os.makedirs(os.path.dirname(os.path.abspath(cikti)), exist_ok=True)
    yeni = not os.path.isfile(cikti)
    with open(cikti, "a", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        if yeni:
            w.writerow(KOLONLAR)
        if isci > 1:
            from concurrent.futures import ProcessPoolExecutor
            with ProcessPoolExecutor(isci) as ex:
                for r in ex.map(_is, isler, chunksize=8):
                    w.writerow(r)
                    f.flush()
        else:
            for a in isler:
                w.writerow(_is(a))
                f.flush()
    return len(isler)


def kume_oku(yol: str) -> list[dict]:
    with open(yol, encoding="utf-8") as f:
        return [r for r in csv.DictReader(f) if r["t_s"]]


if __name__ == "__main__":
    import glob
    n = int(sys.argv[1]) if len(sys.argv) > 1 else 4000
    yontem = sys.argv[2] if len(sys.argv) > 2 else "zdmf"
    klasor = "siniflandirici" if yontem == "zdmf" else f"siniflandirici_{yontem}"
    for yol in sorted(glob.glob(os.path.join("data", "gercek", "acik", "**", "*.fil"), recursive=True)):
        gun = os.path.basename(yol).split("_")[1]
        print(gun, kume_uret(yol, gun, os.path.join("data", "gercek", "tarama"),
                             os.path.join("data", "gercek", klasor, "kume.csv"), n, yontem=yontem,
                             isci=max((os.cpu_count() or 4) - 2, 1)), flush=True)
