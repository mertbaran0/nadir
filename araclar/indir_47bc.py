"""47b/47c veri indirici: Breakthrough Listen Voyager-1 dizisi (6 × .h5, ≈ 302 MB) ve Kepler KIC 8462852 çeyrek ışık
eğrileri (18 × llc.fits, ≈ 7.5 MB). Neden: çok dönemli değişim çekirdeğini cevabı bilinen gerçek veride sınamak. Dosyaları
açmaz, yalnız indirir; boyutu sunucu başlığıyla karşılaştırır ve SHA-256 listesi yazar. Bağlı: yalnız standart kitaplık.
Kullanım: py -I araclar/indir_47bc.py bl | kepler | kepler <KIC> [dosya sayısı] | kepler57 | f5
"""
import hashlib
import os
import sys
import urllib.request

KOK = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BL = "http://blpd14.ssl.berkeley.edu/voyager_2020/single_coarse_channel/"
BL_DOSYA = [f"single_coarse_guppi_59046_{t}_DIAG_VOYAGER-1_00{n}.rawspec.0000.h5"
            for t, n in [(80036, 11), (80354, 12), (80672, 13), (80989, 14), (81310, 15), (81628, 16)]]
KEP = "https://archive.stsci.edu/missions/kepler/lightcurves/0084/008462852/"
KEP_DAMGA = ["2009131105131", "2009166043257", "2009259160929", "2009350155506", "2010078095331", "2010174085026",
             "2010265121752", "2010355172524", "2011073133259", "2011177032512", "2011271113734", "2012004120508",
             "2012088054726", "2012179063303", "2012277125453", "2013011073258", "2013098041711", "2013131215648"]
KEP_DOSYA = [f"kplr008462852-{d}_llc.fits" for d in KEP_DAMGA]


def indir(taban, dosyalar, hedef):
    os.makedirs(hedef, exist_ok=True)
    satirlar = []
    for i, f in enumerate(dosyalar):
        yol = os.path.join(hedef, f)
        if not os.path.exists(yol):
            gecici = yol + ".kismi"
            with urllib.request.urlopen(taban + f, timeout=120) as r, open(gecici, "wb") as o:
                beklenen = int(r.headers.get("Content-Length", -1))
                while blok := r.read(1 << 20):
                    o.write(blok)
            if beklenen >= 0 and os.path.getsize(gecici) != beklenen:
                raise SystemExit(f"boyut tutmadı: {f}")
            os.replace(gecici, yol)
        h = hashlib.sha256(open(yol, "rb").read()).hexdigest()
        satirlar.append(f"{h}  {f}")
        print(f"{i + 1}/{len(dosyalar)} {f} {os.path.getsize(yol)} bayt", flush=True)
    with open(os.path.join(hedef, "sha256.txt"), "w") as o:
        o.write("\n".join(satirlar) + "\n")
    print("BITTI", hedef)


KEPLER57 = ["11446443", "10666592", "6922244", "9818381", "8191672", "10874614", "11804465", "9410930", "10619192",
            "11904151", "11853905", "5780885"]      # NASA Exoplanet Archive (cumulative), 25 Kasım 2026


def kepler_yildiz(kic: str, n: int | None = None):
    """49: herhangi bir KIC için MAST klasörünü listeler, *_llc.fits dosyalarını data/kepler_<kic>/indirilen/ içine indirir.
    57: n verilirse zaman damgasına göre sıralı listede yalnız 3.–(n+2). dosya (kısa ilk çeyreklerden sonrası)."""
    import re
    k = kic.zfill(9)
    taban = f"https://archive.stsci.edu/missions/kepler/lightcurves/{k[:4]}/{k}/"
    with urllib.request.urlopen(taban, timeout=60) as r:
        html = r.read().decode("utf-8", "replace")
    dosyalar = sorted(set(re.findall(r'href="(kplr%s-\d+_llc\.fits)"' % k, html)))
    if n is not None:
        dosyalar = dosyalar[2:2 + n]
    indir(taban, dosyalar, os.path.join(KOK, "data", f"kepler_{kic}", "indirilen"))


if __name__ == "__main__":
    if sys.argv[1] == "kepler" and len(sys.argv) > 2:
        kepler_yildiz(sys.argv[2], int(sys.argv[3]) if len(sys.argv) > 3 else None)
    elif sys.argv[1] == "kepler57":          # 57: periyodiklik kör sınaması, 12 gezegen barındıran yıldız × 4 çeyrek
        for kic in KEPLER57:
            kepler_yildiz(kic, 4)
    elif sys.argv[1] == "f5":                # 65: olaysız kontrol yıldızları (data/f5/kontrol_listesi.json), tüm çeyrekler
        import json
        liste = json.load(open(os.path.join(KOK, "data", "f5", "kontrol_listesi.json"), encoding="utf-8"))["secilen"]
        for i, kic in enumerate(liste):
            print(f"--- yıldız {i + 1}/{len(liste)}: KIC {kic}", flush=True)
            kepler_yildiz(str(kic))
    elif sys.argv[1] == "bl":
        indir(BL, BL_DOSYA, os.path.join(KOK, "data", "bl", "indirilen"))
    else:
        indir(KEP, KEP_DOSYA, os.path.join(KOK, "data", "kepler", "indirilen"))
