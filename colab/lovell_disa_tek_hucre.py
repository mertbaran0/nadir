# NADIR - 33. dal: Lovell pencerelerinin disa aktarimi Colab'da (bilgisayari yormamak icin).
# Bu dosyanin TAMAMINI tek bir Colab hucresine yapistirip calistirin. Calisma zamani: A100 GPU (GPU degil, cok sayida CPU
# cekirdegi ve bellek icin). Drive'da Makale/ klasorunde kod_paketi.zip olmali. Lovell verisi Zenodo'dan (10.5281/zenodo.3974768,
# CC-BY-4.0) dogrudan indirilir ve MD5 ile dogrulanir. Bloklar Drive'a yazilir: baglanti koparsa hucreyi yeniden calistirin,
# kaldigi yerden devam eder. Sonunda Drive'da Makale/lovell_pencere/pencere_lovell.npz olusur.

import os
for _k in ("OMP_NUM_THREADS", "MKL_NUM_THREADS", "OPENBLAS_NUM_THREADS"):   # numpy yuklenmeden ONCE
    os.environ[_k] = "2"
import sys, zipfile, hashlib, subprocess, time
from google.colab import drive
drive.mount("/content/drive")
DRIVE = "/content/drive/MyDrive/Makale"
KOD = "/content/kod"
with zipfile.ZipFile(f"{DRIVE}/kod_paketi.zip") as z:
    z.extractall(KOD)
sys.path.insert(0, KOD)
print("cekirdek sayisi:", os.cpu_count())

# 1) Lovell verisi: Zenodo'dan indir, MD5 dogrula (bir kez; Drive'a degil, gecici diske)
IND = f"{KOD}/data/lovell/indirilen"
os.makedirs(IND, exist_ok=True)
DOSYALAR = {"R1_filelist.txt": "ea305554aa39f2f4b8e73625094bb901", "R1_Lovell_files.tar": "f283a9214a305d002d76cf9c37aa3e6f"}
def _md5(yol):
    h = hashlib.md5()
    with open(yol, "rb") as f:
        for p in iter(lambda: f.read(1 << 24), b""):
            h.update(p)
    return h.hexdigest()

for ad, md5 in DOSYALAR.items():
    yol = f"{IND}/{ad}"
    for deneme in range(1, 4):   # eksik/bozuk inerse: kaldigi yerden devam (-c), tutmazsa silip bastan
        if not (os.path.isfile(yol) and _md5(yol) == md5):
            subprocess.run(["wget", "-q", "-c", "--tries=5", "-O", yol, f"https://zenodo.org/api/records/3974768/files/{ad}/content"])
        if os.path.isfile(yol) and _md5(yol) == md5:
            break
        print(ad, f"deneme {deneme}: MD5 tutmadi ({os.path.getsize(yol) if os.path.isfile(yol) else 0} bayt), bastan indiriliyor")
        if os.path.isfile(yol):
            os.remove(yol)
    assert _md5(yol) == md5, f"{ad}: 3 denemede de MD5 tutmadi"
    print(ad, "dogrulandi", os.path.getsize(yol), "bayt")

# 2) Arsivi guvenli ac (yalniz duz .fil uyeleri, sabit adlarla; projenin kendi fonksiyonu)
from gercek.lovell import guvenli_ac
ACIK = f"{KOD}/data/lovell/acik"
if not os.path.isfile(f"{ACIK}/eslesme.json"):
    print("acilan dosya:", len(guvenli_ac(f"{IND}/R1_Lovell_files.tar", ACIK)))

# 3) Cikti klasoru Drive'da (kaldigi yerden devam icin)
CIKTI_DRIVE = f"{DRIVE}/lovell_pencere"
os.makedirs(CIKTI_DRIVE, exist_ok=True)
yerel = f"{KOD}/data/lovell/pencere"
if not os.path.islink(yerel):
    os.symlink(CIKTI_DRIVE, yerel)

# 4) Disa aktarim: cekirdeklerin yarisi kadar isci, isci basina 2 is parcacigi
from gercek import pencere_lovell as PL
isci = max(2, (os.cpu_count() or 4) // 2)
t0 = time.time()
sonuc = PL.disa_aktar(isci=isci, is_parcacigi=2)
print("BITTI" if sonuc else "eksik blok var, hucreyi yeniden calistirin", sonuc, round((time.time() - t0) / 60, 1), "dk")
