"""F1 (62. dal) MATLAB çapraz doğrulaması için girdi: gün başına C ailesi (CNN puanları) 41. dalın biçiminde, yan bant cetveli
için ileri ve B dünyası adayları (t, DM, maske) ve Python sonuçları CSV'ye yazılır. Neden: sertifika ve cetvel sayımı MATLAB'da
bağımsız yeniden hesaplanır (matlab/oz_kalibrasyon_dogrulama.m, matlab/cetvel_capraz.m). Bağlı: gercek.oz_kalibrasyon_cnn.
Çıktı: data/matlab_ozkal_f1/.
"""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np  # noqa: E402

from cekirdek.kalibrasyon_denetci import _hiz_binom, denetle, ks_iki_ornek  # noqa: E402
from gercek import oz_kalibrasyon_cnn as F  # noqa: E402


def main() -> str:
    from gercek.dunya_analiz import icinde
    kok = os.path.join(F.KOK, "data", "matlab_ozkal_f1")
    o = json.load(open(os.path.join(F.CIKTI, "F1_cnn.json"), encoding="utf-8"))
    R, P, M = F._veri()
    for gg in o["gunler"]:
        g = gg["gun"]
        k = os.path.join(kok, g)
        os.makedirs(k, exist_ok=True)
        yaz = lambda ad, a: np.savetxt(os.path.join(k, ad), np.atleast_2d(np.asarray(a, float)), fmt="%.17g", delimiter=",")
        a, ek = F.aile_gun(g)
        s = denetle([a])
        yaz("C_esik.csv", a.esik_puan)
        yaz("C_denetim.csv", a.denetim_puan)
        yaz("C_aletg.csv", a.alet_gercek)
        yaz("C_aletd.csv", a.alet_dunya)
        yaz("C_ic.csv", [a.esik_saat, a.denetim_saat, a.alet_gercek_saat, a.alet_dunya_saat, 0, 0])
        r = s["aileler"]["C"]
        yaz("C_py.csv", [_hiz_binom(len(a.alet_gercek), a.alet_gercek_saat, len(a.alet_dunya), a.alet_dunya_saat),
                         ks_iki_ornek(a.alet_gercek, a.alet_dunya), r["c_p"], r["hiz"], r["hiz_alt"], r["hiz_ust"],
                         r["kume_alt"], r["kume_ust"]])
        yaz("ortak_py.csv", [s["esik"], s["hiz"]["nokta"], s["hiz"]["alt"], s["hiz"]["ust"],
                             {"gecerli": 1, "aralikli": 2, "yok": 3}[s["durum"]]])
        with open(os.path.join(k, "aileler.txt"), "w", encoding="ascii") as f:
            f.write("C")
        # cetvel girdileri: ileri katalog dışı eşik üstü (t, dm, maskeli) ve B dünyası eşik üstü (t, dm)
        il = np.flatnonzero((R["yon"] == "ileri") & (R["gun"] == g) & (P >= s["esik"]))
        kd = ~F._katalogda(R, il, g)
        ileri = [[R["t_s"][j], R["dm"][j], float(icinde(float(R["t_s"][j]), ek["maske"]))] for j, d in zip(il, kd) if d]
        b = ek["B"][P[ek["B"]] >= s["esik"]]
        yaz("cetvel_ileri.csv", ileri if ileri else np.zeros((0, 3)))
        yaz("cetvel_dunya.csv", [[R["t_s"][j], R["dm"][j]] for j in b])
        yaz("cetvel_saat.csv", [ek["saat"]])
    sat = []
    for i, d in enumerate(("i", "ii", "iii")):
        c = o["cetvel"][d]
        gun = [c["gunler"][gg["gun"]] for gg in o["gunler"]]
        sat.append([i + 1, gun[0]["k"], gun[0]["f"], gun[1]["k"], gun[1]["f"], c["k"], c["etkin_saat"], c["hiz"],
                    c["aralik"][0], c["aralik"][1], float(c["uyumlu"])])
    np.savetxt(os.path.join(kok, "cetvel_py.csv"), np.array(sat), fmt="%.17g", delimiter=",")
    b = o["birlesik"]
    np.savetxt(os.path.join(kok, "birlesik_py.csv"), np.array([[b["sayim"], b["saat"], b["alt"], b["ust"]]]),
               fmt="%.17g", delimiter=",")
    with open(os.path.join(kok, "gunler.txt"), "w", encoding="ascii") as f:
        f.write("\n".join(gg["gun"] for gg in o["gunler"]))
    return kok


if __name__ == "__main__":
    print(main())
