"""GitHub/Zenodo paketi: git'te izlenen dosyalardan iç belgeleri çıkararak dagitim/nadir-<sürüm>/ klasörü ve zip'i üretir;
büyük dosya, gizli anahtar ve kişisel yol taraması yapar; MANIFEST (sha256) yazar. Neden: kullanıcı paketi kendisi GitHub'a
yükleyip Drive üzerinden Colab'da çalıştıracak (yayın kararları 25 Kasım 2026). Bağlı: git, standart kitaplık.
Kullanım: py -I araclar/depo_paketi.py [sürüm]
"""
from __future__ import annotations

import fnmatch
import hashlib
import os
import re
import shutil
import subprocess
import sys
import zipfile

KOK = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# Pakete girmeyecekler (karar: ön kayıt ve sonuçlar girer; ham beyin fırtınası, kişisel notlar, YZ talimatları girmez)
DISLA = [
    "CLAUDE.md", ".claude/*", "awesome-claude-skills/*",
    "docs/beyin-firtinalari.md", "docs/fikirler/*", "docs/proje-tanimi.md", "docs/motor-envanteri.md",
    "docs/SABAH_OZETI*", "SABAH_OZETI*", "docs/literatur/*",
    "docs/makale/motor_taslak_*", "docs/makale/kapak_mektubu*", "docs/makale/highlights*", "docs/makale/gonderim*", "docs/makale/agy_*", "docs/makale/NADIR_*", "docs/makale/iskelet.md", "docs/makale/kesif_plani.md",
    "docs/makale/*.docx", "docs/makale/kapak_mektubu.md", "docs/makale/hakem_yaniti*.md", "docs/makale/taslak_*",
    "docs/makale/ozetler_*", "docs/superpowers/plans/*", "docs/makale/makale2_tasarim.md", "docs/superpowers/specs/*TASLAK*",   # uygulama planları: ön kayıt değil, pakette gerekmez
]
BUYUK_MB = 5.0
GIZLI = re.compile(r"(api[_-]?key|secret|token|password|passwd|hf_[A-Za-z0-9]{20,}|sk-[A-Za-z0-9]{20,})\s*[=:]\s*['\"][^'\"]{8,}",
                   re.I)
KISISEL_YOL = re.compile(r"[A-Z]:[\\/]{1,2}Users[\\/]{1,2}(?!Public)[A-Za-z0-9._-]+|/(?:Users|home)/[a-z][A-Za-z0-9._-]+/", re.I)


def izlenen() -> list[str]:
    out = subprocess.run(["git", "ls-files", "-z"], cwd=KOK, capture_output=True, check=True).stdout
    return [p for p in out.decode("utf-8").split("\0") if p]


def disla_mi(p: str) -> bool:
    return any(fnmatch.fnmatch(p, d) for d in DISLA)


def tara(dosyalar: list[str]) -> list[str]:
    uyari = []
    for p in dosyalar:
        yol = os.path.join(KOK, p)
        mb = os.path.getsize(yol) / 1e6
        if mb > BUYUK_MB:
            uyari.append(f"büyük dosya ({mb:.1f} MB): {p}")
        if p.endswith((".py", ".md", ".m", ".txt", ".json", ".cff", ".toml", ".ipynb", ".html", ".yml", ".yaml")):
            metin = open(yol, encoding="utf-8", errors="replace").read()
            if GIZLI.search(metin):
                uyari.append(f"olası gizli anahtar: {p}")
            if KISISEL_YOL.search(metin) and p != "araclar/depo_paketi.py":     # kalıbın kendisi bu dosyada
                uyari.append(f"kişisel yol: {p}")
    return uyari


