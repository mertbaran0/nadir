"""Keşif stüdyosu (27. dal; yol haritası 8): bir veri dosyası seçilir ya da yüklenir; sistem dosyanın NE olduğuna başlığından
ve içeriğinden kanıtla karar verir (radyo dinamik tayfı / iki-müon olayları / bilinmiyor), uygun kataloğu bulur, taramayı
pencereler hâlinde canlı akıtır, bulguları katalog eşleşenler ve anomaliler diye ayırır ve her bulgunun "neden"ini
matematiğiyle açıklar. Yeni analiz sonucu üretmez, eşik kalibre etmez; kalibre dışı parametreleri açıkça uyarır.
Bağlı: arayuz.canli, arayuz.veri, gercek (katalog, ogrenen_puanlayici, egitim_kumesi, aday_ozellik), moduller (rf, parcacik).
"""
from __future__ import annotations

import csv
import json
import math
import os
import re
import time

import numpy as np

KOK = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
VERI = os.path.join(KOK, "data")
YUKLEME_KOK = os.path.join(VERI, "yuklenen")
IZINLI_UZANTI = (".fil", ".csv", ".h5", ".fits")      # 2a: BL ve Kepler de tanınır (analiz komut satırından)
EN_BUYUK_BAYT = 1024 ** 4              # 1 TiB: pratik sınır yok (kullanıcı isteği; 4 GiB sınırı kaldırıldı); disk boşluğu ayrıca denetlenir

# Gök konumu bilinen kaynaklar (eşleme yarıçapı: Arecibo L bandı huzmesi ~3.5′; pay için 5′)
BILINEN_KAYNAK = [{"ad": "FRB 20121102A", "ra_deg": 82.994583, "dec_deg": 33.147917, "tur": "repeating fast radio burst",
                   "dm": 565.0, "kimlik": (540.0, 600.0), "kaynakca": "Chatterjee et al. 2017 (position); Aggarwal et al. 2021 (catalogue)"}]
ESLEME_YARICAP_DEG = 5.0 / 60.0

OZELLIK_ANLAM = {
    "dm_egri_3": "ratio of S/N at DM ±3 to the peak S/N (falls away from the DM for a real burst)",
    "dm_egri_10": "the same ratio at DM ±10",
    "dm_egri_30": "the same ratio at DM ±30",
    "altbant_en_pay": "share of the strongest sub-band in the total energy (high for narrow-band interference)",
    "altbant_sayi": "number of sub-bands with S/N > 2 (out of 4)",
    "altbant_yayilim": "spread of sub-band arrival times / width (small at the right DM)",
    "tayf_acf1": "similarity between neighbouring channels in the channel spectrum (correlation)",
    "tayf_kesir": "fraction of channels where the burst is clear (S/N > 2)",
    "gurultu_basiklik": "kurtosis of the surrounding noise (log; ~1.1 for Gaussian)",
    "gurultu_kuyruk": "surrounding noise relative to the robust σ (heavy-tail indicator)",
    "yalitim": "ratio of the strongest side peak next to the burst",
    "log_w": "log10 of the burst width (seconds)",
}


# ---------------------------------------------------------------- güvenli yol ve yükleme


def _izinli_kokler() -> list[str]:
    import glob
    return [os.path.join(VERI, "gercek", "acik"), os.path.join(VERI, "parcacik", "indirilen"), os.path.join(VERI, "lovell", "acik"),
            os.path.join(VERI, "bl", "indirilen"), *sorted(glob.glob(os.path.join(VERI, "kepler*", "indirilen"))), YUKLEME_KOK]


def yol_coz(kimlik: str) -> str:
    """Arayüzden gelen göreli kimliği (data/ altına göre) mutlak yola çevirir; izinli köklerin dışına çıkamaz."""
    if not kimlik or os.path.isabs(kimlik) or re.match(r"^[A-Za-z]:", kimlik):
        raise ValueError("invalid data identifier")
    yol = os.path.realpath(os.path.join(VERI, kimlik))
    if not any(yol.startswith(os.path.realpath(k) + os.sep) for k in _izinli_kokler()):
        raise ValueError("data identifier outside the allowed folders")
    if not os.path.isfile(yol):
        raise ValueError("file not found")
    return yol


def kaynaklar() -> list[dict]:
    """Veri kütüphanesi: izinli köklerdeki .fil ve .csv dosyaları (özgün dosyalar yalnız okunur)."""
    out = []
    for kok in _izinli_kokler():
        if not os.path.isdir(kok):
            continue
        for d, _, dosyalar in os.walk(kok):
            for f in dosyalar:
                if f.lower().endswith(IZINLI_UZANTI):
                    yol = os.path.join(d, f)
                    out.append({"kimlik": os.path.relpath(yol, VERI).replace(os.sep, "/"), "ad": f,
                                "boyut_mb": round(os.path.getsize(yol) / 1e6, 1),
                                "grup": "uploaded" if kok == YUKLEME_KOK else "library"})
    return sorted(out, key=lambda k: (k["grup"] != "library", k["ad"]))


def guvenli_ad(ad: str) -> str:
    taban = os.path.basename(ad.replace("\\", "/"))
    taban = re.sub(r"[^A-Za-z0-9._-]", "_", taban).lstrip(".")
    return taban[:120] or "dosya"


