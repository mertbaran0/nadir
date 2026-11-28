# NADIR - 73. dal (on kayit docs/superpowers/specs/2026-11-28-bl-cband-onkayit.md): GBT 4-8 GHz Breakthrough Listen FRB 121102
# verisinde motorun kor aktarimi; Makale 1 icin YALNIZ ILK IKI TARAMA (0011, 0012). ON KAYIT GITHUB'A YUKLENMEDEN CALISTIRMAYIN.
# Bu dosyanin TAMAMINI tek bir Colab hucresine yapistirin. Calisma zamani: yuksek RAM'li CPU ya da L4 (GPU gerekmez).
# Drive'da Makale/nadir-1.0.1.zip (SON paket). Her tarama: indir -> ham dosyayi Drive'a kopyala (Makale/bl73_ham; bir daha
# indirilmez) -> baslik denetimi -> indirge (Makale/bl73_ind) -> ileri + 12 dunya tara; HER ADIM ve HER DUNYA bitince Drive'a
# yazilir. Kopma ya da kapanmada hucreyi yeniden calistirin: bitmis adimlar atlanir.
# Burst listesi (Zhang ve ark. 2018) BU BETIKTE INDIRILMEZ: kor degerlendirme yerelde, esikler dondurulduktan sonra.

SURUM = "BL73-2"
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
from gercek.bl_cband import KOR_TARAMALAR as TARAMALAR, ESIK_DUNYA, DENETIM_DUNYA, adres, indirge, tara_is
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
    bos = shutil.disk_usage("/content").free
    if not os.path.exists(yol):
        assert bos > beklenen + 15e9, f"Colab diski yetmez: bos {bos / 1e9:.0f} GB, dosya {beklenen / 1e9:.0f} GB"
    for _ in range(5):
        subprocess.run(["wget", "-q", "-c", "--tries=10", "--timeout=60", "-O", yol, url])
        if os.path.isfile(yol) and os.path.getsize(yol) == beklenen:
            return beklenen
    raise RuntimeError(f"indirme tamamlanamadi: {url}")


HAM_DRIVE = f"{DRIVE}/bl73_ham"          # ham dosyalar Drive'da saklanir: bir daha indirilmez (2 x ~76 GB)
IND_DRIVE = f"{DRIVE}/bl73_ind"          # indirgenmis diziler Drive'da (dosya basina birkac GB)
os.makedirs(HAM_DRIVE, exist_ok=True)
os.makedirs(IND_DRIVE, exist_ok=True)


def kopyala(a, b):
    """Yarim kopya kalmasin: once .yarim, sonra yeniden adlandir."""
    shutil.copyfile(a, b + ".yarim")
    os.replace(b + ".yarim", b)


t0 = time.time()
for i, (no, kesir) in enumerate(TARAMALAR):
    isaret = f"{CIKTI}/bitti/{no}.json"
    if os.path.exists(isaret):
        print(f"[{i + 1}/{len(TARAMALAR)}] {no}: bitmis, atlandi", flush=True)
        continue
    url = adres(no, kesir)
    ham_d = f"{HAM_DRIVE}/{no}.fil"
    ham = f"{GECICI}/{no}.fil"
    ind_d = f"{IND_DRIVE}/{no}"
    ind = f"{GECICI}/ind_{no}"
    t1 = time.time()
    # 1) indirgenmis dizi: Drive'da varsa yerel diske kopyala
    if os.path.isfile(f"{ind_d}/veri.npy") and os.path.isfile(f"{ind_d}/geo.json") and not os.path.isfile(f"{ind}/veri.npy"):
        os.makedirs(ind, exist_ok=True)
        kopyala(f"{ind_d}/geo.json", f"{ind}/geo.json")
        kopyala(f"{ind_d}/veri.npy", f"{ind}/veri.npy")
        print(f"[{i + 1}/{len(TARAMALAR)}] {no}: indirgenmis dizi Drive'dan alindi", flush=True)
    if not os.path.isfile(f"{ind}/veri.npy"):
        # 2) ham dosya: Drive'da tam boyutta varsa oradan oku; yoksa indir ve Drive'a kopyala
        beklenen = uzak_boyut(url)
        assert beklenen, f"boyut okunamadi: {url}"
        if os.path.isfile(ham_d) and os.path.getsize(ham_d) == beklenen:
            kaynak = ham_d
            print(f"[{i + 1}/{len(TARAMALAR)}] {no}: ham dosya Drive'da, indirilmedi", flush=True)
        else:
            indir(url, ham)
            print(f"[{i + 1}/{len(TARAMALAR)}] {no}: {beklenen / 1e9:.1f} GB indi ({time.time() - t1:.0f} s); Drive'a kopyalaniyor",
                  flush=True)
            kopyala(ham, ham_d)
            kaynak = ham
        h, _ = baslik_oku(kaynak)
        print("  baslik:", {k: h.get(k) for k in ("nchans", "nbits", "nifs", "tsamp", "fch1", "foff", "tstart")}, flush=True)
        if h.get("nbits") != 8 or h.get("nifs", 1) != 1:
            json.dump({"atlandi": "8 bit / tek IF degil", "baslik": h}, open(isaret, "w"), default=float)
            print("  ATLANDI (on kayit: 8 bit tek IF degil)", flush=True)
            continue
        indirge(kaynak, ind)
        if os.path.exists(ham):
            os.remove(ham)                   # yerel kopya silinir; Drive'daki ham dosya kalir
        os.makedirs(ind_d, exist_ok=True)
        kopyala(f"{ind}/geo.json", f"{ind_d}/geo.json")
        kopyala(f"{ind}/veri.npy", f"{ind_d}/veri.npy")
        print(f"  indirgendi ve Drive'a yazildi ({time.time() - t1:.0f} s)", flush=True)
    # 3) dunyalar: her biri bitince hemen Drive'a; yazilmis olanlar atlanir
    os.makedirs(f"{CIKTI}/{no}", exist_ok=True)
    kopyala(f"{ind}/geo.json", f"{CIKTI}/{no}/geo.json")
    kalan = [k for k in DUNYALAR if not os.path.exists(f"{CIKTI}/{no}/aday_{k}.json")]
    print(f"  tarama: {len(DUNYALAR) - len(kalan)} dunya hazir, {len(kalan)} kalan", flush=True)
    for r in HAVUZ.imap_unordered(tara_is, [(ind, no, k) for k in kalan]):
        np.save(f"{CIKTI}/{no}/X_{r['dunya']}.npy", r["X"])
        json.dump(r["aday"], open(f"{CIKTI}/{no}/aday_{r['dunya']}.json.yarim", "w"), default=float)
        os.replace(f"{CIKTI}/{no}/aday_{r['dunya']}.json.yarim", f"{CIKTI}/{no}/aday_{r['dunya']}.json")
        print(f"    dunya {r['dunya']}: {len(r['aday'])} aday ({time.time() - t1:.0f} s)", flush=True)
    sayilar = {k: len(json.load(open(f"{CIKTI}/{no}/aday_{k}.json"))) for k in DUNYALAR}
    json.dump({"surum": SURUM, "sayilar": sayilar}, open(isaret, "w"))
    shutil.rmtree(ind, ignore_errors=True)
    print(f"  {no} bitti ({time.time() - t1:.0f} s)", flush=True)
print(f"BITTI ({(time.time() - t0) / 3600:.1f} sa): Drive Makale/bl73/ (ham dosyalar Makale/bl73_ham/ icinde kalir)")
