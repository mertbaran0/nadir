# 40. dal ek kontrol: Lovell 57762_12049_..._000022 dosyasinda katalog zamani (57.075 s) ile arama adayi (52.076 s) arasinda
# tam 5.00 s fark; iki zamanda ham ve temizlenmis veride DM 450-650 taramasi ile en iyi S/N. Bagli: gercek.pencere_lovell, gercek.lovell_ag.
# Calistir: python araclar/lovell_5s_kontrol.py  (ara dosyalari %TEMP%/k5 altina yazar).
import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
os.makedirs(os.path.join(os.environ.get("TEMP", "."), "k5"), exist_ok=True)
from gercek.lovell_deney import dosyalar
from gercek.pencere_lovell import hazirla, _oku
from gercek.lovell_ag import _temizle
from gercek.kanit import kaydir_topla
e = [e for e in dosyalar() if e["ad"].startswith("57762")][0]
d, geo, u = hazirla(e["tam"])
sonuc = {}
for t in (52.0758, 57.075):
    z, m = _oku(d, u, t - 2.0, 4.0)
    tm = _temizle(z, m, geo)
    for ad, x in (("ham", np.where(m[:, None], z, 0)), ("temiz", tm)):
        best = None
        for dm in np.arange(450, 651, 2.0):
            s, _ = kaydir_topla(x, m, geo, float(dm))
            c = len(s) // 2; w = int(0.2 / geo.tsamp_s)
            seg = s[c - w:c + w]
            for b in (1, 2, 4, 8):
                k = np.convolve(seg, np.ones(b) / np.sqrt(b), "valid")
                base = np.concatenate([s[:c - w], s[c + w:]])
                kb = np.convolve(base, np.ones(b) / np.sqrt(b), "valid")
                med = np.median(kb); sd = 1.4826 * np.median(np.abs(kb - med))
                snr = (k.max() - med) / sd; i = int(k.argmax())
                if best is None or snr > best[0]:
                    best = (round(float(snr), 1), float(dm), b, round(t - 0.2 + (i + b / 2) * geo.tsamp_s, 4))
        print(f"t={t} {ad}: en iyi S/N, DM, kutu, zaman = {best}")
        sonuc[(t, ad)] = best
    if t == 52.0758:
        np.save(os.path.join(os.environ.get("TEMP", "."), "k5", "fz52.npy"), tm)
    else:
        np.save(os.path.join(os.environ.get("TEMP", "."), "k5", "fz57.npy"), tm)
np.save(os.path.join(os.environ.get("TEMP", "."), "k5", "f.npy"), np.asarray(geo.f)); np.save(os.path.join(os.environ.get("TEMP", "."), "k5", "m.npy"), m)
print("tsamp", geo.tsamp_s)
