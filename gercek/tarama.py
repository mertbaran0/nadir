"""Gerçek .fil dosyasının parçalı taraması: parça oku → 8 kat seyrelt → kanal başına sağlam normalleştirme (sıfır
kanallar maskeli) → temizleme (ham / zdmf / rf_korumali) → çok adaylı tek darbe araması. "ters" yön negatif kontroldür:
parça zamanda ters çevrilir; dispers darbe toplanamaz, gürültü/parazit istatistiği değişmez → yanlış alarm hızı.
Sonuçlar parça parça CSV'ye; kaldığı yerden devam eder. Bağlı: moduller.rf.okuyucu, moduller.rf.arama, kiyas.yontemler.
"""
from __future__ import annotations

import csv
import os
import sys

if __package__ in (None, ""):
    sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import numpy as np

from moduller.rf.arama import ADAY_KUTULARI, aday_ara
from moduller.rf.modul import RFGeometri
from moduller.rf.okuyucu import FilDosyasi
from sentetik.fizik import K_DM

SEYRELTME = 8           # 81.92 µs → 655.36 µs
PARCA_S = 8.0           # parçanın kendi bölgesi
DM_ARALIK = (450.0, 650.0)   # makalenin 1. aramasıyla aynı (Aggarwal ve ark. 2021)
KAYIT_ESIGI = 6.0       # bu S/N üstü her aday kaydedilir; asıl eşik negatif kontrolden seçilir
KOLONLAR = ["parca", "t_s", "dm", "w_s", "snr"]


def seyrelt(x: np.ndarray, k: int) -> np.ndarray:
    n = (x.shape[1] // k) * k
    return x[:, :n].reshape(x.shape[0], -1, k).mean(axis=2)


def normallestir(x: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """Kanal başına (x − medyan) / (1.4826·MAD); MAD = 0 olan (sıfırlanmış/ölü) kanal maskelenir ve 0 yapılır."""
    med = np.median(x, axis=1, keepdims=True)
    mad = 1.4826 * np.median(np.abs(x - med), axis=1, keepdims=True)
    maske = mad[:, 0] > 0
    z = np.where(maske[:, None], (x - med) / np.where(mad > 0, mad, 1.0), 0.0)
    return z, maske


def dm_listesi(geo: RFGeometri, maske: np.ndarray, aralik=DM_ARALIK) -> np.ndarray:
    """Aktif bant boyunca ardışık DM'ler arasında gecikme farkı 1 örnek olacak adım."""
    f = geo.f[maske]
    adim = geo.tsamp_s / (K_DM * (f.min() ** -2 - f.max() ** -2))
    return np.arange(aralik[0], aralik[1] + adim, adim)


def ortusme_ornek(geo: RFGeometri, aralik=DM_ARALIK) -> int:
    """Parçalar arası örtüşme (seyreltilmiş örnek): en büyük DM'de tüm bant gecikmesi + en geniş kutu + pay."""
    gecikme = K_DM * aralik[1] * (geo.f.min() ** -2 - geo.f.max() ** -2)
    return int(np.ceil(gecikme / geo.tsamp_s)) + max(ADAY_KUTULARI) + 16


def temizle(z: np.ndarray, geo: RFGeometri, yontem: str) -> np.ndarray:
    from kiyas.yontemler import YONTEMLER
    return np.asarray(YONTEMLER[yontem](z, geo), dtype=np.float64)


def parca_tara(dosya: FilDosyasi, i: int, yontem: str, yon: str = "ileri", esik: float = KAYIT_ESIGI) -> list[list]:
    g0 = dosya.geometri
    geo = RFGeometri(g0.tsamp_s * SEYRELTME, g0.f_mhz)
    kendi = int(round(PARCA_S / geo.tsamp_s))
    ovl = ortusme_ornek(geo)
    bas = i * kendi
    x = seyrelt(dosya.parca(bas * SEYRELTME, (kendi + ovl) * SEYRELTME), SEYRELTME)
    if x.shape[1] <= max(ADAY_KUTULARI) * 2:
        return [[i, "", "", "", ""]]
    from gercek.dunya import blok_ici_ters, uygula, yon_coz
    z, maske = normallestir(x)
    L = z.shape[1]
    ters, kimlik = yon_coz(yon)
    if ters:
        z = z[:, ::-1].copy()
    if kimlik is not None:  # 15. dal: sıfır dünya
        z, maske = uygula(z, maske, geo.f, kimlik, blok_ici_ters(yon))
    temiz = temizle(z, geo, yontem)
    temiz[~maske] = 0.0
    adaylar = aday_ara(temiz, geo, dm_listesi(geo, maske), esik=esik, kanal_maske=maske)
    satirlar = []
    for b in adaylar:
        merkez = b.t0_ornek + b.w_ornek / 2.0
        if ters:
            merkez = L - merkez  # özgün zamana çevir (yalnız sayım için; konum anlamlı değil)
        if not (0 <= b.t0_ornek < min(kendi, L - ovl) if L > ovl else b.t0_ornek < L):
            continue  # örtüşme bölgesindeki aday bir sonraki parçanındır
        satirlar.append([i, repr((bas + merkez) * geo.tsamp_s), repr(b.dm), repr(b.w_ornek * geo.tsamp_s), repr(b.snr)])
    return satirlar or [[i, "", "", "", ""]]


def _is(a):
    yol, i, yontem, yon = a
    return parca_tara(FilDosyasi(yol), i, yontem, yon)


def tara(yol: str, cikti: str, yontem: str, yon: str = "ileri", isci: int = 1, parca_sayisi: int | None = None) -> int:
    d = FilDosyasi(yol)
    kendi = int(round(PARCA_S / (d.geometri.tsamp_s * SEYRELTME)))
    n = int(np.ceil(d.n_ornek / SEYRELTME / kendi))
    if parca_sayisi is not None:
        n = min(n, parca_sayisi)
    bitti = set()
    if os.path.isfile(cikti):
        with open(cikti, encoding="utf-8") as f:
            bitti = {int(r["parca"]) for r in csv.DictReader(f)}
    isler = [(yol, i, yontem, yon) for i in range(n) if i not in bitti]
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
                for rows in ex.map(_is, isler, chunksize=2):
                    w.writerows(rows)
                    f.flush()
        else:
            for a in isler:
                w.writerows(_is(a))
                f.flush()
    return len(isler)


if __name__ == "__main__":
    import glob
    yontem = sys.argv[1] if len(sys.argv) > 1 else "ham"
    yon = sys.argv[2] if len(sys.argv) > 2 else "ileri"
    for yol in sorted(glob.glob(os.path.join("data", "gercek", "acik", "**", "*.fil"), recursive=True)):
        gun = os.path.basename(yol).split("_")[1]
        c = os.path.join("data", "gercek", "tarama", f"{gun}_{yontem}_{yon}.csv")
        print(gun, yontem, yon, "parça:", tara(yol, c, yontem, yon, isci=max((os.cpu_count() or 4) - 2, 1)), flush=True)
