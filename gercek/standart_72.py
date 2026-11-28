"""72. dal (ön kayıt docs/superpowers/specs/2026-11-28-standart-araclar-2-onkayit.md): yöntemleri (ağ N, S/N kuralı S, FETCH F,
temizlik sonrası Heimdall + FETCH H) taze sıfır dünyalarda (eşik d33–d40, denetim d41–d44) eşit yanlış alarmda karşılaştırır.
Yerel kısım: motorun yeni dünya taraması (gercek.lovell_ag._is), ağ puanı (gercek.ag_numpy), Colab girdisi; değerlendirme.
Bağlı: gercek (lovell_ag, ag_numpy, f4_standart, lovell_deney, dunya_analiz, siniflandirici, yalniz_dm), data/lovell.
"""
from __future__ import annotations

import csv
import json
import os
import sys

if __package__ in (None, ""):
    sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import numpy as np

KOK = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CIKTI = os.path.join(KOK, "data", "standart72")
T_DUNYA = tuple(range(33, 41))
C_DUNYA = tuple(range(41, 45))
YENI = T_DUNYA + C_DUNYA


def rol(k: int) -> str:
    return "ileri" if k == -1 else ("T" if k in T_DUNYA else ("C" if k in C_DUNYA else "diger"))


TABAN, OLCEK = 96.0, 16.0                 # 8 bit temiz dosya: değer = clip(round(96 + 16·x), 0, 255) (ön kayıt)


def nicemle(x: np.ndarray) -> np.ndarray:
    return np.clip(np.round(TABAN + OLCEK * np.asarray(x, np.float64)), 0, 255).astype(np.uint8)


def nicemle_geri(q: np.ndarray) -> np.ndarray:
    return (np.asarray(q, np.float64) - TABAN) / OLCEK


def tsamp_degistir(baslik: bytes, tsamp: float) -> bytes:
    """SIGPROC başlığında tsamp (double) değerini değiştirir; başlığın öteki baytları aynen kalır."""
    import struct
    i = baslik.index(b"tsamp") + len(b"tsamp")
    return baslik[:i] + struct.pack("<d", tsamp) + baslik[i + 8:]


BASAMAKLAR = ("ham", "maske", "norm", "norm_svd")   # 74. dal merdiveni L0–L3


def temiz_dosya(yol: str, dunya: int | None, hedef: str, basamak: str = "norm_svd") -> str:
    """Motorun zinciri (gercek.lovell_ag._is ile aynı): 3 seyreltme, parça başına sağlam normalleştirme, dünya permütasyonu,
    Gram-SVD temizlik (etkin olmayan kanal 0) → 8 bit filterbank, örnekleme 3 × tsamp. Her parçanın kendi 8 s'i yazılır
    (son parça sonuna kadar). Kanal sırası dosyanınkiyle aynı (Lovell: foff < 0, kanal 0 en yüksek frekans).
    basamak (74. dal): "ham" seyreltilmiş veri, dünya permütasyonu, 8 bite yuvarlama; "maske" ayrıca etkin olmayan kanallar
    etkin değerlerin ortancası; "norm" sağlam normalleştirme (etkin olmayan 0), temizlik yok; "norm_svd" yukarıdaki tam zincir."""
    from gercek.dunya import permutasyon
    from gercek.lovell import kanal_indir
    from gercek.lovell_ag import DM_ARALIK, _temizle
    from gercek.pencere_lovell import hazirla
    from gercek.tarama import PARCA_S, normallestir, ortusme_ornek, seyrelt
    d, geo, u = hazirla(yol)
    assert u["kanal_kat"] == 1 and not d.ters, "yalnız tam kanal çözünürlüğü ve azalan frekans"
    sey = u["seyreltme"]
    kendi = int(round(PARCA_S / geo.tsamp_s))
    ovl = ortusme_ornek(geo, DM_ARALIK)
    n_top = d.n_ornek // sey
    cikti = np.full((n_top, d.n_kanal), int(TABAN), np.uint8)
    bas = 0
    while bas < n_top:
        n = min(kendi + ovl, n_top - bas)
        if n < 64:
            break
        x = seyrelt(kanal_indir(d.parca(bas * sey, n * sey).astype(np.float64), u["kanal_kat"]), sey)
        z, m = normallestir(x)
        orta = float(np.median(x[m])) if np.any(m) else 0.0
        if dunya is not None:
            p = permutasyon(z.shape[0], np.flatnonzero(m), int(dunya), True)
            z, m, x = z[p], m[p], x[p]
        son = n_top if bas + kendi >= n_top else bas + kendi
        if basamak == "norm_svd":
            q = nicemle(_temizle(z, m, geo)[:, :son - bas])
        elif basamak == "norm":
            q = nicemle(np.where(m[:, None], z, 0.0)[:, :son - bas])
        elif basamak in ("ham", "maske"):
            xx = np.where(m[:, None], x, orta) if basamak == "maske" else x
            q = np.clip(np.round(xx[:, :son - bas]), 0, 255).astype(np.uint8)
        else:
            raise ValueError(basamak)
        cikti[bas:son] = q.T
        bas += kendi
    with open(yol, "rb") as f:
        b = f.read(d.baslik_bayt)
    with open(hedef, "wb") as f:
        f.write(tsamp_degistir(b, geo.tsamp_s))
        cikti.tofile(f)
    return hedef


