# NADIR - 70. dal (F4, on kayit docs/superpowers/specs/2026-11-26-standart-araclar-f4-onkayit.md): standart araclar
# (FETCH, Heimdall + FETCH) Lovell'de, motorla ayni sifir dunyalarda. Bu dosyanin TAMAMINI tek bir Colab hucresine yapistirin.
# Calisma zamani: GPU (T4 yeter). Drive'da Makale/ klasorunde nadir-1.0.1.zip (son paket) olmali.
# ASAMA = "deneme": kurulum + on olcum grubundan TEK dosya (sinama dosyalarina dokunmaz); ciktiyi yazara gonderin.
# ASAMA = "tam": butun dosyalar; Drive'a Makale/f4/f4a.csv ve (Heimdall derlenirse) Makale/f4/f4b.csv yazilir.
# Kaldigi yerden devam eder (dosya x dunya basina isaret). Lovell verisi Zenodo'dan (10.5281/zenodo.3974768) iner, MD5 dogrulanir.

ASAMA = "tam"
SURUM = "F4-15 (esdegerlik kayit oncesi dizilerle)"
HEIMDALL_AYAR = "-dm 450 650 -detect_thresh 6 -boxcar_max 512"
import os as _os
for _d in ("NUMBA_NUM_THREADS", "OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    _os.environ[_d] = "1"     # 12 isci x 12 is parcacigi = asiri yuklenme; her isci tek is parcacigi
_os.environ["TF_FORCE_GPU_ALLOW_GROWTH"] = "true"   # TensorFlow GPU bellegini bastan kapmasin (torch on isleme de GPU'da)
print("BETIK SURUMU:", SURUM, flush=True)

import os, sys, zipfile, hashlib, subprocess, json, glob, csv, shutil, traceback, time
from google.colab import drive
drive.mount("/content/drive")
DRIVE = "/content/drive/MyDrive/Makale"
CIKTI = f"{DRIVE}/f4"
os.makedirs(f"{CIKTI}/bitti", exist_ok=True)
KOD = "/content/kod"
if not os.path.isdir(f"{KOD}/nadir-1.0.1"):
    with zipfile.ZipFile(f"{DRIVE}/nadir-1.0.1.zip") as z:
        z.extractall(KOD)
R = f"{KOD}/nadir-1.0.1"
sys.path.insert(0, R)


def sh(komut, son=3000):
    print("$", komut, flush=True)
    r = subprocess.run(komut, shell=True, capture_output=True, text=True)
    if r.stdout.strip():
        print(r.stdout[-son:])
    if r.returncode:
        print("HATA", r.returncode, r.stderr[-son:])
    return r.returncode


# ---------------------------------------------------------------- 1) kurulum: your, FETCH
os.environ["TF_USE_LEGACY_KERAS"] = "1"
sh("pip -q install your tf-keras 'git+https://github.com/devanshkv/fetch.git'")
sh("python -c \"import your, fetch, tensorflow as tf; print('your', your.__version__, 'tf', tf.__version__)\"")

# ---------------------------------------------------------------- 2) kurulum: Heimdall (psrdada + dedisp + heimdall)
HEIMDALL = shutil.which("heimdall") or ("/usr/local/bin/heimdall" if os.path.exists("/usr/local/bin/heimdall") else None)
if HEIMDALL is None:
    cc = subprocess.run("nvidia-smi --query-gpu=compute_cap --format=csv,noheader", shell=True, capture_output=True,
                        text=True).stdout.strip().split("\n")[0].replace(".", "")
    print("GPU compute capability:", cc)
    sh("apt-get -qq update && apt-get -qq install -y autoconf automake libtool libboost-all-dev csh > /dev/null")
    sh("cd /content && rm -rf psrdada && git clone -q https://git.code.sf.net/p/psrdada/code psrdada && cd psrdada && "
       "./bootstrap && ./configure --with-cuda-dir=/usr/local/cuda --prefix=/usr/local > /dev/null && make -j8 > /dev/null && make install > /dev/null")
    import re

    def thrust_yama(kok):
        """CUDA 12+ Thrust'ta kaldirilan unary_function/binary_function kalitimini siler (yalniz typedef saglarlardi)."""
        n = 0
        for d, _, fs in os.walk(kok):
            for f in fs:
                if f.endswith((".cu", ".cuh", ".h", ".hpp", ".cpp")):
                    y = os.path.join(d, f)
                    s = open(y, encoding="latin-1").read()
                    s2 = re.sub(r":\s*public\s+thrust::(unary|binary)_function<[^{;]*?>\s*(?=\{)", " ", s)
                    if "thrust::identity<" in s2:          # CUDA 12+: thrust::identity da kaldirildi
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
       f"make -j8 2>&1 | grep -iE 'error' | head -20; make install > /dev/null; ls -l /usr/local/include/dedisp.h /usr/local/lib/libdedisp*")
    sh("cd /content && rm -rf heimdall && git clone -q https://git.code.sf.net/p/heimdall-astro/code heimdall")
    thrust_yama("/content/heimdall")
    sh("cd /content/heimdall && ./bootstrap > /dev/null && ./configure --with-psrdada-dir=/usr/local --with-dedisp-dir=/usr/local "
       "--with-cuda-dir=/usr/local/cuda --prefix=/usr/local > /dev/null && make -j8 2>&1 | grep -iE ' error|Error [0-9]' | head -30; "
       "make install > /dev/null")
    sh("ldconfig")
    HEIMDALL = shutil.which("heimdall") or ("/usr/local/bin/heimdall" if os.path.exists("/usr/local/bin/heimdall") else None)
