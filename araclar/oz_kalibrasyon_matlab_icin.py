"""41. dal MATLAB çapraz doğrulaması için girdi: S1'in (Arecibo) aile verilerini ve Python sertifikasının sayılarını CSV'ye yazar.
Neden: kalibrasyon denetçisinin istatistikleri (eşik, binom, KS, Poisson, karar) MATLAB'da bağımsız yeniden hesaplanır.
Bağlı: gercek.oz_kalibrasyon, cekirdek.kalibrasyon_denetci. Çıktı: data/matlab_ozkal/.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np  # noqa: E402

from cekirdek.kalibrasyon_denetci import denetle, ks_iki_ornek, _hiz_binom  # noqa: E402
from gercek.oz_kalibrasyon import KOK, aileler_arecibo  # noqa: E402


def main() -> str:
    cikti = os.path.join(KOK, "data", "matlab_ozkal")
    os.makedirs(cikti, exist_ok=True)
    yaz = lambda ad, a: np.savetxt(os.path.join(cikti, ad), np.atleast_2d(np.asarray(a, float)), fmt="%.17g", delimiter=",")
    aileler = aileler_arecibo()
    s = denetle(aileler)
    for a in aileler:
        yaz(f"{a.ad}_esik.csv", a.esik_puan)
        yaz(f"{a.ad}_denetim.csv", a.denetim_puan if a.denetim_puan is not None else [])
        yaz(f"{a.ad}_aletg.csv", a.alet_gercek)
        yaz(f"{a.ad}_aletd.csv", a.alet_dunya)
        sz = a.sizinti or (0, 0)
        yaz(f"{a.ad}_ic.csv", [a.esik_saat, a.denetim_saat, a.alet_gercek_saat, a.alet_dunya_saat, sz[0], sz[1]])
        r = s["aileler"][a.ad]
        p_hiz = _hiz_binom(len(a.alet_gercek), a.alet_gercek_saat, len(a.alet_dunya), a.alet_dunya_saat)
        p_dag = ks_iki_ornek(a.alet_gercek, a.alet_dunya)
        c_p = r["c_p"] if r["c_p"] is not None and np.isfinite(r["c_p"]) else -1.0
        yaz(f"{a.ad}_py.csv", [p_hiz, p_dag, c_p, r["hiz"], r["hiz_alt"], r["hiz_ust"], r["kume_alt"], r["kume_ust"]])
    yaz("ortak_py.csv", [s["esik"], s["hiz"]["nokta"], s["hiz"]["alt"], s["hiz"]["ust"],
                         {"gecerli": 1, "aralikli": 2, "yok": 3}[s["durum"]]])
    with open(os.path.join(cikti, "aileler.txt"), "w", encoding="ascii") as f:
        f.write("\n".join(a.ad for a in aileler))
    return cikti


if __name__ == "__main__":
    print(main())
