# NADIR - 43b. dal: on kayitli periyodiklik kosulari (P1 200, P2 100, P3 50 sentetik; P6 12 Lovell dosyasi) Colab'da.
# Bu dosyanin TAMAMINI tek bir Colab hucresine yapistirip calistirin. GPU gerekmez; cok cekirdekli calisma zamani yeter.
# Drive'da Makale/ klasorunde olmali: nadir_kod.zip ve p6_girdi.npz (bilgisayarda data/periyodiklik/colab/).
# Her muayene bitince Makale/p43b/<ad>.json yazilir. Baglanti koparsa hucreyi yeniden calistirin: bitenler atlanir.
import os, sys, json, time, zipfile
from concurrent.futures import ProcessPoolExecutor, as_completed

from google.colab import drive
drive.mount("/content/drive")
K = "/content/drive/MyDrive/Makale"
O = K + "/p43b"
os.makedirs(O, exist_ok=True)
zipfile.ZipFile(K + "/nadir_kod.zip").extractall("/content/nadir")
sys.path.insert(0, "/content/nadir")
os.environ["OPENBLAS_NUM_THREADS"] = "1"
os.environ["MKL_NUM_THREADS"] = "1"

ISLER = ([("P6", i) for i in range(12)] + [("P2", t) for t in range(15000, 15100)]
         + [("P1", t) for t in range(13000, 13200)] + [("P3", t) for t in range(17000, 17050)])


def calis(is_):
    import numpy as np
    import gercek.periyodiklik as g
    tur, t = is_
    if tur == "P6":
        d = np.load(K + "/p6_girdi.npz")
        k = g.muayene(d[f"D{t}"], float(d["tsamp"]), 0.02, 2.56, n_z=20, tohum=19000 + t)
        k.update({"i": t, "kor": t >= 4, "ad": str(d["adlar"][t]), "dm": float(d["dm"][k["dm_i"]]), "crab_P": g.CRAB_P,
                  "crab_harmonik": g.harmonik_mi(k["periyot_s"], g.CRAB_P, 0.005)})
    else:
        k = {"P1": g.p1_bir, "P2": g.p2_bir, "P3": g.p3_bir}[tur](t)
    k["tohum"] = t
    with open(f"{O}/{tur}_{t}.json", "w") as f:
        json.dump(k, f, default=float)
    return tur, t, k["genel_p"], k["karar"]


kalan = [i for i in ISLER if not os.path.exists(f"{O}/{i[0]}_{i[1]}.json")]
n_c = os.cpu_count()
print(f"cekirdek: {n_c} | kalan is: {len(kalan)} / {len(ISLER)} | {time.strftime('%H:%M:%S')}", flush=True)
with ProcessPoolExecutor(n_c) as ex:
    fs = [ex.submit(calis, i) for i in kalan]
    for j, f in enumerate(as_completed(fs), 1):
        tur, t, p, karar = f.result()
        print(f"{j}/{len(kalan)} {tur} {t} p={p:.3f} {karar} {time.strftime('%H:%M:%S')}", flush=True)
print("BITTI", time.strftime("%H:%M:%S"))