def yukle(ad: str, akis, boyut: int) -> str:
    """Yüklenen veriyi data/yuklenen/ altına YENİ bir dosya olarak yazar (hiçbir dosyanın üzerine yazmaz). Dönüş: kimlik."""
    ad = guvenli_ad(ad)
    if not ad.lower().endswith(IZINLI_UZANTI):
        raise ValueError(f"only {', '.join(IZINLI_UZANTI)} files can be uploaded")
    if boyut <= 0 or boyut > EN_BUYUK_BAYT:
        raise ValueError(f"file size must be between 1 byte and {EN_BUYUK_BAYT // 1024 ** 3} GiB")
    os.makedirs(YUKLEME_KOK, exist_ok=True)
    import shutil
    if shutil.disk_usage(YUKLEME_KOK).free < boyut + 2 * 1024 ** 3:
        raise ValueError("not enough free disk space")
    hedef = os.path.join(YUKLEME_KOK, f"{time.strftime('%Y%m%d-%H%M%S')}_{ad}")
    k = 1
    while os.path.exists(hedef):
        hedef = os.path.join(YUKLEME_KOK, f"{time.strftime('%Y%m%d-%H%M%S')}_{k}_{ad}")
        k += 1
    kalan = boyut
    with open(hedef, "xb") as f:
        while kalan > 0:
            parca = akis.read(min(kalan, 1 << 20))
            if not parca:
                break
            f.write(parca)
            kalan -= len(parca)
    if kalan:
        os.remove(hedef)
        raise ValueError("upload interrupted")
    return os.path.relpath(hedef, VERI).replace(os.sep, "/")


# ---------------------------------------------------------------- veri tanıma


def _sigproc_aci(v: float, saat: bool) -> float:
    """SIGPROC ddmmss.s / hhmmss.s → derece."""
    isaret = -1.0 if v < 0 else 1.0
    v = abs(v)
    a, kalan = divmod(v, 10000.0)
    b, c = divmod(kalan, 100.0)
    d = isaret * (a + b / 60.0 + c / 3600.0)
    return d * 15.0 if saat else d


def _aci_uzaklik(ra1, dec1, ra2, dec2) -> float:
    r = np.radians
    c = np.sin(r(dec1)) * np.sin(r(dec2)) + np.cos(r(dec1)) * np.cos(r(dec2)) * np.cos(r(ra1 - ra2))
    return float(np.degrees(np.arccos(np.clip(c, -1.0, 1.0))))


def _fil_baslik_mi(yol: str) -> bool:
    with open(yol, "rb") as f:
        bas = f.read(16)
    return len(bas) >= 16 and bas[4:16] == b"HEADER_START"


def veri_tani(yol: str) -> dict:
    """Dosyanın ne olduğuna kanıtla karar verir. Dönüş: tür, başlık, kanıtlar, güven, meta, katalog, uygun parametreler."""
    if _fil_baslik_mi(yol):
        return _radyo_tani(yol)
    if yol.lower().endswith(".csv"):
        with open(yol, encoding="ascii", errors="replace") as f:
            bas = [h.strip() for h in next(csv.reader(f), [])]
        gerek = {"E1", "px1", "py1", "pz1", "Q1", "E2", "px2", "py2", "pz2", "Q2"}
        if gerek <= set(bas):
            return _parcacik_tani(yol, bas)
    return {"tur": "bilinmiyor", "baslik": "Unrecognized data", "alt_baslik": "The format fits none of this system's modules.",
            "kanitlar": [{"ad": "format", "deger": "no SIGPROC header; no dimuon columns", "destek": False}],
            "guven": 0.0, "meta": {}, "katalog": None, "ogrenen_uygun": False, "parametreler": {}}


