"""NADİR Colab çalıştırıcısı. Drive'daki paket zip'ini açar, gereksinimleri kurar, seçilen işleri tüm çekirdeklerle çalıştırır
ve çıktıları Drive'a yazar. Biten iş Drive'da işaretlenir; oturum düşerse yeniden çalıştırınca kaldığı yerden devam eder.
Neden: ağır koşular (sentetik kapılar, tam test takımı, büyük indirmeler) yerel bilgisayarı bekletmesin.
Bağlı: google.colab (Drive), standart kitaplık; işlerin kendi bağımlılıkları requirements-colab.txt'de.

Kullanım (Colab, tek hücre):
    !python /content/drive/MyDrive/nadir/nadir_colab.py --isler testler 49b 43c
ya da defter: colab/NADIR_Colab.ipynb (aynı şeyi yapar).
"""
from __future__ import annotations

import argparse
import glob
import json
import os
import shutil
import subprocess
import sys
import time
import zipfile

DRIVE = "/content/drive/MyDrive/nadir"          # paket zip'i ve çıktılar burada
CALISMA = "/content/nadir"                       # paketin açıldığı yer (hızlı yerel disk)

# İş kaydı: ad → (açıklama, komutlar, Drive'a kopyalanacak çıktı klasörleri). Komutlar paket kökünde çalışır.
ISLER = {
    "testler": ("Tam test takımı (yaklaşık 7 dk)",
                [["-m", "pytest", "-q", "-p", "no:cacheprovider", "testler"]], []),
    "sayi": ("Ön kayıt sayımı", [["araclar/on_kayit_say.py"]], []),
    "49b": ("Olay istatistiği 49b sentetik kapıları (F1–F5)",
            [["gercek/olay_49.py", "--49b", "sentetik"]], ["data/olay"]),
    "43c": ("Periyodiklik 43c kapıları (P1–P4) ve özet",
            [["gercek/periyodiklik_43c.py", "kapilar"],
             ["araclar/p43_degerlendir.py", "data/periyodiklik/p43c", "ozet_43c"]], ["data/periyodiklik"]),
    "48c": ("Kalıntı öz-ilişki 48c kapıları (Y1–Y4)",
            [["gercek/yuruyus_48c.py", "kapilar"]], ["data/zaman"]),
}


def kabuk(argv, cwd=None, env=None) -> int:
    print("$", " ".join(argv), flush=True)
    return subprocess.call(argv, cwd=cwd, env=env)


def hazirla(zip_yolu: str | None) -> None:
    """Drive'ı bağlar, paketi açar, gereksinimleri kurar."""
    try:
        from google.colab import drive
        drive.mount("/content/drive", force_remount=True)
    except ImportError:
        print("Colab dışında: Drive bağlanmadı; DRIVE yolu yerel klasör sayılır.")
    os.makedirs(DRIVE, exist_ok=True)
    if zip_yolu is None:
        adaylar = sorted(glob.glob(os.path.join(DRIVE, "nadir-*.zip")))
        if not adaylar:
            sys.exit(f"Paket bulunamadı: {DRIVE}/nadir-*.zip — zip'i Drive'da bu klasöre koy.")
        zip_yolu = adaylar[-1]
    if not os.path.isdir(CALISMA):
        print("Paket açılıyor:", zip_yolu, flush=True)
        with zipfile.ZipFile(zip_yolu) as z:
            kok = z.namelist()[0].split("/")[0]
            z.extractall("/content")
        os.rename(os.path.join("/content", kok), CALISMA)
    kabuk([sys.executable, "-m", "pip", "install", "-q", "-r", "requirements-colab.txt"], cwd=CALISMA)


def calistir(ad: str) -> bool:
    aciklama, komutlar, ciktilar = ISLER[ad]
    isaret = os.path.join(DRIVE, "bitti", f"{ad}.json")
    if os.path.exists(isaret):
        print(f"[{ad}] daha önce bitti, atlanıyor ({isaret}).")
        return True
    print(f"\n=== [{ad}] {aciklama} — {time.strftime('%H:%M:%S')}", flush=True)
    env = dict(os.environ, NADIR_SUREC="auto", PYTHONIOENCODING="utf-8")
    t0 = time.time()
    log = os.path.join(DRIVE, "gunluk", f"{ad}.log")
    os.makedirs(os.path.dirname(log), exist_ok=True)
    kod = 0
    with open(log, "a", encoding="utf-8") as g:
        for k in komutlar:
            argv = [sys.executable, "-I", *k] if not k[0].startswith("-") else [sys.executable, *k]
            p = subprocess.run(argv, cwd=CALISMA, env=env, capture_output=True, text=True)
            g.write(f"$ {' '.join(argv)}\n{p.stdout}\n{p.stderr}\n")
            print(p.stdout[-3000:], p.stderr[-2000:], flush=True)
            kod = kod or p.returncode
    for c in ciktilar:
        kaynak = os.path.join(CALISMA, c)
        if os.path.isdir(kaynak):
            shutil.copytree(kaynak, os.path.join(DRIVE, "cikti", c), dirs_exist_ok=True)
    if kod == 0:
        os.makedirs(os.path.dirname(isaret), exist_ok=True)
        json.dump({"ad": ad, "sure_s": round(time.time() - t0), "cekirdek": os.cpu_count()}, open(isaret, "w"))
    print(f"[{ad}] {'bitti' if kod == 0 else 'HATA (kod ' + str(kod) + ')'} — {round(time.time() - t0)} s; günlük: {log}")
    return kod == 0


if __name__ == "__main__":
    a = argparse.ArgumentParser()
    a.add_argument("--isler", nargs="*", default=["testler"], help=f"seçenekler: {', '.join(ISLER)}")
    a.add_argument("--zip", default=None)
    a.add_argument("--liste", action="store_true")
    o = a.parse_args()
    if o.liste:
        for k, v in ISLER.items():
            print(f"{k:8s} {v[0]}")
        sys.exit()
    hazirla(o.zip)
    print("Çekirdek sayısı:", os.cpu_count())
    sonuc = {ad: calistir(ad) for ad in o.isler}
    print("\nÖZET:", sonuc)