print("HEIMDALL:", HEIMDALL, "| islemci cekirdegi:", os.cpu_count())
if not HEIMDALL:
    print("UYARI: Heimdall yok (GPU calisma zamani mi? TPU/CPU'da Heimdall calismaz). F4b yapilmaz; F4a surer.")

# ---------------------------------------------------------------- 3) Lovell verisi (Zenodo, MD5) ve guvenli acma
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
    drive_kopya = f"{DRIVE}/lovell/{ad}"           # kullanicinin Drive'a yukledigi kopya (varsa Zenodo'ya gidilmez)
    if not os.path.isfile(yol) and os.path.isfile(drive_kopya):
        print("Drive'dan kopyalaniyor:", ad, flush=True)
        shutil.copyfile(drive_kopya, yol)
        if md5(yol) != m:
            print("Drive kopyasinin MD5'i tutmadi; Zenodo'dan indirilecek")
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
if not os.path.isfile(f"{ACIK}/eslesme.json"):
    guvenli_ac(f"{IND}/R1_Lovell_files.tar", ACIK)

# ---------------------------------------------------------------- 4) yardimcilar
import numpy as np
from gercek.dunya import SIRALAR, BLOK
DOSYA = json.load(open(f"{R}/data/f4/dosyalar.json", encoding="utf-8"))
ADAY = list(csv.DictReader(open(f"{R}/data/f4/adaylar.csv", encoding="utf-8")))


def baslik(yol):
    import your
    y = your.Your(yol)
    h = y.your_header
    with open(yol, "rb") as f:
        b = f.read(8192)
    return {"hl": b.index(b"HEADER_END") + len("HEADER_END"), "nchans": h.nchans, "nbits": h.nbits, "tsamp": h.tsamp}


def dunya_dosyasi(kaynak, k, hedef):
    """Ham cozunurlukte dunya k: aktif kanallar (varyansi sifir olmayan) 5 bloga, blok ici ters, SIRALAR[k-1] sirasi."""
    b = baslik(kaynak)
    assert b["nbits"] == 8, "yalniz 8 bit"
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
    """your Candidate.dedispersets / dedisperse ile ayni gecikme: 4148808 * dm * (1/f0^2 - 1/f^2) / 1000, yuvarlanir."""
    f = np.asarray(c.chan_freqs, dtype=np.float64)
    d = 4148808.0 * np.asarray(dms, dtype=np.float64)[:, None] * (1 / f[0] ** 2 - 1 / f[None, :] ** 2) / 1000
    return np.round(d / c.native_tsamp).astype("int64")


def gpu_dmt_ft(c):
    """your'un CPU dmtime (dm +- dm, 256 adim) ve dedisperse adimlarinin AYNI algoritmasi, torch ile GPU'da.
    your: kanal ii icin concatenate([x[-d:], x[:-d]]) = np.roll(x, d); toplam kanallar uzerinden."""
    import torch
    dev = "cuda" if torch.cuda.is_available() else "cpu"
    x = torch.as_tensor(np.asarray(c.data, dtype=np.float32), device=dev)          # (nt, nf)
    nt, nf = x.shape
    t = torch.arange(nt, device=dev)[:, None]
    dm_list = c.dm + np.linspace(-c.dm, c.dm, 256)
    Dn = _gecikme_bins(c, dm_list)
    Dn = np.where(np.abs(Dn) < nt, Dn, 0)          # your: |d| >= nt ise concatenate kanali KAYDIRMAZ (yerel olarak dogrulandi)
    D = torch.as_tensor(Dn, device=dev)                                           # (256, nf)
    dmt = torch.empty((256, nt), dtype=torch.float32, device=dev)
    for k in range(256):
        idx = (t - D[k][None, :]) % nt                                             # roll(x, d): y[t] = x[t - d]
        dmt[k] = torch.gather(x, 0, idx).sum(1)
    d0n = _gecikme_bins(c, [c.dm])[0]
    d0 = torch.as_tensor(np.where(np.abs(d0n) < nt, d0n, 0), device=dev)
    ft = torch.gather(x, 0, (t - d0[None, :]) % nt)
    c.dmt = dmt.cpu().numpy().astype(np.float32)
    c.dedispersed = ft.cpu().numpy().astype(np.float32)
    return c