def temiz_is(arg: tuple) -> str:
    """Colab süreç havuzu için (paket içinde olmalı): (kaynak, dünya; -1 = ileri, hedef[, basamak]) → temiz dosya (varsa
    yeniden yazmaz)."""
    kaynak, k, hedef = arg[:3]
    basamak = arg[3] if len(arg) > 3 else "norm_svd"
    if not os.path.isfile(hedef):
        temiz_dosya(kaynak, None if k == -1 else k, hedef + ".yarim", basamak=basamak)
        os.replace(hedef + ".yarim", hedef)
    return hedef


def isler() -> list[tuple]:
    from gercek.lovell_deney import dosyalar
    return [("tara", e["tam"], e["ad"], k) for e in dosyalar() for k in YENI]


def _yol(a) -> str:
    return os.path.join(CIKTI, "is", f"{a[2]}_{a[3]}")


def tara(isci: int = 6) -> int:
    """Yeni dünyalarda motor taraması; iş başına .json + .npy (kaldığı yerden devam). Dönen: yapılan iş sayısı."""
    import multiprocessing
    from concurrent.futures import ProcessPoolExecutor
    from gercek.lovell_ag import _is
    for k in ("OMP_NUM_THREADS", "MKL_NUM_THREADS", "OPENBLAS_NUM_THREADS"):
        os.environ[k] = "1"
    os.makedirs(os.path.join(CIKTI, "is"), exist_ok=True)
    kalan = [a for a in isler() if not os.path.isfile(_yol(a) + ".json")]
    with ProcessPoolExecutor(isci, mp_context=multiprocessing.get_context("spawn")) as ex:
        for j, (a, r) in enumerate(zip(kalan, ex.map(_is, kalan))):
            np.save(_yol(a) + ".npy", np.stack([k["X"] for k in r["kayit"]]).astype(np.float16) if r["kayit"]
                    else np.zeros((0, 2, 64, 64), np.float16))
            with open(_yol(a) + ".json", "w", encoding="utf-8") as f:
                json.dump([{k: v for k, v in x.items() if k != "X"} for x in r["kayit"]], f, default=float)
            print(f"{j + 1}/{len(kalan)} {a[2]} d{a[3]}: {len(r['kayit'])}", flush=True)
    return len(kalan)


def topla() -> str:
    """İş çıktıları → data/standart72/yeni.npz (meta + ağ puanı pN). Resimler float16 kaydedildiği gibi puanlanır
    (eski dünyalardaki resimler de float16'dan puanlanmıştı)."""
    from gercek.ag_numpy import pA
    from gercek.lovell_deney import bolustur, dosyalar
    on, _ = bolustur(dosyalar())
    on_ad = {e["ad"] for e in on}
    X, meta = [], {k: [] for k in ("dosya", "dunya", "t_s", "dm", "w_s", "snr", "grup")}
    for a in isler():
        with open(_yol(a) + ".json", encoding="utf-8") as f:
            ks = [k for k in json.load(f) if k["kaynak"] == "aday"]
        x = np.load(_yol(a) + ".npy")
        assert len(x) == len(ks), a
        X.append(x)
        for k in ks:
            for c, v in (("dosya", a[2]), ("dunya", a[3]), ("t_s", k["t_s"]), ("dm", k["dm"]), ("w_s", k["w_s"]),
                         ("snr", k["snr"]), ("grup", "on" if a[2] in on_ad else "sinama")):
                meta[c].append(v)
    X = np.concatenate(X) if X else np.zeros((0, 2, 64, 64), np.float16)
    hedef = os.path.join(CIKTI, "yeni.npz")
    np.savez_compressed(hedef, pN=pA(X), **{k: np.array(v) for k, v in meta.items()})
    return hedef


