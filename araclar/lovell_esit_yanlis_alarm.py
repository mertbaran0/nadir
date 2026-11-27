"""Lovell karsilastirmasinda yontemleri ayni olculen yanlis alarm sayisinda yeniden karsilastirir.

Kaynak: hakem raporu 3 (27 Kasim 2026) ekindeki betik, degistirilmeden alindi.
SONRADAN yapilan, betimleyici bir denetimdir; on kayitli degildir ve on kayitli sonuclarin yerine gecmez.
Girdi: paketteki data/f4 klasoru. Calistirma:  python -I lovell_esit_yanlis_alarm.py <yol>/data/f4
"""
import csv
import sys

import numpy as np
from scipy.stats import binomtest

D = sys.argv[1]
LISTE = np.loadtxt(D + "/matlab/liste.csv", delimiter=",", ndmin=2)           # sinama: dosya no, t_s
SAAT = float(np.loadtxt(D + "/matlab/parametre.csv", delimiter=","))          # maskeli saat, tek dunya
# sutunlar: rol (1 esik d9-d16, 2 denetim d21-d24, 3 ileri), acik, dosya, t_s, puan, yarim genislik, grup (1 sinama)
M = {ad: np.loadtxt(f"{D}/matlab/{dosya}.csv", delimiter=",")
     for ad, dosya in (("ag", "motor"), ("fetch", "f4a"), ("heimdall_fetch", "f4b"))}
ADAY = list(csv.DictReader(open(D + "/adaylar.csv", encoding="utf-8")))
assert len(ADAY) == len(M["ag"]) and np.allclose([float(r["t_s"]) for r in ADAY], M["ag"][:, 3]), "satir sirasi uyusmuyor"
M["sn_kurali"] = M["ag"].copy()
M["sn_kurali"][:, 4] = [float(r["snr"]) for r in ADAY]                        # ayni adaylar, puan = on uc S/N
ADLAR = ("ag", "sn_kurali", "fetch", "heimdall_fetch")


def bulunan(a, esik):
    f = a[(a[:, 0] == 3) & (a[:, 6] == 1)]
    return np.array([np.any(f[(f[:, 2] == no) & (np.abs(f[:, 3] - t) <= 0.05 + f[:, 5] + 1e-12), 4] >= esik)
                     for no, t in LISTE])


def dunya_puanlari(a, roller):
    return np.sort(a[np.isin(a[:, 0], roller) & (a[:, 1] == 1), 4])[::-1]


print(f"sinama darbesi {len(LISTE)}; esik dunyalari {8 * SAAT:.2f} sa, denetim {4 * SAAT:.2f} sa")
for baslik, roller, izin in (("esik d9-d16'da, en fazla 3 yanlis alarm (yayimlanan kural)", [1], 3),
                             ("denetim d21-d24'te 0 yanlis alarm", [2], 0),
                             ("denetim d21-d24'te en fazla 1 (saatte 1)", [2], 1),
                             ("denetim d21-d24'te en fazla 3", [2], 3),
                             ("12 dunyanin tumunde en fazla 5 (saatte 1)", [1, 2], 5)):
    print("\n" + baslik)
    sonuc = {}
    for ad in ADLAR:
        esik = np.nextafter(dunya_puanlari(M[ad], roller)[izin], np.inf)
        sonuc[ad] = bulunan(M[ad], esik)
        b = int((dunya_puanlari(M[ad], [1]) >= esik).sum())
        c = int((dunya_puanlari(M[ad], [2]) >= esik).sum())
        print(f"  {ad:15s} esik {esik:9.4g}  bulunan {sonuc[ad].sum():2d}  yanlis alarm: esik-dunyasi {b}, denetim {c}")
    for ad in ADLAR[1:]:
        x = int((sonuc["ag"] & ~sonuc[ad]).sum())
        y = int((sonuc[ad] & ~sonuc["ag"]).sum())
        p = binomtest(x, x + y, 0.5).pvalue if x + y else 1.0
        print(f"    ag - {ad}: yalniz ag {x}, yalniz oteki {y}, iki yonlu P = {p:.3f}")

print("\nyayimlanan S/N kurali (8.58):", int(bulunan(M["sn_kurali"], 8.58 - 1e-9).sum()), "darbe; yanlis alarm esik-dunyasi",
      int((dunya_puanlari(M["sn_kurali"], [1]) >= 8.58 - 1e-9).sum()), ", denetim",
      int((dunya_puanlari(M["sn_kurali"], [2]) >= 8.58 - 1e-9).sum()))
sinama_esik = [r for r in ADAY if r["rol"] == "esik"]
print("esik dunyasi adaylari:", len(sinama_esik), "| sinama dosyalarindan:", sum(r["grup"] == "sinama" for r in sinama_esik))
i = np.where((M["ag"][:, 0] == 1) & (M["ag"][:, 1] == 1))[0]
print("agin esigini belirleyen en yuksek 4 esik-dunyasi puani:",
      [(ADAY[k]["grup"], round(float(M["ag"][k, 4]), 3)) for k in sorted(i, key=lambda k: -M["ag"][k, 4])[:4]])