def h5_yap(fil, t, dm, w_samp, snr, cikti, ad, yol="GPU", kaydet=True):
    """your_candmaker'in aday isleme adimlari: get_chunk, dmtime, dedisperse, decimate, crop, resize -> h5.
    yol="GPU": dmtime/dedisperse ayni algoritma torch ile (on kayit Ek 2); yol="your": kutuphanenin kendi CPU yolu."""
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
    """GPU yolu ile your'un CPU yolu ayni girdiyi uretmeli (on kayit Ek 2). Kucuk genislikli adaylarda karsilastirir."""
    assert adaylar, "esdegerlik icin aday yok (Heimdall bu dosyada aday bulmadi)"
    en = 0.0
    for i, (t, dm, w, snr) in enumerate(adaylar):
        a = h5_yap(kaynak, t, dm, w, snr, "/content", f"esd_gpu{i}", yol="GPU", kaydet=False)
        b = h5_yap(kaynak, t, dm, w, snr, "/content", f"esd_cpu{i}", yol="your", kaydet=False)
        for k, x, y in (("frekans-zaman", a.dedispersed, b.dedispersed), ("DM-zaman", a.dmt, b.dmt)):
            x, y = np.asarray(x, float), np.asarray(y, float)
            assert x.shape == y.shape, f"{k}: boyut farkli {x.shape} {y.shape}"
            g = float(np.max(np.abs(x - y)) / max(np.max(np.abs(y)), 1e-12))
            en = max(en, g)
            print(f"  esdegerlik aday {i} {k}: en buyuk goreli fark {g:.2e}", flush=True)
    assert en < 1e-4, f"GPU yolu your ile ayni degil (goreli fark {en:.2e}); DURULDU"
    print("ESDEGERLIK GECTI: en buyuk goreli fark", f"{en:.2e}", flush=True)


MODEL = None
HEDEF = "GPU (torch)"
CEKIRDEK = 1        # GPU yolu tek surecte; havuz gerekmez
HAVUZ = None


def _h5_is(arg):
    return h5_yap(*arg)


def paralel_h5(argler):
    """Aday resimlerini butun islemci cekirdeklerinde paralel hazirlar (fork; sonuc sirasi korunur)."""
    global HAVUZ
    if not argler:
        return []
    if CEKIRDEK <= 1:
        return [h5_yap(*a) for a in argler]
    if HAVUZ is None:                 # havuz BIR KEZ kurulur: isciler numba derlemesini yalniz ilk adayda yapar
        import multiprocessing as mp
        HAVUZ = mp.get_context("fork").Pool(CEKIRDEK)
    return HAVUZ.map(_h5_is, argler, chunksize=1)


def fetch_puanla(h5ler):
    global MODEL
    from fetch.data_sequence import DataGenerator
    from fetch.utils import get_model
    if MODEL is None:
        MODEL = get_model("a")
    if not h5ler:
        return []
    g = DataGenerator(list_IDs=h5ler, labels=[0] * len(h5ler), shuffle=False, noise=False, batch_size=min(32, len(h5ler)))
    p = MODEL.predict(g, verbose=0)[:, 1]
    return [float(x) for x in p[:len(h5ler)]]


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


