"""75b (ön kayıt docs/superpowers/specs/2026-12-10-kor-motor-75b-onkayit.md): kör bütün motor (tanı kimlik testi olmadan) ve
motorun kendi temizlediği Lovell resimleriyle ince ayar görmüş ağ. Yerel: değerlendirme taraması (75a hattı + tanı testleri),
eğitim dünyaları d25–d32 (adaylar + eklemeler), Colab girdisi; değerlendirme ve MATLAB girdisi.
Bağlı: gercek.tam_motor_75 (parca_E), gercek.lovell_tani (_gozlem), gercek.standart_72 (yontem), gercek.ag_numpy.
"""
from __future__ import annotations

import json
import os
import sys

if __package__ in (None, ""):
    sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import numpy as np

KOK = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CIKTI = os.path.join(KOK, "data", "kor75b")
EGITIM_DUNYA = tuple(range(25, 31))
DOGRULAMA_DUNYA = (31, 32)
EKLEME_ADET = 6
TOHUM = 75
ESIK_75A, BULUNAN_75A = 6.911389924291013, 24


def egitim_rol(k: int) -> str:
    if k in EGITIM_DUNYA:
        return "egitim"
    if k in DOGRULAMA_DUNYA:
        return "dogrulama"
    raise ValueError(f"d{k} eğitim için ayrılmış değil")


# ---------------------------------------------------------------- tanı kararı (kimlikli / kimliksiz)

def karar(testler: dict, L: dict, kimlikli: bool) -> str:
    """Kayıtlı test sonuçlarından tanı kararı; kimliksiz kararda kimlik testi hiç sorulmaz."""
    from gercek.lovell_tani import _gozlem
    from gercek.tam_motor_75 import KIMLIK
    from moduller.rf.tani import tani
    t = dict(testler)
    if not kimlikli:
        t.pop("kimlik", None)
    return tani(_gozlem(t), KIMLIK if (kimlikli and "kimlik" in t) else None, L=L)["karar"]


def tutarlilik(d: dict) -> bool:
    """Yeni koşuda kimlikli E, 75a sonucunu birebir vermeli."""
    return float(d["esik"]) == ESIK_75A and int(d["bulunan"]) == BULUNAN_75A


def kollar(sat: list[dict], L: dict) -> dict:
    """E_k / E_kN / E_kN2: kimliksiz H1 kümesi (puan snr / pN / pN2); S_k: tanısız tümü (snr); E: kimlikli H1 (snr)."""
    kor = [r for r in sat if karar(r["testler"], L, False) == "H1"]
    kim = [r for r in sat if karar(r["testler"], L, True) == "H1"]
    out = {"E_k": [dict(r, puan=r["snr"]) for r in kor], "E_kN": [dict(r, puan=r["pN"]) for r in kor],
           "S_k": [dict(r, puan=r["snr"]) for r in sat], "E": [dict(r, puan=r["snr"]) for r in kim]}
    if all("pN2" in r for r in sat):
        out["E_kN2"] = [dict(r, puan=r["pN2"]) for r in kor]
        out["E_N2"] = [dict(r, puan=r["pN2"]) for r in kim]
    return out


# ---------------------------------------------------------------- ekleme (motor yolundan)

def ekle_parca(z, m, geo, merkez: int, dm: float, snr: float, L: dict | None = None):
    """Yapay darbe (40. dal deseni) eklenir, parça bütün motordan geçer; merkeze en yakın en güçlü aday → (resim, aday) ya
    da None."""
    from gercek import bilinmeyen_tur as BT
    from gercek.tam_motor_75 import parca_E
    m = np.asarray(m, bool)
    f = np.asarray(geo.f)
    P = BT._darbe(geo, m, int(merkez), float(dm), 0.002, float(np.mean(f[m])), 2 * float(np.ptp(f[m])), z.shape[1])
    P = P * (float(snr) / np.sqrt(np.sum(P ** 2)))
    r = parca_E(np.asarray(z, np.float64) + P, m, geo, L)
    ad = [a for a in r["adaylar"] if abs(a["t0_ornek"] + a["w_ornek"] / 2 - merkez) <= max(a["w_ornek"], 10)]
    if not ad:
        return None
    a = max(ad, key=lambda x: x["snr"])
    return a["X"], {**{k: v for k, v in a.items() if k != "X"}, "korunum": r["korunum"]}


