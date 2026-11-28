# NADIR - 73. dal (on kayit docs/superpowers/specs/2026-11-28-bl-cband-onkayit*.md): GBT 4-8 GHz Breakthrough Listen FRB 121102
# verisinde motorun kor aktarimi. ON KAYIT GITHUB'A YUKLENMEDEN CALISTIRMAYIN.
# Bu dosyanin TAMAMINI tek bir Colab hucresine yapistirin. Calisma zamani: yuksek RAM'li CPU ya da L4 (GPU gerekmez).
# Drive'da Makale/nadir-1.0.1.zip (SON paket). Her tarama: indir (kaldigi yerden) -> boyut ve baslik denetimi -> indirge ->
# ham dosyayi sil -> ileri + 12 dunya tara -> Drive'a yaz. Kaldigi yerden devam eder (Makale/bl73/bitti).
# Burst listesi (Zhang ve ark. 2018) BU BETIKTE INDIRILMEZ: kor degerlendirme yerelde, esikler dondurulduktan sonra.

SURUM = "BL73-1"
import os as _os
for _d in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    _os.environ[_d] = "1"
print("BETIK SURUMU:", SURUM, flush=True)

import os, sys, zipfile, subprocess, json, shutil, time
import numpy as np
from google.colab import drive
drive.mount("/content/drive")
DRIVE = "/content/drive/MyDrive/Makale"
CIKTI = f"{DRIVE}/bl73"
os.makedirs(f"{CIKTI}/bitti", exist_ok=True)
KOD = "/content/kod73"
if not os.path.isdir(f"{KOD}/nadir-1.0.1"):
    with zipfile.ZipFile(f"{DRIVE}/nadir-1.0.1.zip") as z:
        z.extractall(KOD)
R = f"{KOD}/nadir-1.0.1"
assert os.path.isfile(f"{R}/gercek/bl_cband.py"), "Drive'daki nadir-1.0.1.zip ESKI: yeni paketi yukleyin"
sys.path.insert(0, R)
os.environ["PYTHONPATH"] = R
from gercek.bl_cband import TARAMALAR, ESIK_DUNYA, DENETIM_DUNYA, adres, indirge, tara_is
from moduller.rf.okuyucu import baslik_oku

GECICI = "/content/bl"
os.makedirs(GECICI, exist_ok=True)
DUNYALAR = [-1] + list(ESIK_DUNYA) + list(DENETIM_DUNYA)
import multiprocessing as mp
HAVUZ = mp.get_context("spawn").Pool(max(1, min(len(DUNYALAR), (os.cpu_count() or 2) - 1)))
print("islemci:", os.cpu_count(), "| bos disk GB:", round(shutil.disk_usage("/content").free / 1e9), flush=True)


def uzak_boyut(url):
    r = subprocess.run(["curl", "-sI", url], capture_output=True, text=True).stdout
    for s in r.splitlines():
        if s.lower().startswith("content-length:"):
            return int(s.split(":")[1])
    return None


def indir(url, yol):
    beklenen = uzak_boyut(url)
    assert beklenen, f"boyut okunamadi: {url}"
    for _ in range(5):
        subprocess.run(["wget", "-q", "-c", "--tries=10", "--timeout=60", "-O", yol, url])
        if os.path.isfile(yol) and os.path.getsize(yol) == beklenen:
            return beklenen
    raise RuntimeError(f"indirme tamamlanamadi: {url}")


t0 = time.time()
for i, (no, kesir) in enumerate(TARAMALAR):
    isaret = f"{CIKTI}/bitti/{no}.json"
    if os.path.exists(isaret):
        print(f"[{i + 1}/{len(TARAMALAR)}] {no}: bitmis, atlandi", flush=True)
        continue
    url = adres(no, kesir)
    ham = f"{GECICI}/{no}.fil"
    ind = f"{GECICI}/ind_{no}"
    t1 = time.time()
    if not os.path.isfile(f"{ind}/veri.npy"):
        boyut = indir(url, ham)
        h, _ = baslik_oku(ham)
        print(f"[{i + 1}/{len(TARAMALAR)}] {no}: {boyut / 1e9:.1f} GB indi ({time.time() - t1:.0f} s); baslik:",
              {k: h.get(k) for k in ("nchans", "nbits", "nifs", "tsamp", "fch1", "foff", "tstart")}, flush=True)
        if h.get("nbits") != 8 or h.get("nifs", 1) != 1:
            json.dump({"atlandi": "8 bit / tek IF degil", "baslik": h}, open(isaret, "w"), default=float)
            os.remove(ham)
            print("  ATLANDI (on kayit: 8 bit tek IF degil)", flush=True)
            continue
        indirge(ham, ind)
        os.remove(ham)
        print(f"  indirgendi ({time.time() - t1:.0f} s)", flush=True)
    sonuc = HAVUZ.map(tara_is, [(ind, no, k) for k in DUNYALAR])
    os.makedirs(f"{CIKTI}/{no}", exist_ok=True)
    for r in sonuc:
        np.save(f"{CIKTI}/{no}/X_{r['dunya']}.npy", r["X"])
        json.dump(r["aday"], open(f"{CIKTI}/{no}/aday_{r['dunya']}.json", "w"), default=float)
    shutil.copyfile(f"{ind}/geo.json", f"{CIKTI}/{no}/geo.json")
    json.dump({"surum": SURUM, "sayilar": {r["dunya"]: len(r["aday"]) for r in sonuc}}, open(isaret, "w"))
    shutil.rmtree(ind, ignore_errors=True)
    print(f"  tarandi: {[len(r['aday']) for r in sonuc]} aday ({time.time() - t1:.0f} s)", flush=True)
print(f"BITTI ({(time.time() - t0) / 3600:.1f} sa): Drive Makale/bl73/")