def dosya_isle(e, dunyalar, adaylar_filtre=None):
    """Bir dosya: ileri (-1) ve dunyalar; F4a (motor adaylari) ve F4b (Heimdall) satirlari."""
    kaynak = f"{ACIK}/{e['yol']}"
    tsamp = baslik(kaynak)["tsamp"]
    a_satir, b_satir = [], []
    for k in dunyalar:
        isaret = f"{CIKTI}/bitti/{e['yol']}_{k}.json"
        if os.path.exists(isaret):
            d = json.load(open(isaret))
            if (d.get("heimdall", False) and d.get("ayar") == HEIMDALL_AYAR) or not HEIMDALL:   # ayni ayarla bittiyse
                a_satir += d["a"]; b_satir += d["b"]
                continue
        t_bas = time.time()
        fil = kaynak if k == -1 else dunya_dosyasi(kaynak, k, f"/content/dunya_{k}.fil")
        is_dir = f"/content/is_{e['yol']}_{k}"
        shutil.rmtree(is_dir, ignore_errors=True); os.makedirs(is_dir)
        sec = [r for r in ADAY if r["dosya"] == e["ad"] and int(r["dunya"]) == k and (adaylar_filtre is None or adaylar_filtre(r))]
        h5 = paralel_h5([(fil, float(r["t_s"]), float(r["dm"]), max(1, 2 ** round(np.log2(max(float(r["w_s"]) / tsamp, 1)))),
                          float(r["snr"]), is_dir, f"a{r['idx']}") for r in sec])
        a = [{"idx": int(r["idx"]), "prob": p} for r, p in zip(sec, fetch_puanla(h5))]
        b = []
        if HEIMDALL:
            t1 = time.time()
            hc = heimdall_kos(fil, f"{is_dir}/heimdall")
            t2 = time.time()
            h5b = paralel_h5([(fil, c["t_s"], c["dm"], c["genislik"], c["snr"], is_dir, f"b{i}") for i, c in enumerate(hc)])
            b = [{"dosya": e["ad"], "dunya": k, "t_s": c["t_s"], "dm": c["dm"], "snr": c["snr"], "genislik": c["genislik"],
                  "prob": p} for c, p in zip(hc, fetch_puanla(h5b))]
        json.dump({"a": a, "b": b, "heimdall": bool(HEIMDALL), "ayar": HEIMDALL_AYAR}, open(isaret, "w"))
        a_satir += a; b_satir += b
        shutil.rmtree(is_dir, ignore_errors=True)
        if k != -1:
            os.remove(fil)
        sure = f"heimdall {t2 - t1:.0f} s, resim+FETCH {time.time() - t2:.0f} s" if HEIMDALL else ""
        print(f"  {e['ad']} dunya {k}: F4a {len(a)} aday, Heimdall {len(b)} aday ({time.time() - t_bas:.0f} s; {sure})",
              flush=True)
    return a_satir, b_satir


DUNYALAR = [-1] + list(range(9, 17)) + [21, 22, 23, 24]
paralel_h5([])
if CEKIRDEK > 1 and HAVUZ is None:
    import multiprocessing as _mp
    HAVUZ = _mp.get_context("fork").Pool(CEKIRDEK)   # TensorFlow yuklenmeden once
if ASAMA in ("tam", "deneme"):
    e0 = [x for x in DOSYA if x["grup"] == "on"][0]
    k0 = f"{ACIK}/{e0['yol']}"
    hc0 = sorted(heimdall_kos(k0, "/content/esd_heimdall"), key=lambda c: c["genislik"])[:3]
    esdegerlik_denetimi(k0, [(c["t_s"], c["dm"], c["genislik"], c["snr"]) for c in hc0])
if ASAMA == "profil":
    import cProfile, pstats, io
    e = [x for x in DOSYA if x["grup"] == "on"][0]
    kaynak = f"{ACIK}/{e['yol']}"
    hc = heimdall_kos(kaynak, "/content/profil_heimdall")[:2]
    print("profil adaylari:", hc)
    for i, c in enumerate(hc):
        pr = cProfile.Profile()
        t0 = time.time()
        pr.enable()
        h5_yap(kaynak, c["t_s"], c["dm"], c["genislik"], c["snr"], "/content", f"profil{i}")
        pr.disable()
        print(f"--- aday {i}: {time.time() - t0:.1f} s (tek surec)")
        out = io.StringIO()
        pstats.Stats(pr, stream=out).sort_stats("cumulative").print_stats(18)
        print(out.getvalue()[-4000:])
    import your
    y = your.Your(kaynak)
    print("nchans", y.your_header.nchans, "tsamp", y.your_header.tsamp, "nspectra", y.your_header.nspectra)
elif ASAMA == "deneme":
    e = [x for x in DOSYA if x["grup"] == "on"][0]
    print("DENEME dosyasi (on olcum grubu):", e["ad"])
    try:
        a, b = dosya_isle(e, [-1, 9])
        print("F4a ornek:", a[:5]); print("F4b ornek:", b[:5])
        print("DENEME BITTI: ciktiyi yazara gonderin; sorun yoksa ASAMA = 'tam' yapip yeniden calistirin.")
    except Exception:
        traceback.print_exc()
else:
    A, B = [], []
    t0 = time.time()
    for i, e in enumerate(DOSYA):
        print(f"[{i + 1}/{len(DOSYA)}] {e['ad']} ({e['grup']})", flush=True)
        a, b = dosya_isle(e, DUNYALAR)
        A += a; B += b
    with open(f"{CIKTI}/f4a.csv", "w", newline="") as f:
        w = csv.DictWriter(f, ["idx", "prob"]); w.writeheader(); w.writerows(A)
    if HEIMDALL:
        with open(f"{CIKTI}/f4b.csv", "w", newline="") as f:
            w = csv.DictWriter(f, ["dosya", "dunya", "t_s", "dm", "snr", "genislik", "prob"]); w.writeheader(); w.writerows(B)
    print(f"BITTI ({(time.time() - t0) / 60:.0f} dk): Makale/f4/f4a.csv" + (" ve f4b.csv" if HEIMDALL else " (Heimdall yok)"))