# ---------------------------------------------------------------- işler

def egitim_isleri(dosyalar: list | None = None) -> list[tuple]:
    """("tara" | "ekle", yol, ad, dünya) yalnız d25–d32."""
    if dosyalar is None:
        from gercek.lovell_deney import dosyalar as ds
        dosyalar = [(e["tam"], e["ad"]) for e in ds()]
    else:
        dosyalar = [(d, os.path.basename(d)) for d in dosyalar]
    return [(tur, yol, ad, k) for tur in ("tara", "ekle") for yol, ad in dosyalar for k in (*EGITIM_DUNYA, *DOGRULAMA_DUNYA)]


def deger_isleri() -> list[tuple]:
    from gercek.tam_motor_75 import isler
    return [("tara", yol, ad, k) for yol, ad, k in isler()]


def _is(a) -> dict:
    from gercek import tam_motor_75 as T
    tur, yol, ad, k = a
    T.tablo_yukle(json.load(open(os.path.join(T.CIKTI, "on_tablo.json"), encoding="utf-8")))
    if tur == "tara":
        return T._is((yol, ad, k))
    from gercek.dunya import permutasyon
    from gercek.pencere_lovell import _oku, hazirla
    d, geo, u = hazirla(yol)
    kayit, kor = [], []
    for j in range(EKLEME_ADET):
        rng = np.random.default_rng([TOHUM, int(k), j, sum(map(ord, ad))])
        t = float(rng.uniform(4.5, d.sure_s - 4.5))
        dm = float(rng.uniform(455.0, 645.0))
        snr = float(np.exp(rng.uniform(np.log(6.0), np.log(30.0))))
        z, m = _oku(d, u, t - 4.0, 8.0)
        p = permutasyon(z.shape[0], np.flatnonzero(m), int(k), True)
        r = ekle_parca(z[p], m[p], geo, z.shape[1] // 2, dm, snr)
        if r is not None:
            X, c = r
            kor.append(c["korunum"])
            kayit.append({"t_s": t, "dm": dm, "snr": snr, "dm_bulunan": c["dm"], "snr_bulunan": c["snr"],
                          "karar": c["karar"], "testler": c["testler"], "kova": c["kova"], "bilinmiyor": c["bilinmiyor"],
                          "X": X})
    return {"kayit": kayit, "korunum": kor, "deneme": EKLEME_ADET}


def _yol(a) -> str:
    tur, _, ad, k = a
    return os.path.join(CIKTI, "is", f"{tur}_{ad}_{'ileri' if k is None else k}")


def tara(isci: int = 6) -> int:
    """Önce eğitim işleri (Colab'ı bekletmemek için), sonra değerlendirme. İş başına .json + .npy; kaldığı yerden sürer."""
    import multiprocessing
    from concurrent.futures import ProcessPoolExecutor
    from gercek import tam_motor_75 as T
    for v in ("OMP_NUM_THREADS", "MKL_NUM_THREADS", "OPENBLAS_NUM_THREADS"):
        os.environ[v] = "1"
    os.makedirs(os.path.join(CIKTI, "is"), exist_ok=True)
    assert os.path.isfile(os.path.join(T.CIKTI, "on_tablo.json")), "önce 75a on_tablo.json"
    kalan = [a for a in egitim_isleri() + deger_isleri() if not os.path.isfile(_yol(a) + ".json")]
    with ProcessPoolExecutor(isci, mp_context=multiprocessing.get_context("spawn")) as ex:
        for j, (a, r) in enumerate(zip(kalan, ex.map(_is, kalan))):
            np.save(_yol(a) + ".npy", np.stack([x["X"] for x in r["kayit"]]).astype(np.float16) if r["kayit"]
                    else np.zeros((0, 2, 64, 64), np.float16))
            with open(_yol(a) + ".json.yarim", "w", encoding="utf-8") as f:
                json.dump({**{k: v for k, v in r.items() if k != "kayit"},
                           "kayit": [{k: v for k, v in x.items() if k != "X"} for x in r["kayit"]]}, f, default=float)
            os.replace(_yol(a) + ".json.yarim", _yol(a) + ".json")
            print(f"{j + 1}/{len(kalan)} {a[0]} {a[2]} {a[3]}: {len(r['kayit'])}", flush=True)
    return len(kalan)


# ---------------------------------------------------------------- Colab girdisi ve ince ayarlı ağ puanı

def egitim_kumesi() -> str:
    """data/kor75b/egitim75b.npz: X (float16), sinif (1 ekleme, 0 aday), rol (egitim/dogrulama), dunya, dosya. Parlak
    maske altındaki dünya adayları (72. dal maskesi) dışarıda."""
    from gercek.dunya_analiz import icinde
    from gercek.f4_standart import _ortak, maske, satirlar as f4
    sureler, _, _ = _ortak()
    ar = maske([r for r in f4() if r["kaynak"] == "aday"], sureler)
    X, sinif, rol, dunya, dosya = [], [], [], [], []
    for a in egitim_isleri():
        J = json.load(open(_yol(a) + ".json", encoding="utf-8"))
        x = np.load(_yol(a) + ".npy")
        assert len(x) == len(J["kayit"]), a
        for i, c in enumerate(J["kayit"]):
            if a[0] == "tara" and icinde(c["t_s"], ar[a[2]]):
                continue
            X.append(x[i]); sinif.append(1 if a[0] == "ekle" else 0); rol.append(egitim_rol(a[3]))
            dunya.append(a[3]); dosya.append(a[2])
    hedef = os.path.join(CIKTI, "egitim75b.npz")
    np.savez_compressed(hedef, X=np.stack(X).astype(np.float16), sinif=np.array(sinif, np.int64), rol=np.array(rol),
                        dunya=np.array(dunya), dosya=np.array(dosya))
    return hedef


def pN2(X: np.ndarray) -> np.ndarray:
    """İnce ayarlı iki modelin olasılık ortalaması (pA ile aynı ön işleme); ağırlıklar data/model/agirlik_lovell75_*.npz."""
    from gercek.ag_numpy import GUNLER, logit, olasilik
    X = np.clip(np.nan_to_num(np.asarray(X, np.float32)), -50, 50)
    out = np.zeros(len(X))
    for g in GUNLER:
        W = dict(np.load(os.path.join(KOK, "data", "model", f"agirlik_lovell75_{g}.npz")))
        out += np.concatenate([olasilik(logit(W, X[i:i + 256]), float(W["T"])) for i in range(0, len(X), 256)] or [np.zeros(0)])
    return out / len(GUNLER)


# ---------------------------------------------------------------- değerlendirme

def satirlar() -> list[dict]:
    from gercek.ag_numpy import pA
    from gercek.standart_72 import rol
    sat, X = [], []
    for a in deger_isleri():
        J = json.load(open(_yol(a) + ".json", encoding="utf-8"))
        X.append(np.load(_yol(a) + ".npy"))
        for c in J["kayit"]:
            sat.append({"dosya": a[2], "rol": rol(-1 if a[3] is None else a[3]), "t_s": c["t_s"], "dm": c["dm"],
                        "snr": c["snr"], "testler": c["testler"], "kova": c["kova"], "bilinmiyor": c["bilinmiyor"]})
    X = np.concatenate(X)
    p1 = pA(X)
    p2 = pN2(X) if os.path.isfile(os.path.join(KOK, "data", "model", "agirlik_lovell75_57644.npz")) else None
    for i, r in enumerate(sat):
        r["pN"] = float(p1[i])
        if p2 is not None:
            r["pN2"] = float(p2[i])
    return sat


def korunum_hepsi() -> list[float]:
    out = []
    for a in egitim_isleri() + deger_isleri():
        out += json.load(open(_yol(a) + ".json", encoding="utf-8"))["korunum"]
    return out


def degerlendir() -> dict:
    from gercek.f4_standart import _ortak, maske, satirlar as f4
    from gercek.standart_72 import yontem
    from gercek.tam_motor_75 import g2
    sureler, liste, _ = _ortak()
    ar = maske([r for r in f4() if r["kaynak"] == "aday"], sureler)
    L = json.load(open(os.path.join(KOK, "data", "tam_motor75", "on_tablo.json"), encoding="utf-8"))
    K = kollar(satirlar(), L)
    out = {"kol": {}, "kapilar": {}}
    for ad, rows in K.items():
        d = yontem(rows, liste["sinama"], sureler, ar)
        out["kol"][ad] = {**{k: v for k, v in d.items() if k != "_bul"}, "_bul": d["_bul"].tolist(), "uygun": len(rows)}
    out["tutarlilik_75a"] = tutarlilik(out["kol"]["E"])
    kor = korunum_hepsi()
    out["kapilar"]["K"] = {"parca": len(kor), "en_buyuk_hata": max(kor), "karar": "TUTTU" if max(kor) < 1e-9 else "TUTMADI"}
    for ad in ("E_k", "E_kN", "E_kN2", "S_k"):
        if ad in out["kol"]:
            P = out["kol"][ad]["p_kalibrasyon"]
            out["kapilar"]["C_" + ad.replace("_", "")] = {"P": P, "karar": "TUTTU" if P >= 0.01 else "TUTMADI"}
    out["kapilar"]["G1"] = {"bulunan": out["kol"]["E_k"]["bulunan"],
                            "karar": "TUTTU" if out["kol"]["E_k"]["bulunan"] >= 23 else "TUTMADI"}
    if "E_kN2" in out["kol"]:
        out["kapilar"]["G2"] = g2(out["kol"]["E_kN"]["_bul"], out["kol"]["E_kN2"]["_bul"])
        out["kapilar"]["G3"] = {"bulunan": out["kol"]["E_kN2"]["bulunan"],
                                "karar": "TUTTU" if out["kol"]["E_kN2"]["bulunan"] >= 23 else "TUTMADI"}
    with open(os.path.join(CIKTI, "sonuc.json"), "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=1, default=float)
    return out


KOLLAR_MATLAB = ("E_k", "E_kN", "E_kN2", "S_k", "E")


def matlab_girdisi(hedef: str | None = None) -> str:
    """MATLAB çapraz denetimi (matlab/kor_motor75b_capraz.m) girdisi: her kol için {ad}.csv satırları [rol (1 T, 2 C,
    3 ileri), açık (maske dışı), dosya no, t_s, puan]; liste.csv, parametre.csv; beklenen_py.csv (kol başına eşik,
    bulunan, T_ustu, C_ustu, kalibrasyon P; son satır G2: yalnız E_kN2, yalnız E_kN, P, 0, 0)."""
    from gercek.dunya_analiz import icinde, maskeli_sure
    from gercek.f4_standart import _ortak, maske, satirlar as f4
    from gercek.standart_72 import yontem
    from gercek.tam_motor_75 import g2
    hedef = hedef or os.path.join(CIKTI, "matlab")
    os.makedirs(hedef, exist_ok=True)
    sureler, liste, _ = _ortak()
    ar = maske([r for r in f4() if r["kaynak"] == "aday"], sureler)
    no = {f: i + 1 for i, f in enumerate(sorted(sureler))}
    kod = {"T": 1, "C": 2, "ileri": 3}
    L = json.load(open(os.path.join(KOK, "data", "tam_motor75", "on_tablo.json"), encoding="utf-8"))
    K = kollar(satirlar(), L)
    bek, bul = [], {}
    for ad in KOLLAR_MATLAB:
        rows = [r for r in K[ad] if r["rol"] in kod]
        np.savetxt(os.path.join(hedef, f"{ad}.csv"), [[kod[r["rol"]], 0 if icinde(r["t_s"], ar[r["dosya"]]) else 1,
                   no[r["dosya"]], r["t_s"], r["puan"]] for r in rows], delimiter=",", fmt="%.17g")
        d = yontem(rows, liste["sinama"], sureler, ar)
        bul[ad] = d["_bul"]
        bek.append([d["esik"], d["bulunan"], d["T_ustu"], d["C_ustu"], d["p_kalibrasyon"]])
    k = g2(bul["E_kN"], bul["E_kN2"])
    bek.append([k["yalniz_EN"], k["yalniz_N"], k["P"], 0, 0])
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
    elif kip == "egitim":
        print(egitim_kumesi())
    elif kip == "degerlendir":
        o = degerlendir()
        print(json.dumps({"tutarlilik_75a": o["tutarlilik_75a"], **o["kapilar"]}, ensure_ascii=False, indent=1, default=float))
    elif kip == "matlab":
        print(matlab_girdisi())
