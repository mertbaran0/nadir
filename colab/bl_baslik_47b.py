# NADIR - 47b A0 profili: Breakthrough Listen Voyager-1 dizisinin YALNIZ basliklarini okur (veriden ozellik hesaplamaz).
# Neden Colab: yerelde h5py'nin DLL'ini Windows Uygulama Denetimi engelliyor. Bu dosyanin TAMAMINI tek hucreye yapistirin.
# Dosyalari kaynaktan /content/bl'ye indirir, SHA-256'yi bilgisayardaki listeyle karsilastirir, basliklari yazdirir.
import hashlib, os, subprocess, sys, urllib.request
subprocess.run([sys.executable, "-m", "pip", "install", "-q", "hdf5plugin"], check=True)
import h5py, hdf5plugin

TABAN = "http://blpd14.ssl.berkeley.edu/voyager_2020/single_coarse_channel/"
SHA = {
 "single_coarse_guppi_59046_80036_DIAG_VOYAGER-1_0011.rawspec.0000.h5": "a4f9d9da015b4d45054ef91a1d95dc27138e495d887f595970c13828a76c9412",
 "single_coarse_guppi_59046_80354_DIAG_VOYAGER-1_0012.rawspec.0000.h5": "1856693bca2b180646cb44dbe4ddb9df9863445ac1d1ea1a36b64655e932861a",
 "single_coarse_guppi_59046_80672_DIAG_VOYAGER-1_0013.rawspec.0000.h5": "43497e7bedcf9fcea5cccf58136065915a767e5528599b63efce4aadd43edaa7",
 "single_coarse_guppi_59046_80989_DIAG_VOYAGER-1_0014.rawspec.0000.h5": "ac48b0e9f74ad32781efddb19c05c49135a92aebdfdb15ba200268808fa6b0cd",
 "single_coarse_guppi_59046_81310_DIAG_VOYAGER-1_0015.rawspec.0000.h5": "e8c009f829a117d875e179a49e36b19e540e50f4a803bee4d68638b0f98dd469",
 "single_coarse_guppi_59046_81628_DIAG_VOYAGER-1_0016.rawspec.0000.h5": "361039b1a7d036c93cc6b3532ea3b45914d7666916fb55463bedaca8f6a85031",
}
os.makedirs("/content/bl", exist_ok=True)
ALAN = ("source_name", "src_raj", "src_dej", "tstart", "tsamp", "fch1", "foff", "nchans", "nifs", "nbits", "az_start", "za_start")
for f, h in SHA.items():
    yol = "/content/bl/" + f
    if not os.path.exists(yol):
        urllib.request.urlretrieve(TABAN + f, yol)
    ok = hashlib.sha256(open(yol, "rb").read()).hexdigest() == h
    with h5py.File(yol, "r") as g:
        d = g["data"]
        a = {k: (v.decode() if isinstance(v, bytes) else v) for k, v in d.attrs.items()}
        print(f[26:42], "SHA", "TAMAM" if ok else "UYUSMADI", d.shape, d.dtype, list(d._filters),
              {k: a.get(k) for k in ALAN}, flush=True)
print("BITTI")
