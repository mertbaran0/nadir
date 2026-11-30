# NADIR - 74. dal (on kayit docs/superpowers/specs/2026-11-28-merdiven-74-onkayit.md): islem merdiveni. Her dosya ve dunya
# (ileri, d33-d44) icin dort basamak (L0 ham, L1 kanal maskesi, L2 normallestirme, L3 + Gram-SVD) 8 bit dosya -> Heimdall ->
# FETCH model a; ayrica Ft: motorun adaylari, goruntu L3 dosyasindan. ON KAYIT GITHUB'A YUKLENMEDEN CALISTIRMAYIN.
# Bu dosyanin TAMAMINI tek bir Colab hucresine yapistirin. Calisma zamani: GPU (L4 ya da T4). Drive'da Makale/nadir-1.0.1.zip (SON).
# HER DUNYA bitince Drive'a yazilir (Makale/m74/bitti); kopmada hucreyi yeniden calistirin, kaldigi yerden surer.
# Bitince: Makale/m74/s74_H.csv, s74_Ft.csv, surumler.json.

SURUM = "M74-1"
HEIMDALL_AYAR = "-dm 450 650 -detect_thresh 6 -boxcar_max 128"
MODELLER = ["a"]
BASAMAKLAR = {"L0": "ham", "L1": "maske", "L2": "norm", "L3": "norm_svd"}
import os as _os
for _d in ("NUMBA_NUM_THREADS", "OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    _os.environ[_d] = "1"
_os.environ["TF_FORCE_GPU_ALLOW_GROWTH"] = "true"
print("BETIK SURUMU:", SURUM, flush=True)

import os, sys, zipfile, hashlib, subprocess, json, glob, csv, shutil, time
from google.colab import drive
drive.mount("/content/drive")
DRIVE = "/content/drive/MyDrive/Makale"
CIKTI = f"{DRIVE}/m74"
os.makedirs(f"{CIKTI}/bitti", exist_ok=True)
KOD = "/content/kod74"
if not os.path.isdir(f"{KOD}/nadir-1.0.1"):
    with zipfile.ZipFile(f"{DRIVE}/nadir-1.0.1.zip") as z:
        z.extractall(KOD)
R = f"{KOD}/nadir-1.0.1"
assert os.path.isfile(f"{R}/gercek/merdiven_74.py"), "Drive'daki nadir-1.0.1.zip ESKI: yeni paketi yukleyin"
sys.path.insert(0, R)
os.environ["PYTHONPATH"] = R


def sh(komut, son=3000):
    print("$", komut, flush=True)
    r = subprocess.run(komut, shell=True, capture_output=True, text=True)
    if r.stdout.strip():
        print(r.stdout[-son:])
    if r.returncode:
        print("HATA", r.returncode, r.stderr[-son:])
    return r.returncode


def cikti_al(komut):
    return subprocess.run(komut, shell=True, capture_output=True, text=True).stdout.strip()


# ---------------------------------------------------------------- 1) kurulum: your, FETCH
os.environ["TF_USE_LEGACY_KERAS"] = "1"
sh("pip -q install your tf-keras 'git+https://github.com/devanshkv/fetch.git'")
sh("python -c \"import your, fetch, tensorflow as tf; print('your', your.__version__, 'tf', tf.__version__)\"")

# ---------------------------------------------------------------- 2) kurulum: Heimdall (70. dalla ayni yamalar)
HEIMDALL = shutil.which("heimdall") or ("/usr/local/bin/heimdall" if os.path.exists("/usr/local/bin/heimdall") else None)
if HEIMDALL is None:
    cc = cikti_al("nvidia-smi --query-gpu=compute_cap --format=csv,noheader").split("\n")[0].replace(".", "")
    print("GPU compute capability:", cc)
    sh("apt-get -qq update && apt-get -qq install -y autoconf automake libtool libboost-all-dev csh > /dev/null")
    sh("cd /content && rm -rf psrdada && git clone -q https://git.code.sf.net/p/psrdada/code psrdada && cd psrdada && "
       "./bootstrap && ./configure --with-cuda-dir=/usr/local/cuda --prefix=/usr/local > /dev/null && make -j8 > /dev/null && make install > /dev/null")
    import re

    def thrust_yama(kok):
        n = 0
        for d, _, fs in os.walk(kok):
            for f in fs:
                if f.endswith((".cu", ".cuh", ".h", ".hpp", ".cpp")):
                    y = os.path.join(d, f)
                    s = open(y, encoding="latin-1").read()
                    s2 = re.sub(r":\s*public\s+thrust::(unary|binary)_function<[^{;]*?>\s*(?=\{)", " ", s)
                    if "thrust::identity<" in s2:
                        s2 = re.sub(r"thrust::identity<([^>]*)>", r"hd_kimlik<\1>", s2)
                        tanim = ("\ntemplate<typename T> struct hd_kimlik { __host__ __device__ "
                                 "T operator()(const T& x) const { return x; } };\n")
                        son = list(re.finditer(r"^#include[^\n]*\n", s2, flags=re.M))
                        k = son[-1].end() if son else 0
                        s2 = s2[:k] + tanim + s2[k:]
                    if s2 != s:
                        open(y, "w", encoding="latin-1").write(s2); n += 1
        print("thrust yamasi:", kok, n, "dosya")

    sh("cd /content && rm -rf dedisp && git clone -q https://github.com/ajameson/dedisp.git")
    thrust_yama("/content/dedisp")
    sh(f"cd /content/dedisp && "
       f"sed -i 's|^CUDA_PATH.*|CUDA_PATH ?= /usr/local/cuda|; s|^GPU_ARCH.*|GPU_ARCH ?= sm_{cc}|; s|^INSTALL_DIR.*|INSTALL_DIR ?= /usr/local|' Makefile.inc && "
       f"make -j8 2>&1 | grep -iE 'error' | head -20; make install > /dev/null")
    sh("cd /content && rm -rf heimdall && git clone -q https://git.code.sf.net/p/heimdall-astro/code heimdall")
    thrust_yama("/content/heimdall")
    sh("cd /content/heimdall && ./bootstrap > /dev/null && ./configure --with-psrdada-dir=/usr/local --with-dedisp-dir=/usr/local "
       "--with-cuda-dir=/usr/local/cuda --prefix=/usr/local > /dev/null && make -j8 2>&1 | grep -iE ' error|Error [0-9]' | head -30; "
       "make install > /dev/null")
    sh("ldconfig")
    HEIMDALL = shutil.which("heimdall") or ("/usr/local/bin/heimdall" if os.path.exists("/usr/local/bin/heimdall") else None)
assert HEIMDALL, "Heimdall derlenemedi (GPU calisma zamani secili mi?)"
print("HEIMDALL:", HEIMDALL, "| islemci cekirdegi:", os.cpu_count(), flush=True)

# ---------------------------------------------------------------- 3) surumler (on kayit: kaydedilir)
from fetch.utils import get_model
MODEL = {}
for m in MODELLER:
    try:
        MODEL[m] = get_model(m)
    except Exception as hata:
        print("UYARI: FETCH model", m, "yuklenemedi:", repr(hata)[:200])
assert "a" in MODEL, "FETCH model a yuklenemedi"
import fetch
agirlik = {}
for kok_ in (os.path.dirname(fetch.__file__), os.path.expanduser("~")):           # 72. dalda bos kalmisti: ev klasoru de
    for y in glob.glob(kok_ + "/**/*.h5", recursive=True) + glob.glob(kok_ + "/**/*.keras", recursive=True):
        if "/content/" not in y:
            agirlik[y] = hashlib.sha256(open(y, "rb").read()).hexdigest()
SURUMLER = {"betik": SURUM, "heimdall_ayar": HEIMDALL_AYAR, "modeller": sorted(MODEL),
            "psrdada": cikti_al("git -C /content/psrdada rev-parse HEAD"), "dedisp": cikti_al("git -C /content/dedisp rev-parse HEAD"),
            "heimdall": cikti_al("git -C /content/heimdall rev-parse HEAD"),
            "pip": cikti_al("pip freeze | grep -iE '^(your|fetch|tensorflow|tf-keras|keras|torch)[ =@]'"),
            "fetch_agirlik_sha256": agirlik, "gpu": cikti_al("nvidia-smi --query-gpu=name,driver_version --format=csv,noheader")}
json.dump(SURUMLER, open(f"{CIKTI}/surumler.json", "w"), indent=1)
print("surumler:", {k: (v if k != "fetch_agirlik_sha256" else len(v)) for k, v in SURUMLER.items()}, flush=True)

# ---------------------------------------------------------------- 4) Lovell verisi (70. dalla ayni)
IND = f"{R}/data/lovell/indirilen"
os.makedirs(IND, exist_ok=True)
DOSYALAR = {"R1_filelist.txt": "ea305554aa39f2f4b8e73625094bb901", "R1_Lovell_files.tar": "f283a9214a305d002d76cf9c37aa3e6f"}


def md5(yol):
    h = hashlib.md5()
    with open(yol, "rb") as f:
        for p in iter(lambda: f.read(1 << 24), b""):
            h.update(p)
    return h.hexdigest()


for ad, m in DOSYALAR.items():
    yol = f"{IND}/{ad}"
    drive_kopya = f"{DRIVE}/lovell/{ad}"
    if not os.path.isfile(yol) and os.path.isfile(drive_kopya):
        shutil.copyfile(drive_kopya, yol)
        if md5(yol) != m:
            os.remove(yol)
    for _ in range(3):
        if not (os.path.isfile(yol) and md5(yol) == m):
            subprocess.run(["wget", "-q", "-c", "--tries=5", "-O", yol, f"https://zenodo.org/api/records/3974768/files/{ad}/content"])
        if os.path.isfile(yol) and md5(yol) == m:
            break
        if os.path.isfile(yol):
            os.remove(yol)
    assert md5(yol) == m, f"{ad}: MD5 tutmadi"
from gercek.lovell import guvenli_ac
ACIK = f"{R}/data/lovell/acik"
# paket eslesme.json'u icerir ama .fil dosyalarini icermez: dosyalarin kendisine bak (yarim cikarma silinip yeniden)
_es = json.load(open(f"{ACIK}/eslesme.json")) if os.path.isfile(f"{ACIK}/eslesme.json") else []
if not _es or not all(os.path.isfile(f"{ACIK}/{x['yol']}") and os.path.getsize(f"{ACIK}/{x['yol']}") == x["boyut"] for x in _es):
    for _y in glob.glob(f"{ACIK}/lovell_*.fil"):
        os.remove(_y)
    guvenli_ac(f"{IND}/R1_Lovell_files.tar", ACIK)

# ---------------------------------------------------------------- 5) yardimcilar
import numpy as np
from gercek.dunya import SIRALAR, BLOK
from gercek.standart_72 import temiz_is
DOSYA = json.load(open(f"{R}/data/standart72/dosyalar.json", encoding="utf-8"))
ADAY = list(csv.DictReader(open(f"{R}/data/standart72/adaylar.csv", encoding="utf-8")))
DUNYALAR = [-1] + list(range(33, 45))
GECICI = "/content"


def baslik(yol):
    import your
    h = your.Your(yol).your_header
    with open(yol, "rb") as f:
        b = f.read(8192)
    return {"hl": b.index(b"HEADER_END") + len("HEADER_END"), "nchans": h.nchans, "nbits": h.nbits, "tsamp": h.tsamp}


def dunya_dosyasi(kaynak, k, hedef):
    """Ham cozunurlukte dunya k (70. dalla ayni): aktif kanallar 5 bloga, blok ici ters, SIRALAR[k-1] sirasi."""
    b = baslik(kaynak)
    assert b["nbits"] == 8
    ham = np.fromfile(kaynak, dtype=np.uint8, offset=b["hl"]).reshape(-1, b["nchans"])
    aktif = np.flatnonzero(ham.std(0) > 0)
    bloklar = np.array_split(aktif, BLOK)
    p = np.arange(b["nchans"])
    p[aktif] = np.concatenate([bloklar[i][::-1] for i in SIRALAR[k - 1]])
    with open(kaynak, "rb") as f:
        bas = f.read(b["hl"])
    with open(hedef, "wb") as f:
        f.write(bas)
        ham[:, p].tofile(f)
    return hedef


def _gecikme_bins(c, dms):
    f = np.asarray(c.chan_freqs, dtype=np.float64)
    d = 4148808.0 * np.asarray(dms, dtype=np.float64)[:, None] * (1 / f[0] ** 2 - 1 / f[None, :] ** 2) / 1000
    return np.round(d / c.native_tsamp).astype("int64")


def gpu_dmt_ft(c):
    """70. dal Ek 2: your'un dmtime/dedisperse adimlarinin ayni algoritmasi, torch ile GPU'da."""
    import torch
    dev = "cuda" if torch.cuda.is_available() else "cpu"
    x = torch.as_tensor(np.asarray(c.data, dtype=np.float32), device=dev)
    nt, nf = x.shape
    t = torch.arange(nt, device=dev)[:, None]
    Dn = _gecikme_bins(c, c.dm + np.linspace(-c.dm, c.dm, 256))
    D = torch.as_tensor(np.where(np.abs(Dn) < nt, Dn, 0), device=dev)
    dmt = torch.empty((256, nt), dtype=torch.float32, device=dev)
    for k in range(256):
        dmt[k] = torch.gather(x, 0, (t - D[k][None, :]) % nt).sum(1)
    d0n = _gecikme_bins(c, [c.dm])[0]
    d0 = torch.as_tensor(np.where(np.abs(d0n) < nt, d0n, 0), device=dev)
    c.dmt = dmt.cpu().numpy().astype(np.float32)
    c.dedispersed = torch.gather(x, 0, (t - d0[None, :]) % nt).cpu().numpy().astype(np.float32)
    return c


def h5_yap(fil, t, dm, w_samp, snr, cikti, ad, yol="GPU", kaydet=True):
    from your.candidate import Candidate
    try:
        from your.utils.misc import crop
    except ImportError:
        from your.candidate import crop
    c = Candidate(fp=fil, dm=dm, tcand=t, width=int(w_samp), label=-1, snr=snr, min_samp=256, device=0)
    c.get_chunk(for_preprocessing=True)
    if yol == "GPU":
        gpu_dmt_ft(c)
    else:
        c.dmtime(target="CPU")
        c.dedisperse(target="CPU")
    tdf = 1 if c.width == 1 else c.width // 2
    c.decimate(key="dmt", axis=1, pad=True, decimate_factor=tdf, mode="median")
    c.dmt = crop(c.dmt, c.dmt.shape[1] // 2 - 128, 256, 1)
    c.decimate(key="ft", axis=0, pad=True, decimate_factor=tdf, mode="median")
    c.dedispersed = crop(c.dedispersed, c.dedispersed.shape[0] // 2 - 128, 256, 0)
    c.resize(key="ft", size=256, axis=1, anti_aliasing=True)
    if not kaydet:
        return c
    return c.save_h5(out_dir=cikti, fnout=ad + ".h5")


def esdegerlik_denetimi(kaynak, adaylar):
    assert adaylar, "esdegerlik icin aday yok"
    en = 0.0
    for i, (t, dm, w, snr) in enumerate(adaylar):
        a = h5_yap(kaynak, t, dm, w, snr, "/content", f"esd_gpu{i}", yol="GPU", kaydet=False)
        b = h5_yap(kaynak, t, dm, w, snr, "/content", f"esd_cpu{i}", yol="your", kaydet=False)
        for x, y in ((a.dedispersed, b.dedispersed), (a.dmt, b.dmt)):
            x, y = np.asarray(x, float), np.asarray(y, float)
            assert x.shape == y.shape
            en = max(en, float(np.max(np.abs(x - y)) / max(np.max(np.abs(y)), 1e-12)))
    assert en < 1e-4, f"GPU yolu your ile ayni degil ({en:.2e}); DURDU"
    print("ESDEGERLIK GECTI (temiz dosya): en buyuk goreli fark", f"{en:.2e}", flush=True)
    return en


def fetch_puanla(h5ler):
    """Her aday icin butun yuklu modellerin olasiligi: [{model: p}]."""
    from fetch.data_sequence import DataGenerator
    if not h5ler:
        return []
    g = DataGenerator(list_IDs=h5ler, labels=[0] * len(h5ler), shuffle=False, noise=False, batch_size=min(32, len(h5ler)))
    out = [{} for _ in h5ler]
    for m, model in MODEL.items():
        p = model.predict(g, verbose=0)[:, 1]
        for i in range(len(h5ler)):
            out[i][m] = float(p[i])
    return out


def heimdall_kos(fil, cikti):
    os.makedirs(cikti, exist_ok=True)
    sh(f"{HEIMDALL} -f {fil} {HEIMDALL_AYAR} -output_dir {cikti} > /dev/null 2>&1")
    out = []
    for c in glob.glob(f"{cikti}/*.cand"):
        for satir in open(c):
            s = satir.split()
            if len(s) >= 6:
                out.append({"snr": float(s[0]), "t_s": float(s[2]), "genislik": 2 ** int(s[3]), "dm": float(s[5])})
    return out


import multiprocessing as mp
HAVUZ = mp.get_context("spawn").Pool(max(1, min(13, (os.cpu_count() or 2) - 1)))   # TensorFlow'dan bagimsiz surecler


def dosya_isle(e):
    """Bir dosya: her dunya icin dort basamak (Heimdall + FETCH a) ve Ft (motor adaylari, L3 goruntusu). Dunya basina Drive'a."""
    kaynak = f"{ACIK}/{e['yol']}"
    tsamp = baslik(kaynak)["tsamp"]
    kalan = [k for k in DUNYALAR if not os.path.exists(f"{CIKTI}/bitti/{e['yol']}_{k}.json")]
    for k in kalan:
        t_bas = time.time()
        isaret = f"{CIKTI}/bitti/{e['yol']}_{k}.json"
        yollar = {b: f"{GECICI}/m74_{e['yol']}_{k}_{b}.fil" for b in BASAMAKLAR}
        HAVUZ.map(temiz_is, [(kaynak, k, yollar[b], BASAMAKLAR[b]) for b in BASAMAKLAR])
        is_dir = f"{GECICI}/is74_{e['yol']}_{k}"
        shutil.rmtree(is_dir, ignore_errors=True); os.makedirs(is_dir)
        H = []
        for b in BASAMAKLAR:
            hc = heimdall_kos(yollar[b], f"{is_dir}/heimdall_{b}")
            h5b = [h5_yap(yollar[b], c["t_s"], c["dm"], c["genislik"], c["snr"], is_dir, f"{b}_{i}") for i, c in enumerate(hc)]
            H += [{"basamak": b, "dosya": e["ad"], "dunya": k, "t_s": c["t_s"], "dm": c["dm"], "snr": c["snr"],
                   "genislik": c["genislik"], **p} for c, p in zip(hc, fetch_puanla(h5b))]
            for y in glob.glob(f"{is_dir}/{b}_*.h5"):
                os.remove(y)
        sec = [r for r in ADAY if r["dosya"] == e["ad"] and int(r["dunya"]) == k]
        h5 = [h5_yap(yollar["L3"], float(r["t_s"]), float(r["dm"]), max(1, 2 ** round(np.log2(max(float(r["w_s"]) / tsamp, 1)))),
                     float(r["snr"]), is_dir, f"ft{r['idx']}") for r in sec]
        Ft = [{"idx": r["idx"], **p} for r, p in zip(sec, fetch_puanla(h5))]
        json.dump({"H": H, "Ft": Ft, "ayar": HEIMDALL_AYAR, "surum": SURUM}, open(isaret + ".yarim", "w"))
        os.replace(isaret + ".yarim", isaret)
        shutil.rmtree(is_dir, ignore_errors=True)
        for y in yollar.values():
            os.remove(y)
        say = {b: sum(1 for h in H if h["basamak"] == b) for b in BASAMAKLAR}
        print(f"  {e['ad']} dunya {k}: Heimdall {say}, Ft {len(Ft)} ({time.time() - t_bas:.0f} s)", flush=True)


# ---------------------------------------------------------------- 6) esdegerlik (temiz dosyada) ve kosu
hc0 = []
for e0 in [x for x in DOSYA if x["grup"] == "on"] + [x for x in DOSYA if x["grup"] != "on"]:   # aday bulunan ilk dosya
    k0 = temiz_is((f"{ACIK}/{e0['yol']}", -1, f"{GECICI}/esd_temiz_{e0['yol']}", "norm_svd"))
    hc0 = sorted(heimdall_kos(k0, f"{GECICI}/esd_heimdall_{e0['yol']}"), key=lambda c: c["genislik"])[:3]
    if hc0:
        break
print("esdegerlik dosyasi:", e0["ad"], "| aday:", len(hc0), flush=True)
SURUMLER["esdegerlik"] = esdegerlik_denetimi(k0, [(c["t_s"], c["dm"], c["genislik"], c["snr"]) for c in hc0])
json.dump(SURUMLER, open(f"{CIKTI}/surumler.json", "w"), indent=1)
t0 = time.time()
for i, e in enumerate(DOSYA):
    print(f"[{i + 1}/{len(DOSYA)}] {e['ad']} ({e['grup']})", flush=True)
    dosya_isle(e)
H, Ft = [], []
for y in sorted(glob.glob(f"{CIKTI}/bitti/*.json")):
    d = json.load(open(y))
    H += d["H"]; Ft += d["Ft"]
with open(f"{CIKTI}/s74_H.csv", "w", newline="") as f:
    w = csv.DictWriter(f, ["basamak", "dosya", "dunya", "t_s", "dm", "snr", "genislik"] + sorted(MODEL)); w.writeheader(); w.writerows(H)
with open(f"{CIKTI}/s74_Ft.csv", "w", newline="") as f:
    w = csv.DictWriter(f, ["idx"] + sorted(MODEL)); w.writeheader(); w.writerows(Ft)
print(f"BITTI ({(time.time() - t0) / 60:.0f} dk): Makale/m74/s74_H.csv, s74_Ft.csv, surumler.json")