def _radyo_tani(yol: str) -> dict:
    from moduller.rf.okuyucu import FilDosyasi
    d = FilDosyasi(yol)
    b = d.baslik
    f = np.asarray(d.geometri.f_mhz, float)
    # aktif kanallar: veriden (ilk ~1 s'de hep sıfır olan kanallar boştur; ör. Arecibo PUPPI'de bandın altı)
    ornek = d.parca(0, min(d.n_ornek, int(1.0 / d.geometri.tsamp_s)))
    aktif = np.any(np.asarray(ornek) != 0, axis=1)
    fa = f[aktif] if aktif.any() else f
    kanit = [{"ad": "format", "deger": "SIGPROC filterbank header (HEADER_START)", "destek": True},
             {"ad": "geometry", "deger": f"{d.n_kanal} channels ({int(aktif.sum())} active), {fa.min():.0f}–{fa.max():.0f} MHz, "
                                        f"sampling {d.geometri.tsamp_s * 1e6:.2f} µs, duration {d.sure_s / 60:.1f} min", "destek": True}]
    ham = str(b.get("rawdatafile", ""))
    if ham.lower().startswith("puppi"):
        kanit.append({"ad": "back end", "deger": f"raw file name '{ham}' → PUPPI (Arecibo)", "destek": True})
    gun = str(int(b["tstart"])) if "tstart" in b else None
    kaynak, uzak = None, None
    if "src_raj" in b and "src_dej" in b:
        ra, dec = _sigproc_aci(float(b["src_raj"]), True), _sigproc_aci(float(b["src_dej"]), False)
        for k in BILINEN_KAYNAK:
            u = _aci_uzaklik(ra, dec, k["ra_deg"], k["dec_deg"])
            if u <= ESLEME_YARICAP_DEG and (uzak is None or u < uzak):
                kaynak, uzak = k, u
        kanit.append({"ad": "sky position", "deger": f"RA {ra:.4f}°, Dec {dec:+.4f}°" + (
            f" → {uzak * 60:.2f}′ from {kaynak['ad']}" if kaynak else " → no match in the known-source table"),
            "destek": kaynak is not None})
    if gun:
        kanit.append({"ad": "date", "deger": f"start MJD {float(b['tstart']):.5f} (day {gun})", "destek": True})
    katalog = None
    if kaynak and kaynak["ad"] == "FRB 20121102A" and gun:
        from gercek.katalog import katalog_oku
        kat = [k for k in katalog_oku(os.path.join(KOK, "data", "gercek", "katalog", "all_bursts_bary.csv")) if k.gun == gun]
        n_h = None
        hk = os.path.join(VERI, "gercek", "katalog", "hewitt", "karsilastirma.json")
        if os.path.isfile(hk):
            with open(hk, encoding="utf-8") as fh:
                n_h = (json.load(fh).get("gunler", {}).get(gun) or {}).get("n_H")
        katalog = {"ad": "Aggarwal et al. 2021 (Arecibo, FRB 20121102A)", "n": len(kat), "gun": gun,
                   "ek": f"Independent list (Hewitt et al. 2022): this day {n_h} darbe" if n_h is not None else None}
        kanit.append({"ad": "catalogue", "deger": f"{katalog['ad']}: on this day {len(kat)} published bursts", "destek": len(kat) > 0})
    ogrenen = bool(kaynak and gun and os.path.isfile(os.path.join(VERI, "gercek", "ogrenen", f"model_sina_{gun}.json")))
    destek = sum(k["destek"] for k in kanit)
    guven = round(min(1.0, 0.5 + 0.1 * destek), 2) if kaynak else 0.6
    baslik = (f"{kaynak['ad']} — {kaynak['tur']} · radio dynamic spectrum (day {gun})" if kaynak
              else "Radio dynamic spectrum (SIGPROC) — source not recognized")
    alt = (f"{d.n_kanal} channels × {d.n_ornek:,} samples · active band {fa.min():.0f}–{fa.max():.0f} MHz · {d.sure_s / 60:.1f} min")
    return {"tur": "radyo_fil", "baslik": baslik, "alt_baslik": alt, "kanitlar": kanit, "guven": guven,
            "meta": {"gun": gun, "n_kanal": d.n_kanal, "sure_s": d.sure_s, "f_ust": float(fa.max()), "f_alt": float(fa.min()), "n_aktif": int(aktif.sum()),
                     "tsamp_s": d.geometri.tsamp_s, "kaynak": kaynak["ad"] if kaynak else None,
                     "kimlik": list(kaynak["kimlik"]) if kaynak else None},
            "katalog": katalog, "ogrenen_uygun": ogrenen,
            "ogrenen_not": None if ogrenen else "The learned scorer was trained only on the two Arecibo days of FRB 20121102A; no score is given for these data.",
            "parametreler": PARAM_SEMA["radyo_fil"]}


def _parcacik_tani(yol: str, bas: list[str]) -> dict:
    from moduller.parcacik import tumsek as T
    with open(yol, encoding="ascii", errors="replace") as f:
        r = csv.reader(f)
        next(r)
        ilk = next(r, None)
        n = 1 + sum(1 for _ in r) if ilk else 0
    kanit = [{"ad": "format", "deger": "CSV; columns hold the energy, momentum (px, py, pz) and charge of two muons", "destek": True},
             {"ad": "events", "deger": f"{n:,} events", "destek": n > 0}]
    if "Run" in bas and ilk:
        run = int(float(ilk[bas.index("Run")]))
        kanit.append({"ad": "run", "deger": f"Run {run}" + (" → CMS 2010B period" if 146000 <= run <= 150000 else ""),
                      "destek": 146000 <= run <= 150000})
    return {"tur": "parcacik_csv", "baslik": "Dimuon collision events — invariant mass spectrum (CMS open data format)",
            "alt_baslik": f"{n:,} events · mass range {T.M_ALT:g}–{T.M_UST:g} GeV", "kanitlar": kanit,
            "guven": round(min(1.0, 0.6 + 0.1 * sum(k["destek"] for k in kanit)), 2),
            "meta": {"n_olay": n}, "katalog": {"ad": "PDG mass table (Particle Data Group)", "n": len(T.PDG),
                                               "ek": ", ".join(T.PDG)},
            "ogrenen_uygun": False, "parametreler": PARAM_SEMA["parcacik_csv"]}


# ---------------------------------------------------------------- parametreler

PARAM_SEMA = {
    "radyo_fil": [
        {"ad": "bas_s", "etiket": "Start (s)", "tur": "sayi", "varsayilan": 0.0, "alt": 0.0, "ust": 1e6, "adim": 8},
        {"ad": "adet", "etiket": "Number of windows (8 s)", "tur": "sayi", "varsayilan": 8, "alt": 1, "ust": 60, "adim": 1},
        {"ad": "esik", "etiket": "Detection threshold S/N", "tur": "sayi", "varsayilan": 6.0, "alt": 4.0, "ust": 50.0, "adim": 0.5, "kalibre": 6.0},
        {"ad": "dm_alt", "etiket": "DM lower limit", "tur": "sayi", "varsayilan": 450.0, "alt": 0.0, "ust": 3000.0, "adim": 10, "kalibre": 450.0},
        {"ad": "dm_ust", "etiket": "DM upper limit", "tur": "sayi", "varsayilan": 650.0, "alt": 10.0, "ust": 3000.0, "adim": 10, "kalibre": 650.0},
        {"ad": "yontem", "etiket": "Cleaning", "tur": "secim", "varsayilan": "svd_prizma", "secenek": ["svd_prizma", "yok"], "kalibre": "svd_prizma"},
        {"ad": "puanla", "etiket": "Scored candidates / window", "tur": "sayi", "varsayilan": 8, "alt": 0, "ust": 20, "adim": 1},
        {"ad": "asimetrik", "etiket": "Asymmetric novelty", "tur": "anahtar", "varsayilan": True},
        {"ad": "sifir_dunya", "etiket": "Null-world copy (0 = off)", "tur": "sayi", "varsayilan": 0, "alt": 0, "ust": 44, "adim": 1},
        {"ad": "olcek_alt", "etiket": "Colour scale lower percentile", "tur": "sayi", "varsayilan": 1.0, "alt": 0.0, "ust": 49.0, "adim": 0.5},
        {"ad": "olcek_ust", "etiket": "Colour scale upper percentile", "tur": "sayi", "varsayilan": 99.5, "alt": 51.0, "ust": 100.0, "adim": 0.5},
    ],
    "parcacik_csv": [
        {"ad": "esik", "etiket": "Bump threshold z (empty = calibrated)", "tur": "sayi", "varsayilan": None, "alt": 2.0, "ust": 30.0, "adim": 0.5},
        {"ad": "pencere", "etiket": "Number of mass windows", "tur": "sayi", "varsayilan": 6, "alt": 2, "ust": 12, "adim": 1},
    ],
}