def hazirla() -> str:
    """Colab girdisi: data/standart72/adaylar.csv (yeni dünyalardaki motor adayları; F yöntemi için) ve dosyalar.json."""
    Y = np.load(os.path.join(CIKTI, "yeni.npz"))
    with open(os.path.join(CIKTI, "adaylar.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["idx", "dosya", "dunya", "t_s", "dm", "w_s", "snr"])
        for i in range(len(Y["t_s"])):
            w.writerow([i, Y["dosya"][i], int(Y["dunya"][i]), float(Y["t_s"][i]), float(Y["dm"][i]), float(Y["w_s"][i]),
                        float(Y["snr"][i])])
        for r in csv.DictReader(open(os.path.join(KOK, "data", "f4", "adaylar.csv"), encoding="utf-8")):
            if r["rol"] == "ileri":                       # ileri motor adayları (F4 ile aynı); F'nin ileri puanları
                w.writerow(["f" + r["idx"], r["dosya"], -1, r["t_s"], r["dm"], r["w_s"], r["snr"]])
    import shutil
    shutil.copyfile(os.path.join(KOK, "data", "f4", "dosyalar.json"), os.path.join(CIKTI, "dosyalar.json"))
    return CIKTI


TOL_S = 0.05
KIMLIK = (540.0, 600.0)                    # kaynağın DM kimlik penceresi; dışı yan bant (fiziksel boş, betimleyici)


def yontem(rows: list[dict], liste: list[dict], sureler: dict, ar: dict, n_T: int = 8, n_C: int = 4,
           esik_rolleri: tuple = ("T",)) -> dict:
    """Bir yöntem (ön kayıt): eşik esik_rolleri dünyalarında saatte 1 (siniflandirici.puan_esigi, maskeli saat); T ve C üstü
    sayımlar, kalibrasyon P (C payı, iki yönlü binom); liste darbeleri ±(0.05 s + yarım kutu). rows: dosya, rol (T/C/ileri),
    t_s, puan, yg (yarım kutu s), dm."""
    from gercek.dunya_analiz import binom_cift_yonlu, icinde, maskeli_sure
    from gercek.siniflandirici import puan_esigi
    acik = lambda r: not icinde(r["t_s"], ar[r["dosya"]])
    tum = sum(maskeli_sure(s, ar[f]) for f, s in sureler.items()) / 3600
    saat = {"T": tum * n_T, "C": tum * n_C}
    e_saat = sum(saat[k] for k in esik_rolleri)
    p_e = np.array([r["puan"] for r in rows if r["rol"] in esik_rolleri and acik(r)], float)
    esik = puan_esigi(p_e, e_saat, 1.0)
    kT = sum(1 for r in rows if r["rol"] == "T" and acik(r) and r["puan"] >= esik)
    kC = sum(1 for r in rows if r["rol"] == "C" and acik(r) and r["puan"] >= esik)
    ileri = [r for r in rows if r["rol"] == "ileri"]
    eslesir = lambda r, b: r["dosya"] == b["dosya"] and abs(r["t_s"] - b["t_s"]) <= TOL_S + r.get("yg", 0.0)
    bul = np.array([any(r["puan"] >= esik and eslesir(r, b) for r in ileri) for b in liste], bool)
    p_kal = binom_cift_yonlu(kC, kT + kC, saat["C"] / (saat["T"] + saat["C"])) if kT + kC else 1.0
    return {"esik": float(esik), "T_ustu": kT, "C_ustu": kC, "T_saat": saat["T"], "C_saat": saat["C"],
            "p_kalibrasyon": float(p_kal), "bulunan": int(bul.sum()), "n": int(bul.size), "_bul": bul}


def yan_bant(rows: list[dict], esik: float, tum_liste: list[dict], sureler: dict, ar: dict, n_T: int = 8) -> dict:
    """Fiziksel boş (betimleyici): ileri veride eşik üstü, maske dışı, hiçbir liste darbesiyle eşleşmeyen, DM'i kimlik
    penceresi dışında adaylar; T dünyalarının yan bant hızından beklenen sayıyla (Garwood aralığı)."""
    from cekirdek.kalibrasyon_denetci import poisson_araligi
    from gercek.dunya_analiz import icinde, maskeli_sure
    acik = lambda r: not icinde(r["t_s"], ar[r["dosya"]])
    yan = lambda r: not (KIMLIK[0] <= r["dm"] <= KIMLIK[1])
    tum = sum(maskeli_sure(s, ar[f]) for f, s in sureler.items()) / 3600
    kT = sum(1 for r in rows if r["rol"] == "T" and acik(r) and r["puan"] >= esik and yan(r))
    k = sum(1 for r in rows if r["rol"] == "ileri" and acik(r) and r["puan"] >= esik and yan(r)
            and not any(r["dosya"] == b["dosya"] and abs(r["t_s"] - b["t_s"]) <= TOL_S + r.get("yg", 0.0) for b in tum_liste))
    lo, hi = poisson_araligi(k)
    return {"ileri_yan_bant": k, "aralik": [lo, hi], "beklenen_T": kT / (tum * n_T) * tum, "ileri_saat": tum}


def karsilastir(n_bul: np.ndarray, o_bul: np.ndarray) -> dict:
    """N ile öteki yöntem: tek yönlü kesin McNemar (N çok bulur) ve iki yönlü."""
    from gercek.geri_bulma import mcnemar_tek_yonlu
    from gercek.yalniz_dm import mcnemar_iki_yonlu
    b, c = int(np.sum(n_bul & ~o_bul)), int(np.sum(o_bul & ~n_bul))
    return {"yalniz_N": b, "yalniz_oteki": c, "P_tek": mcnemar_tek_yonlu(o_bul, n_bul), "P_cift": mcnemar_iki_yonlu(b, c)}


def satirlar_yontemler() -> dict:
    """Dört yöntemin satırları (ön kayıt): N (pN/pA), S (S/N), F (FETCH model sütunları), H (temiz Heimdall + FETCH)."""
    from gercek.f4_standart import satirlar
    eski = [r for r in satirlar() if r["kaynak"] == "aday" and r["rol"] == "ileri"]
    Y = np.load(os.path.join(CIKTI, "yeni.npz"))
    yeni = [{"dosya": str(Y["dosya"][i]), "rol": rol(int(Y["dunya"][i])), "t_s": float(Y["t_s"][i]), "dm": float(Y["dm"][i]),
             "snr": float(Y["snr"][i]), "pN": float(Y["pN"][i]), "idx": str(i)} for i in range(len(Y["t_s"]))]
    ileri = [{"dosya": r["dosya"], "rol": "ileri", "t_s": r["t_s"], "dm": r["dm"], "snr": r["snr"], "pN": r["pA"],
              "idx": "f" + str(r["idx"])} for r in eski]
    motor = yeni + ileri
    out = {"N": [dict(r, puan=r["pN"]) for r in motor], "S": [dict(r, puan=r["snr"]) for r in motor]}
    fp = os.path.join(CIKTI, "s72_F.csv")
    if os.path.exists(fp):
        F = {r["idx"]: r for r in csv.DictReader(open(fp, encoding="utf-8"))}
        modeller = [m for m in "abcdefghijk" if F and m in next(iter(F.values()))]
        for m in modeller:
            out[f"F_{m}"] = [dict(r, puan=float(F[r["idx"]][m])) for r in motor if r["idx"] in F]
    hp = os.path.join(CIKTI, "s72_H.csv")
    if os.path.exists(hp):
        H = list(csv.DictReader(open(hp, encoding="utf-8")))
        modeller = [m for m in "abcdefghijk" if H and m in H[0]]
        TS = 768e-6                                  # temiz dosyanın örneklemesi (3 × 256 µs)
        for m in modeller:
            out[f"H_{m}"] = [{"dosya": r["dosya"], "rol": rol(int(r["dunya"])), "t_s": float(r["t_s"]), "dm": float(r["dm"]),
                              "puan": float(r[m]), "yg": float(r["genislik"]) * TS / 2} for r in H]
    return out


def degerlendir() -> dict:
    """Ön kayıtlı kapılar (K1–K4, G1–G3) ve betimleyiciler → data/standart72/sonuc.json."""
    from gercek.f4_standart import _ortak, maske, satirlar
    sureler, liste, _ = _ortak()
    ar = maske([r for r in satirlar() if r["kaynak"] == "aday"], sureler)
    tum_liste = liste["sinama"] + liste["on"]
    Y = satirlar_yontemler()
    out = {"yontem": {}, "kapilar": {}}
    for ad, rows in Y.items():
        out["yontem"][ad] = {}
        for g in ("sinama", "on"):
            d = yontem(rows, liste[g], sureler, ar)
            d12 = yontem(rows, liste[g], sureler, ar, esik_rolleri=("T", "C"))
            out["yontem"][ad][g] = {**{k: v for k, v in d.items() if k != "_bul"}, "_bul": d["_bul"].tolist(),
                                    "TC_esik": {k: v for k, v in d12.items() if k != "_bul"},
                                    "TC_bul": d12["_bul"].tolist()}
        out["yontem"][ad]["yan_bant"] = yan_bant(rows, out["yontem"][ad]["sinama"]["esik"], tum_liste, sureler, ar)
    s = {ad: out["yontem"][ad]["sinama"] for ad in Y}
    for no, ad in (("K1", "N"), ("K2", "S"), ("K3", "F_a"), ("K4", "H_a")):
        if ad in s:
            out["kapilar"][no] = {"yontem": ad, "P": s[ad]["p_kalibrasyon"],
                                  "karar": "TUTTU" if s[ad]["p_kalibrasyon"] >= 0.01 else "TUTMADI"}
    for no, ad in (("G1", "S"), ("G2", "F_a"), ("G3", "H_a")):
        if ad in s:
            k = karsilastir(np.array(s["N"]["_bul"]), np.array(s[ad]["_bul"]))
            out["kapilar"][no] = {"oteki": ad, **k, "karar": "TUTTU" if k["P_tek"] < 0.05 else "TUTMADI"}
    out["ciftler_TC"] = {ad: karsilastir(np.array(s["N"]["TC_bul"]), np.array(s[ad]["TC_bul"])) for ad in Y if ad != "N"}
    with open(os.path.join(CIKTI, "sonuc.json"), "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=1, default=float)
    return out


def matlab_girdisi(hedef: str | None = None) -> str:
    """MATLAB çapraz denetimi (matlab/standart72_capraz.m) girdisi: N/S/F_a/H_a.csv satırları [rol (1 T, 2 C, 3 ileri),
    açık (maske dışı), dosya no, t_s, puan, yarım kutu s], liste.csv (sınama: dosya no, t_s), parametre.csv (bir dünyanın
    maskeli saati), beklenen_py.csv (eşik, bulunan, T_ustu, C_ustu, yalnız N, yalnız öteki, tek yönlü McNemar P,
    kalibrasyon P; N satırında McNemar sütunları 0 ve 1)."""
    from gercek.dunya_analiz import icinde, maskeli_sure
    from gercek.f4_standart import _ortak, maske, satirlar
    hedef = hedef or os.path.join(CIKTI, "matlab")
    os.makedirs(hedef, exist_ok=True)
    sureler, liste, _ = _ortak()
    ar = maske([r for r in satirlar() if r["kaynak"] == "aday"], sureler)
    no = {f: i + 1 for i, f in enumerate(sorted(sureler))}
    Y = satirlar_yontemler()
    kod = {"T": 1, "C": 2, "ileri": 3}
    bek, n_bul = [], None
    for ad in ("N", "S", "F_a", "H_a"):
        rows = [r for r in Y[ad] if r["rol"] in kod]
        np.savetxt(os.path.join(hedef, f"{ad}.csv"), [[kod[r["rol"]], 0 if icinde(r["t_s"], ar[r["dosya"]]) else 1,
                   no[r["dosya"]], r["t_s"], r["puan"], r.get("yg", 0.0)] for r in rows], delimiter=",", fmt="%.17g")
        d = yontem(rows, liste["sinama"], sureler, ar)
        if n_bul is None:
            n_bul, k = d["_bul"], {"yalniz_N": 0, "yalniz_oteki": 0, "P_tek": 1.0}
        else:
            k = karsilastir(n_bul, d["_bul"])
        bek.append([d["esik"], d["bulunan"], d["T_ustu"], d["C_ustu"], k["yalniz_N"], k["yalniz_oteki"], k["P_tek"],
                    d["p_kalibrasyon"]])
    np.savetxt(os.path.join(hedef, "beklenen_py.csv"), bek, delimiter=",", fmt="%.17g")
    np.savetxt(os.path.join(hedef, "liste.csv"), [[no[b["dosya"]], b["t_s"]] for b in liste["sinama"]], delimiter=",",
               fmt="%.17g")
    np.savetxt(os.path.join(hedef, "parametre.csv"), [[sum(maskeli_sure(s, ar[f]) for f, s in sureler.items()) / 3600]],
               delimiter=",", fmt="%.17g")
    return hedef


if __name__ == "__main__":
    kip = sys.argv[1] if len(sys.argv) > 1 else "tara"
    if kip == "tara":
        print(tara(int(sys.argv[2]) if len(sys.argv) > 2 else 6))
    elif kip == "topla":
        print(topla())
    elif kip == "hazirla":
        print(hazirla())
    elif kip == "degerlendir":
        o = degerlendir()
        print(json.dumps(o["kapilar"], ensure_ascii=False, indent=1, default=float))
    elif kip == "matlab":
        print(matlab_girdisi())
