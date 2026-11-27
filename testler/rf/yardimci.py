"""RF testleri için ortak yardımcılar: küçük ölçekli sentetik vektör üretip diske yazma.
Bağlı: sentetik.
"""
import dataclasses

from sentetik.ayar import Olcek, VektorAyari
from sentetik.calistir import vektor_kaydet
from sentetik.uretec import uret

O = Olcek("rf_test", 64, 1.024e-3, 20.0)


def ayar(**kw) -> VektorAyari:
    return dataclasses.replace(VektorAyari(O, 21), **kw)


def diske(tmp_path, a: VektorAyari, ad: str = "v"):
    s = uret(a)
    d = str(tmp_path / ad)
    vektor_kaydet(d, ad, s, diziler=True, fil=True)
    return d, s


def darbe_snr(x, geo, dm: float, t_varis_s: float, w_s: float) -> float:
    """Darbenin BİLİNEN yerinde ve DM'inde S/N (en uygun kutu, varışın çevresinde). Global en yüksek S/N, darbe yerine
    geride kalan bir parazit izini bulabileceği için karşılaştırmalarda bu kullanılır."""
    import numpy as np

    from moduller.rf.arama import _hazirla, dedisperse
    from moduller.rf.ayarlar import KUTU_IZGARASI

    r, sig = _hazirla(dedisperse(x, dm, geo), geo.tsamp_s)
    t0, wo = round(t_varis_s / geo.tsamp_s), w_s / geo.tsamp_s
    en = -np.inf
    for k in KUTU_IZGARASI:
        if k > 3 * wo:
            break
        for s in range(max(t0 - k, 0), t0 + int(wo) + 1):
            en = max(en, float(r[s:s + k].sum() / (sig * np.sqrt(k))))
    return en