def param_dogrula(tur: str, q: dict) -> dict:
    """Sınırlara kırpar; kalibre edilmiş değerden sapanları uyarır (eşikler kalibre edilmeden doğru sayılmaz)."""
    p, uyari = {}, []
    for s in PARAM_SEMA.get(tur, []):
        v = q.get(s["ad"], None)
        if v in (None, ""):
            v = s["varsayilan"]
        elif s["tur"] == "sayi":
            v = min(max(float(v), s["alt"]), s["ust"])
        elif s["tur"] == "anahtar":
            v = str(v).lower() in ("1", "true", "evet", "on")
        elif s["tur"] == "secim" and v not in s["secenek"]:
            v = s["varsayilan"]
        p[s["ad"]] = v
    if tur == "radyo_fil":
        if p["dm_alt"] >= p["dm_ust"]:
            p["dm_alt"], p["dm_ust"] = min(p["dm_alt"], p["dm_ust"]), max(p["dm_alt"], p["dm_ust"])
            if p["dm_ust"] - p["dm_alt"] < 10:
                p["dm_ust"] = p["dm_alt"] + 10
        p["adet"], p["puanla"], p["sifir_dunya"] = int(p["adet"]), int(p["puanla"]), int(p["sifir_dunya"])
        if p["olcek_alt"] >= p["olcek_ust"]:
            p["olcek_alt"], p["olcek_ust"] = 1.0, 99.5
        if p["esik"] != 6.0:
            uyari.append(f"Detection threshold S/N {p['esik']:g}: the calibrated value is 6; the false-alarm rate was not measured at this threshold.")
        if (p["dm_alt"], p["dm_ust"]) != (450.0, 650.0):
            uyari.append(f"DM range {p['dm_alt']:g}–{p['dm_ust']:g}: calibration was for 450–650; the number of trials changes.")
        if p["yontem"] != "svd_prizma":
            uyari.append("Cleaning off: without the SVD prism the false-alarm floor is ~3 times higher.")
    elif tur == "parcacik_csv":
        p["pencere"] = int(p["pencere"])
        if p["esik"] is not None:
            uyari.append(f"Bump threshold z {p['esik']:g}: the calibrated value comes from event-mixing null worlds; changed by hand.")
    p["kalibre"] = not uyari
    p["uyarilar"] = uyari
    return p


# ---------------------------------------------------------------- tarama akışı


def akis(yol: str, p: dict):
    """Olay üreteci: ("tani", ...), ("katalog", ...), ("asama", ...)*, ("parca", ...)*, ("bitti", ...)."""
    t = veri_tani(yol)
    yield "tani", t
    if t["tur"] == "radyo_fil":
        yield from _radyo_akis(yol, t, p)
    elif t["tur"] == "parcacik_csv":
        yield from _parcacik_akis(yol, t, p)
    else:
        yield "katalog", {"ad": None, "n": 0, "n_aralikta": 0, "darbeler": [], "not": "unrecognized data: no catalogue searched"}
        yield "bitti", {"n_aday": 0, "n_katalog_eslesen": 0, "n_anomali": 0, "not": "There is no module for this data type; no scan was made."}


def _durum(a: dict, eslesme, puanli: bool) -> str:
    if eslesme is not None:
        return "katalog"
    k = a.get("kova")
    if not puanli or k is None:
        return "aday"
    return {"aday": "anomali", "bilinen": "yanlis_alarm", "BILINMIYOR": "bilinmiyor", "kenar": "aday"}.get(k, "aday")