def denetim_verisi() -> list[str]:
    """Sayı denetiminin okuduğu küçük sonuç dosyaları (git dışı data/; hakem raporu E3): pakete eklenir."""
    s = open(os.path.join(KOK, "araclar", "sayi_denetimi.py"), encoding="utf-8").read()
    ys = {"data/" + "/".join(re.findall(r'"([^"]+)"', m)) for m in re.findall(r"_j\(([^)]*)\)", s)}
    import glob
    for desen in ("data/lovell/sizinti/*.csv", "data/lovell/sizinti/*.json", "data/tani_dm/*", "data/f5/*.json",
                  "data/matlab_ozkal_f1/**/*", "data/matlab_olay_f5/*", "data/lovell/katalog_tablo/*", "data/f4/adaylar.csv",
                  "data/f4/dosyalar.json", "data/f4/f4a.csv", "data/f4/f4b.csv", "data/f4/sonuc.json", "data/f4/matlab/*", "data/lovell/ag/resimler_lovell.npz", "data/lovell/ag/puanlar_lovell_s2.npz", "data/standart72/adaylar.csv", "data/standart72/dosyalar.json", "data/standart72/yeni.npz", "data/f4/sureler.json", "data/lovell/acik/eslesme.json", "data/lovell/indirilen/R1_filelist.txt", "data/standart72/s72_F.csv", "data/standart72/s72_H.csv", "data/standart72/surumler.json", "data/standart72/sonuc.json", "data/standart72/matlab/*", "data/merdiven74/s74_H.csv", "data/merdiven74/s74_Ft.csv", "data/merdiven74/surumler.json", "data/merdiven74/a_sonuc.json", "data/merdiven74/b_sonuc.json", "data/merdiven74/matlab/*", "data/gercek/dunya/sonuc.json", "data/gercek/ogrenen/sonuc.json", "data/bl73/esikler.json", "data/bl73/sonradan.json", "data/bl73/matlab_sonradan/*", "data/bl73_liste/*", "data/merdiven74/R_ileri.json", "data/merdiven74/b_sonuc_ilk.json", "data/merdiven74/sonradan.json", "data/standart72/esik_altkume.json", "data/bl73/sonuc.json", "data/bl73/matlab_girdi.txt", "data/bl73/0011/*", "data/bl73/0012/*",
                  "data/blok_yeniden/*.json", "data/blok_yeniden/*_tablo.csv", "data/blok_yeniden/*_aday.csv",
                  "data/blok_yeniden/*_saat.csv", "data/blok_yeniden/beklenen_py.csv",
                  # 75–81. dallar ve tek komutluk giriş noktası (gercek/calistir.py) için donmuş parametreler ve sonuçlar
                  "data/tam_motor75/on_tablo.json", "data/tam_motor75/sonuc.json", "data/kor75b/sonuc.json",
                  "data/zincir7[6-9]/sonuc.json", "data/zincir8[01]/sonuc.json", "data/calistir_lovell/rapor.*"):
        ys |= {os.path.relpath(y, KOK).replace(os.sep, "/") for y in glob.glob(os.path.join(KOK, desen), recursive=True)}
    # hakem raporu 2 §2: yeni MATLAB denetimlerinin girdileri (yeniden örnekleme indisleri 7 MB, tohumla yeniden üretilir)
    ys |= {"data/model/agirlik_arecibo_57644.npz", "data/model/agirlik_arecibo_57645.npz", "data/model/agirlik_lovell_B.npz",
           "data/model/agirlik_sha256.txt"}                     # E4: yayımlanan ağ ağırlıkları (pickle'siz, ≈ 120 kB)
    return sorted(y for y in ys if os.path.isfile(os.path.join(KOK, y)))


PAKET_GITIGNORE = """# Release package: data/ holds small result, weight and cross-check files and IS tracked.
# Raw downloaded data and large arrays are not part of the repository.
*.fil
*.fits
*.h5
*.hdf5
*.mat
*.npy
!data/bl73/*/X_*.npy
*.memmap
runs/
__pycache__/
*.pyc
.venv/
venv/
.pytest_cache/
*.asv
slprj/
.DS_Store
Thumbs.db
node_modules/
"""


_ONAY = re.compile(r'Onay: kullanıcı "[^"]*"(?:\s+ve\s+"[^"]*")?(?:\s+dedi)?')
_ONAY2 = re.compile(r'kullanıcının "[^"]*" onayıyla')


def karart(metin: str) -> str:
    """Açık kopyada yazarın onay için yazdığı kısa mesaj alıntıları "[onay]" olur; fikir alıntıları, ölçütler, sayılar
    değişmez (yazar kararı, 27 Kasım 2026; README'de belirtilir)."""
    return _ONAY2.sub("[onay]", _ONAY.sub("Onay: [onay]", metin))


def paketle(surum: str) -> str:
    dosyalar = [p for p in izlenen() if not disla_mi(p) and os.path.isfile(os.path.join(KOK, p))]
    dosyalar += [p for p in denetim_verisi() if p not in dosyalar]
    uyari = tara(dosyalar)
    ad = f"nadir-{surum}"
    hedef = os.path.join(KOK, "dagitim", ad)
    if os.path.isdir(hedef):
        shutil.rmtree(hedef)
    man = []
    for p in dosyalar:
        d = os.path.join(hedef, p)
        os.makedirs(os.path.dirname(d), exist_ok=True)
        if p == ".gitignore":                       # paketteki veri GitHub'a gitsin (kök .gitignore data/'yı dışlar)
            with open(d, "w", encoding="utf-8", newline="\n") as f:
                f.write(PAKET_GITIGNORE)
        elif p.endswith(".md"):
            metin = open(os.path.join(KOK, p), encoding="utf-8").read()
            with open(d, "w", encoding="utf-8", newline="") as f:
                f.write(karart(metin))
        else:
            shutil.copy2(os.path.join(KOK, p), d)
        man.append(f"{hashlib.sha256(open(d, 'rb').read()).hexdigest()}  {p}")
    with open(os.path.join(hedef, "MANIFEST.sha256"), "w", encoding="utf-8") as f:
        f.write("\n".join(man) + "\n")
    zyol = os.path.join(KOK, "dagitim", f"{ad}.zip")
    with zipfile.ZipFile(zyol, "w", zipfile.ZIP_DEFLATED) as z:
        for r, _, fs in os.walk(hedef):
            for f in fs:
                tam = os.path.join(r, f)
                z.write(tam, os.path.join(ad, os.path.relpath(tam, hedef)))
    shutil.copy2(os.path.join(KOK, "colab", "nadir_colab.py"), os.path.join(KOK, "dagitim", "nadir_colab.py"))
    print(f"{len(dosyalar)} dosya → {zyol} ({os.path.getsize(zyol) / 1e6:.1f} MB)")
    print(f"dışarıda bırakılan izlenen dosya: {sum(disla_mi(p) for p in izlenen())}")
    print("UYARILAR:" if uyari else "Tarama temiz.", *uyari, sep="\n  ")
    return zyol


if __name__ == "__main__":
    paketle(sys.argv[1] if len(sys.argv) > 1 else "1.0.0")
