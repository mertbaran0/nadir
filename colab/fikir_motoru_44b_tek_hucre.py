# NADIR - 44b. dal: fikir kaynaklari ve onceliklendirme (50 sifir + 7 tur x 20 ekleme bolgesi, 80 C dunyasi) Colab'da.
# Bu dosyanin TAMAMINI tek bir Colab hucresine yapistirip calistirin. GPU gerekmez; cok cekirdekli calisma zamani yeter.
# Drive'da Makale/ klasorunde olmali: nadir_kod.zip (bilgisayarda data/fikir/colab/). Her bolge bitince
# Makale/p44b/<ad>.json yazilir. Baglanti koparsa hucreyi yeniden calistirin: bitenler atlanir.
import os, sys, json, time, zipfile, shutil
from concurrent.futures import ProcessPoolExecutor, as_completed

from google.colab import drive
drive.mount("/content/drive")
K = "/content/drive/MyDrive/Makale"
O = K + "/p44b"
os.makedirs(O, exist_ok=True)
shutil.rmtree("/content/nadir", ignore_errors=True)
zipfile.ZipFile(K + "/nadir_kod.zip").extractall("/content/nadir")
sys.path.insert(0, "/content/nadir")
os.environ["OPENBLAS_NUM_THREADS"] = "1"
os.environ["MKL_NUM_THREADS"] = "1"
import gercek.fikir_motoru as fm

ISLER = fm.isler_44b()


def calis(is_):
    import gercek.fikir_motoru as fm
    ad, tur, t = is_
    r = fm.bolge_isi_44b(tur, t)
    with open(f"{O}/{ad}_{t}.json", "w") as f:
        json.dump(r, f, default=float)
    kab = [k["fikir"]["sablon"] for k in r["kapilar"] if k["kabul"]]
    return ad, t, kab


kalan = [i for i in ISLER if not os.path.exists(f"{O}/{i[0]}_{i[2]}.json")]
n_c = os.cpu_count()
print(f"cekirdek: {n_c} | kalan is: {len(kalan)} / {len(ISLER)} | {time.strftime('%H:%M:%S')}", flush=True)
with ProcessPoolExecutor(n_c) as ex:
    fs = [ex.submit(calis, i) for i in kalan]
    for j, f in enumerate(as_completed(fs), 1):
        ad, t, kab = f.result()
        print(f"{j}/{len(kalan)} {ad} {t} kabul={kab} {time.strftime('%H:%M:%S')}", flush=True)
print("BITTI", time.strftime("%H:%M:%S"))