def _radyo_akis(yol: str, t: dict, p: dict):
    from arayuz import canli
    from gercek.tarama import PARCA_S, SEYRELTME
    from moduller.rf.okuyucu import FilDosyasi
    d = FilDosyasi(yol)
    kendi = int(round(PARCA_S / (d.geometri.tsamp_s * SEYRELTME)))
    parca_s = kendi * d.geometri.tsamp_s * SEYRELTME
    n_parca = int(d.sure_s // parca_s) + 1
    i0 = min(int(p["bas_s"] // parca_s), n_parca - 1)
    i1 = min(i0 + p["adet"], n_parca)
    t0, t1 = i0 * parca_s, min(i1 * parca_s, d.sure_s)
    kat = []
    if t["katalog"]:
        from gercek.katalog import katalog_oku
        kat = [k for k in katalog_oku(os.path.join(KOK, "data", "gercek", "katalog", "all_bursts_bary.csv")) if k.gun == t["meta"]["gun"]]
    aralik = [k for k in kat if t0 <= k.t_s < t1]
    yield "katalog", {"ad": t["katalog"]["ad"] if t["katalog"] else None, "n": len(kat), "n_aralikta": len(aralik),
                      "t0": t0, "t1": t1, "darbeler": [{"kimlik": k.kimlik, "t_s": round(k.t_s, 3), "dm": k.dm, "snr": k.snr} for k in aralik],
                      "not": None if t["katalog"] else "No catalogue for this source: all candidates count as off-catalogue."}
    yield "asama", {"ad": "algoritma", "metin": f"Decomposition: {'SVD prism (Marchenko–Pastur limit)' if p['yontem'] == 'svd_prizma' else 'no cleaning'}"
                                               f" → dedispersiyon (DM {p['dm_alt']:g}–{p['dm_ust']:g}) → boxcar filter, S/N ≥ {p['esik']:g}"}
    pk = None
    if p["puanla"] > 0 and t["ogrenen_uygun"]:
        from gercek.ogrenen_puanlayici import canli_puanlayici
        pk = canli_puanlayici(t["meta"]["gun"], asimetrik=p["asimetrik"])
    yield "asama", {"ad": "anomali", "metin": ("Anomaly search: learned scorer (" + pk["model"] + f", trained on day {pk['egitim_gunu']}; "
                                               f"threshold {pk['esik']:.3f}) + catalogue comparison") if pk else
                    "Anomaly search: catalogue comparison (learned scorer not suitable for these data or off)"}
    say = {"aday": 0, "anomali": 0, "bilinmiyor": 0, "yanlis_alarm": 0}
    bulunan_kat = set()
    for i in range(i0, i1):
        s = canli.parca_isle(d, i, esik=p["esik"], yontem=p["yontem"], puanlayici=pk, puanla=p["puanla"],
                             dm_aralik=(p["dm_alt"], p["dm_ust"]), olcek=(p["olcek_alt"], p["olcek_ust"]))
        for a in s["adaylar"]:
            es = [k for k in aralik if abs(k.t_s - a["t_s"]) <= 0.05]
            ek = min(es, key=lambda k: abs(k.t_s - a["t_s"])) if es else None
            a["katalog_eslesme"] = ek.kimlik if ek else None
            if ek:
                bulunan_kat.add(ek.kimlik)
            a["durum"] = _durum(a, a["katalog_eslesme"], pk is not None)
            a["anomali"] = a["durum"] in ("anomali", "aday") and a["katalog_eslesme"] is None
            say["aday"] += 1
            say["anomali"] += a["anomali"]
            say["bilinmiyor"] += a["durum"] == "bilinmiyor"
            say["yanlis_alarm"] += a["durum"] == "yanlis_alarm"
        s["katalog"] = [{"kimlik": k.kimlik, "t_s": round(k.t_s, 3), "snr": k.snr,
                         "x": round((k.t_s - s["t0"]) / max(s["t1"] - s["t0"], 1e-9), 4),
                         "bulundu": any(a["katalog_eslesme"] == k.kimlik for a in s["adaylar"])}
                        for k in aralik if s["t0"] <= k.t_s < s["t1"]]
        if p["sifir_dunya"]:
            z = canli.parca_isle(d, i, esik=p["esik"], yontem=p["yontem"], dunya=p["sifir_dunya"],
                                 dm_aralik=(p["dm_alt"], p["dm_ust"]), olcek=(p["olcek_alt"], p["olcek_ust"]), puanla=0)
            s["sifir"] = {k: z[k] for k in ("ham_png", "temiz_png", "dmt_png", "adaylar", "dunya")}
        s["sira"] = i - i0
        s["toplam"] = i1 - i0
        yield "parca", s
    yield "bitti", {"n_aday": say["aday"], "n_katalog_eslesen": len(bulunan_kat), "n_katalog_aralikta": len(aralik),
                    "n_anomali": say["anomali"], "puanli": pk is not None,
                    "n_bilinmiyor": say["bilinmiyor"], "n_yanlis_alarm": say["yanlis_alarm"],
                    "kalibre": p["kalibre"], "uyarilar": p["uyarilar"],
                    "not": "Off-catalogue candidates are not verified discoveries; the false-alarm rate in real data is ~5 times that of the null worlds (stage 19)."}


def _parcacik_akis(yol: str, t: dict, p: dict):
    from arayuz.veri import parcacik_calistir
    from moduller.parcacik import tumsek as T
    yield "katalog", {"ad": t["katalog"]["ad"], "n": len(T.PDG), "n_aralikta": len(T.PDG),
                      "darbeler": [{"kimlik": k, "m": v} for k, v in T.PDG.items()], "not": None}
    yield "asama", {"ad": "algoritma", "metin": "Decomposition: invariant-mass histogram (ln m) → running-median background → Gaussian-kernel bump search; "
                                               "threshold from event-mixing null worlds"}
    s = parcacik_calistir(esik=p["esik"], yol=yol)
    yield "asama", {"ad": "anomali", "metin": f"Anomaly search: each bump competes with PDG signatures, UNKNOWN always a candidate (threshold z ≥ {s['esik']:.2f})"}
    m = np.array(s["kutle"])
    sayim, zemin = np.array(s["sayim"]), np.array(s["zemin"])
    model = zemin.copy()
    for a in s["adaylar"]:
        model = model + a["A"] * np.exp(-0.5 * ((np.log(m) - np.log(a["m"])) / a["sigma_ln"]) ** 2)
    sinir = np.geomspace(T.M_ALT, T.M_UST, p["pencere"] + 1)
    n_es = n_an = 0
    for k in range(p["pencere"]):
        sec = (m >= sinir[k]) & (m < sinir[k + 1])
        ad = []
        for a in s["adaylar"]:
            if sinir[k] <= a["m"] < sinir[k + 1]:
                yakin = min(T.PDG, key=lambda x: abs(math.log(T.PDG[x] / a["m"])))
                es = a["imza"] if a["imza"] != "BILINMIYOR" and a["olasilik"] >= 0.5 else None
                b = dict(a, katalog_eslesme=es, en_yakin_pdg=yakin, pdg_fark_yuzde=round(100 * (a["m"] / T.PDG[yakin] - 1), 2),
                         durum="katalog" if es else "anomali", anomali=es is None)
                n_es += es is not None
                n_an += es is None
                ad.append(b)
        yield "parca", {"i": k, "sira": k, "toplam": p["pencere"], "m0": float(sinir[k]), "m1": float(sinir[k + 1]),
                        "kutle": m[sec].round(4).tolist(), "sayim": sayim[sec].tolist(), "zemin": zemin[sec].round(3).tolist(),
                        "model": model[sec].round(3).tolist(), "adaylar": ad}
    yield "bitti", {"n_aday": len(s["adaylar"]), "n_katalog_eslesen": n_es, "n_anomali": n_an, "korunum_hata": s["korunum_hata"],
                    "esik": s["esik"], "kalibre": p["kalibre"], "uyarilar": p["uyarilar"],
                    "not": "Anomaly = a bump that cannot be tied to any PDG signature with probability ≥ 0.5 (e.g. the radiative tail of J/ψ)."}


# ---------------------------------------------------------------- açıklama motoru


def aciklama(yol: str, a: dict) -> dict:
    t = veri_tani(yol)
    if t["tur"] == "radyo_fil":
        return _radyo_aciklama(yol, t, a)
    if t["tur"] == "parcacik_csv":
        return _parcacik_aciklama(t, a)
    return {"bolumler": [], "karar": {"metin": "Unrecognized data; no explanation."}}


def _radyo_aciklama(yol: str, t: dict, a: dict) -> dict:
    from sentetik.fizik import K_DM
    m = t["meta"]
    snr, dm, w_ms, t_s = float(a["snr"]), float(a["dm"]), float(a["w_ms"]), float(a["t_s"])
    bol = []
    bol.append({"baslik": "1 · Detection: single-pulse search", "formul": r"\mathrm{S/N}=\frac{\sum_{t\in w}\left(s_t-\tilde s\right)}{\hat\sigma\,\sqrt{w}}",
                "ozet": "Channels are shifted by the candidate's DM and summed (dedispersion); a boxcar of width w gives the ratio of the sum to the robust noise.",
                "degerler": [{"ad": "S/N", "deger": f"{snr:.2f}"}, {"ad": "width w", "deger": f"{w_ms:.2f} ms"},
                             {"ad": "DM", "deger": f"{dm:.1f} pc cm⁻³"}, {"ad": "arrival time", "deger": f"{t_s:.3f} s"}],
                "yorum": "s̃ is the median, σ̂ = 1.4826·MAD (robust deviation), so a few bright interference samples do not inflate the noise estimate."})
    f_hi, f_lo = m["f_ust"] / 1e3, m["f_alt"] / 1e3
    gec_ms = K_DM * dm * ((m["f_alt"]) ** -2 - (m["f_ust"]) ** -2) * 1e3
    bol.append({"baslik": "2 · Dispersion signature",
                "formul": r"\Delta t = 4.149\,\mathrm{ms}\times \mathrm{DM}\times\left(f_{\text{low}}^{-2}-f_{\text{high}}^{-2}\right)\;[\mathrm{GHz}]",
                "ozet": "In a burst from a sky source the low frequencies arrive later; terrestrial interference lacks this curve. Frequencies come from the active channels in the data.",
                "degerler": [{"ad": "upper frequency", "deger": f"{f_hi * 1e3:.1f} MHz"}, {"ad": "lower frequency", "deger": f"{f_lo * 1e3:.1f} MHz"},
                             {"ad": "delay across the band", "deger": f"{gec_ms:.1f} ms"}, {"ad": "delay / width", "deger": f"{gec_ms / max(w_ms, 1e-9):.0f}×"}],
                "yorum": "If the delay is much larger than the width, the burst adding up at the right DM cannot be explained by chance."})
    if m.get("kimlik"):
        k0, k1 = m["kimlik"]
        ic = k0 <= dm <= k1
        bol.append({"baslik": "3 · Identity (the source's DM)", "formul": r"\mathrm{DM}\in[%g,\,%g]" % (k0, k1),
                    "ozet": f"{m['kaynak']} real bursts carry DM ≈ 565; candidates outside the identity window are the data's own false alarms.",
                    "degerler": [{"ad": "candidate DM", "deger": f"{dm:.1f}"}, {"ad": "in the identity window", "deger": "yes" if ic else "no"}],
                    "yorum": "Identity alone is not evidence (some null-world false alarms also fall in the window), but lying outside it is a strong 'false' sign."})
    es = a.get("katalog_eslesme")
    bol.append({"baslik": "4 · Catalogue comparison", "formul": r"|t_{\mathrm{cand}}-t_{\mathrm{cat}}|\le 50\,\mathrm{ms}",
                "ozet": (f"Matched the burst {es} in the published catalogue." if es else
                         ("No catalogue burst at this time: the candidate is off-catalogue." if t["katalog"] else "No catalogue for this source.")),
                "degerler": [{"ad": "catalogue", "deger": t["katalog"]["ad"] if t["katalog"] else "—"}, {"ad": "match", "deger": es or "none"}],
                "yorum": "Being off-catalogue is not a discovery: the false-alarm possibility must be ruled out first (sections below)."})
    karar_ogr = None
    if t["ogrenen_uygun"]:
        karar_ogr = _ogrenen_bolumu(yol, t, a, bol)
    from arayuz import veri as V
    try:
        kay = V.kayitli_aday(m["gun"], t_s, dm=dm) if m.get("gun") and t["katalog"] else {"kayit": None, "tani": None}
    except Exception:
        kay = {"kayit": None, "tani": None}
    if kay.get("kayit"):
        x = kay["kayit"]
        bol.append({"baslik": "6 · Deep network (saved)", "formul": r"p_{\mathrm{CNN}}=\sigma\!\left(f_\theta(\mathrm{FT},\,\mathrm{DMT})/T\right)",
                    "ozet": "A convolutional network on two images (frequency–time and DM–time), trained only on null worlds and injected bursts.",
                    "degerler": [{"ad": "network score", "deger": f"{x['puan']:.3f}"}, {"ad": "region", "deger": x["bolge"]},
                                 {"ad": "sideband q", "deger": "—" if x.get("q_yb") is None else f"{x['q_yb']:.3f}"}],
                    "yorum": "The threshold was chosen to give at most 1 false alarm per hour on null worlds; sideband q is the significance corrected with the real data's own false-alarm rate."})
    if kay.get("tani"):
        d = kay["tani"]
        bol.append({"baslik": "7 · Differential diagnosis (saved; exploratory)",
                    "formul": r"P(H_i\mid D)\propto P(D\mid H_i)\,P(H_i);\quad \text{next test}=\arg\max \frac{\mathbb{E}[\Delta \mathrm{IG}]}{\text{cost}}",
                    "ozet": "Competing explanations (real burst, interference/instrument, processing artefact, noise, UNKNOWN) are updated by tests.",
                    "degerler": [{"ad": "decision", "deger": d["karar"]}] + [{"ad": f"P({h})", "deger": f"{v:.2f}"} for h, v in sorted(d["sonsal"].items(), key=lambda x: -x[1])]
                    + [{"ad": f"test: {y['test']}", "deger": f"{y['sonuc']} ({y['kazanc_bit']:.2f} bit)"} for y in d["yapilan"]],
                    "yorum": "Pre-registered V2 failed: cheap tests on the same data cannot always separate burst-like noise."})
    bol.append({"baslik": "8 · Calibration", "formul": r"\mathrm{FAR}=\frac{N_{\text{null worlds}}(\ge \text{threshold})}{T_{\text{null worlds}}}\le 1\,\mathrm{h}^{-1}",
                "ozet": "Thresholds were measured on control copies in which a burst cannot exist (data with channels shuffled block by block).",
                "degerler": [{"ad": "calibrated threshold", "deger": "S/N 6, DM 450–650, SVD prism"},
                             {"ad": "false alarms in real data", "deger": "~5 / h (from sidebands; 1 in null worlds)"}],
                "yorum": "So off-catalogue candidates are reported as a population, not one by one."})
    if es:
        metin = f"Katalogdaki {es} burst: a known burst (S/N {snr:.1f}, DM {dm:.1f})."
    elif karar_ogr:
        metin = karar_ogr
    else:
        metin = f"Off-catalogue candidate (S/N {snr:.1f}, DM {dm:.1f}); no learned score — unverified."
    return {"bolumler": bol, "karar": {"metin": metin}}


def _ogrenen_bolumu(yol: str, t: dict, a: dict, bol: list) -> str | None:
    from moduller.rf.okuyucu import FilDosyasi
    from gercek.aday_ozellik import OZELLIKLER
    from gercek.egitim_kumesi import ozellik_satiri
    from gercek.kiyas import Aday
    from gercek.ogrenen_puanlayici import aday_degerlendir, canli_puanlayici
    from cekirdek.ogrenme import softmax
    pk = canli_puanlayici(t["meta"]["gun"], asimetrik=True)
    if pk is None:
        return None
    aa = Aday(float(a["t_s"]), float(a["dm"]), float(a["w_ms"]) / 1e3, float(a["snr"]))
    f = ozellik_satiri(FilDosyasi(yol), aa, "ileri", "svd_prizma")
    if f is None:
        bol.append({"baslik": "5 · Learned scorer", "formul": "", "ozet": "The candidate is at the file edge: the 5-s feature cutout does not fit; no score given.",
                    "degerler": [], "yorum": "The candidate was not deleted; it is marked 'edge'."})
        return None
    satir = {"t_s": aa.t_s, "dm": aa.dm, "w_s": aa.w_s, "snr": aa.snr, **dict(zip(OZELLIKLER, f))}
    r = aday_degerlendir(pk, satir)
    P0 = pk["paket"]
    z = P0["olcek"].donustur(np.asarray(f, float).reshape(1, -1))[0]
    L = P0["model"].logit(z.reshape(1, -1))[0]
    P = softmax(L.reshape(1, -1) / P0["sicaklik"])[0]
    ak = P0["acik_kume"]
    zc = np.minimum(z, ak.tavan) if ak.tavan is not None else z
    D = zc - ak.merkez
    d2 = np.einsum("kd,de,ke->k", D, ak.Sinv, D)
    j = int(np.argmin(d2))
    katki = D[j] * (ak.Sinv @ D[j])
    sira = np.argsort(-np.abs(katki))[:3]
    deger = [{"ad": "P(real burst)", "deger": f"{P[1]:.3f}"}, {"ad": "temperature T", "deger": f"{P0['sicaklik']:.3f}"},
             {"ad": "Mahalanobis distance d", "deger": f"{math.sqrt(max(d2[j], 0)):.2f} (nearest centre: {'real' if j == 1 else 'false'})"},
             {"ad": "UNKNOWN share U", "deger": f"{r['bilinmiyor']:.3f}" + (f" (without the rule {r['bilinmiyor_ham']:.3f})" if r.get("sinir_asimi") else "")},
             {"ad": "candidate score 1 − P(false)", "deger": f"{r['puan']:.3f}"}, {"ad": "frozen threshold", "deger": f"{pk['esik']:.3f}"},
             {"ad": "bucket", "deger": r["kova"]}]
    tablo = [{"ozellik": k, "anlam": OZELLIK_ANLAM.get(k, ""), "deger": round(float(v), 4), "z": round(float(zz), 2),
              "gercek_merkez": round(float(ak.merkez[1][i]), 2), "yanlis_merkez": round(float(ak.merkez[0][i]), 2),
              "uzaklik_katkisi": round(float(katki[i]), 2)}
             for i, (k, v, zz) in enumerate(zip(OZELLIKLER, f, z))]
    bol.append({"baslik": "5 · Learned scorer (core; a model that has not seen that day)",
                "formul": r"P=\mathrm{softmax}\!\left(\frac{g(\mathbf z)}{T}\right),\quad U=\mathrm{clip}\!\left(\frac{d-q_{95}}{q_{99.9}-q_{95}},0,1\right),"
                          r"\quad d=\min_k\sqrt{(\mathbf z-\boldsymbol\mu_k)^\top\Sigma^{-1}(\mathbf z-\boldsymbol\mu_k)}",
                "ozet": f"The 12 features are standardized (z); the model ({P0['model'].tur}) gives the real/false probability; the Mahalanobis distance measures how much it "
                        f"resembles what was seen in training. Most influential features: " + ", ".join(OZELLIKLER[i] for i in sira) + ".",
                "degerler": deger, "tablo": tablo,
                "yorum": ("Asymmetric novelty on: the excess of 'tayf_kesir' in the real-burst direction was not counted as novelty (beyond training range)."
                          if r.get("sinir_asimi") else "Bucket rule: UNKNOWN if the UNKNOWN share exceeds the largest known signature; otherwise candidate if score ≥ threshold.")})
    ad = {"aday": "a real-burst candidate according to the learned scorer", "bilinen": "most likely a false alarm according to the learned scorer",
          "BILINMIYOR": "not recognized by the learned scorer (outside the training distribution)"}[r["kova"]]
    return f"Off-catalogue; {ad} (P = {P[1]:.2f}, U = {r['bilinmiyor']:.2f}). Unverified — needs an independent observation."


def _parcacik_aciklama(t: dict, a: dict) -> dict:
    from moduller.parcacik import tumsek as T
    m, z, s = float(a["m"]), float(a["z"]), float(a["sigma_ln"])
    yakin = a.get("en_yakin_pdg") or min(T.PDG, key=lambda x: abs(math.log(T.PDG[x] / m)))
    bol = [{"baslik": "1 · Invariant mass", "formul": r"m^2=(E_1+E_2)^2-\lVert\mathbf p_1+\mathbf p_2\rVert^2",
            "ozet": "Two opposite-sign muons are combined relativistically; decays of the same particle pile up at the same mass.",
            "degerler": [{"ad": "bump mass", "deger": f"{m:.4f} GeV"}, {"ad": "width σ(ln m)", "deger": f"{s:.4f} (≈ %{100 * s:.1f})"}],
            "yorum": "The histogram is on an ln m grid: a resolution proportional to mass covers the same number of bins at every mass."},
           {"baslik": "2 · Bump significance", "formul": r"z=\frac{\sum_i k_i\,(n_i-b_i)}{\sqrt{\sum_i k_i^2\, b_i}}",
            "ozet": "The excess of counts over the background is summed with a Gaussian kernel k and divided by the Poisson noise.",
            "degerler": [{"ad": "z", "deger": f"{z:.1f}"}, {"ad": "amplitude A", "deger": f"{float(a['A']):.1f} events/bin"}],
            "yorum": "The threshold was chosen from null worlds made by mixing events (in which a resonance cannot exist)."},
           {"baslik": "3 · Signature comparison (PDG)", "formul": r"\Delta=\frac{m-m_{\mathrm{PDG}}}{m_{\mathrm{PDG}}}",
            "ozet": f"Nearest particle in the table {yakin} ({T.PDG[yakin]:.4f} GeV).",
            "degerler": [{"ad": "difference", "deger": f"%{100 * (m / T.PDG[yakin] - 1):+.2f}"}, {"ad": "most likely signature", "deger": a["imza"]},
                         {"ad": "probability", "deger": f"{float(a['olasilik']):.2f}"}, {"ad": "UNKNOWN share", "deger": f"{float(a['bilinmiyor']):.2f}"}],
            "yorum": "UNKNOWN always competes: if the bump model is inadequate (e.g. the radiative tail of J/ψ) the system says 'unknown' rather than give a wrong identity."}]
    es = a.get("katalog_eslesme")
    metin = (f"{es} resonance ({m:.3f} GeV, z = {z:.0f}); differs from the PDG value by %{100 * (m / T.PDG[es] - 1):+.2f}." if es in T.PDG else
             f"{m:.3f} GeV: a bump that cannot be tied confidently to any signature in the table (z = {z:.1f}); nearest {yakin}. The model may be inadequate.")
    return {"bolumler": bol, "karar": {"metin": metin}}
