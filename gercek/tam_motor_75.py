"""75a (ön kayıt docs/superpowers/specs/2026-12-09-tam-motor-75-onkayit.md): bütün motorun Lovell sınavı. Her 8 s parça
çekirdek döngüsünden (moduller.rf.parca_cekirdek: SVD zemin, aday darbeler, korunum, BİLİNMİYOR yarışı, kova) ve yalnız "on"
grubundan kurulan ayırıcı tanıdan geçer; tanının H1 dediği adaylar 72. dalın eşit yanlış alarm kuralıyla yarışır (E: S/N,
E_N: dondurulmuş ağ). Bağlı: moduller.rf (parca_cekirdek, tani), gercek (standart_72, lovell_ag, lovell_tani, f4_standart).
"""
from __future__ import annotations

import json
import os
import sys

if __package__ in (None, ""):
    sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import numpy as np

KOK = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CIKTI = os.path.join(KOK, "data", "tam_motor75")
KIMLIK = (540.0, 600.0)
TABLO_ADI = "lovell_on"
KORUNUM_SINIRI = 1e-9


# ---------------------------------------------------------------- tanı tablosu (yalnız "on" grubu)

def on_satirlari(etiketli: list[dict]) -> list[dict]:
    return [r for r in etiketli if r["grup"] == "on"]


def on_tablosu(etiketli: list[dict] | None = None) -> dict:
    """37. dal kayıtlarından (data/lovell/tani/sonuc.json) yalnız "on" grubuyla kurulan olabilirlik tablosu (L)."""
    from gercek.lovell_tani import tablo_kur
    if etiketli is None:
        etiketli = json.load(open(os.path.join(KOK, "data", "lovell", "tani", "sonuc.json"), encoding="utf-8"))["satirlar"]
    return tablo_kur(on_satirlari(etiketli))["L"]


def tablo_yukle(L: dict) -> None:
    """Tabloyu tanı modülüne TABLO_ADI ile tanıtır (TaniPuanlayici bu adla okur)."""
    from moduller.rf import tani
    tani._L[TABLO_ADI] = L


# ---------------------------------------------------------------- bir parça

def parca_E(z, m, geo, L: dict | None = None, sinir_fn=None) -> dict:
    """Parça → çekirdek döngüsü + tanı. Dönüş: adaylar (t0_ornek, w_ornek, dm, snr, karar, kova, bilinmiyor, X resmi),
    korunum (en büyük hata)."""
    from gercek.lovell_ag import goruntu_genel
    from moduller.rf.parca_cekirdek import parca_cekirdek
    from moduller.rf.tani import TaniPuanlayici
    if L is not None:
        tablo_yukle(L)
    m = np.asarray(m, bool)
    r = parca_cekirdek(z, m, geo, esik=6.0, puanlayici=TaniPuanlayici(KIMLIK, True, TABLO_ADI), sinir_fn=sinir_fn)
    t = np.where(m[:, None], r["temiz"], 0.0)
    out = []
    for a in r["adaylar"]:
        out.append({"t0_ornek": int(a["t0_ornek"]), "w_ornek": int(a["w_ornek"]), "dm": float(a["dm"]),
                    "snr": float(a["snr"]), "karar": a["tani"]["karar"], "kova": a["kova"], "testler": dict(a["tani"]["testler"]),
                    "bilinmiyor": float(a["dagilim"].get("BILINMIYOR", a["dagilim"].get("UNKNOWN", 0.0))),
                    "X": goruntu_genel(t, m, geo, a["dm"], int(round(a["t0_ornek"] + a["w_ornek"] / 2)), a["w_ornek"])})
    return {"adaylar": out, "korunum": float(r["korunum"]["en_buyuk_hata"])}


# ---------------------------------------------------------------- bir iş: dosya × dünya (lovell_ag._is ile aynı parçalama)

def _is(a) -> dict:
    """a = (yol, ad, dunya; None = ileri). Parçalama, dünya ve sınır testi lovell_ag._is / canli.parca_isle ile aynı."""
    from gercek.dunya import permutasyon
    from gercek.lovell import parca_indir
    from gercek.lovell_ag import DM_ARALIK
    from gercek.pencere_lovell import hazirla
    from gercek.tarama import PARCA_S, normallestir, ortusme_ornek, seyrelt
    yol, ad, dunya = a
    tablo_yukle(json.load(open(os.path.join(CIKTI, "on_tablo.json"), encoding="utf-8")))
    d, geo, u = hazirla(yol)
    kendi = int(round(PARCA_S / geo.tsamp_s))
    ovl = ortusme_ornek(geo, DM_ARALIK)
    n_top = d.n_ornek // u["seyreltme"]
    sure = d.sure_s
    kenar = int(round(0.010 / geo.tsamp_s))
    kayit, korunum = [], []
    bas = 0
    while bas < n_top:
        n = min(kendi + ovl, n_top - bas)
        if n < 64:
            break
        x = seyrelt(parca_indir(d, bas * u["seyreltme"], n * u["seyreltme"], u["kanal_kat"]), u["seyreltme"])
        z, m = normallestir(x)
        if dunya is not None:
            p = permutasyon(z.shape[0], np.flatnonzero(m), int(dunya), True)
            z, m = z[p], m[p]
        b0 = bas
        r = parca_E(z, m, geo, None, lambda t0: ((b0 + t0) * geo.tsamp_s <= 1.0
                                                  or sure - (b0 + t0) * geo.tsamp_s <= 1.0 or t0 <= kenar))
        korunum.append(r["korunum"])
        for c in r["adaylar"]:
            if 0 <= c["t0_ornek"] < kendi or (bas + kendi >= n_top and c["t0_ornek"] >= 0):
                kayit.append({**{k: v for k, v in c.items() if k not in ("t0_ornek", "w_ornek")},
                              "t_s": round((bas + c["t0_ornek"] + c["w_ornek"] / 2) * geo.tsamp_s, 4),
                              "w_s": c["w_ornek"] * geo.tsamp_s})
        bas += kendi
    return {"kayit": kayit, "korunum": korunum}


def isler() -> list[tuple]:
    from gercek.lovell_deney import dosyalar
    from gercek.standart_72 import YENI
    return [(e["tam"], e["ad"], k) for e in dosyalar() for k in (None, *YENI)]


def _yol(a) -> str:
    return os.path.join(CIKTI, "is", f"{a[1]}_{'ileri' if a[2] is None else a[2]}")


def tara(isci: int = 6) -> int:
    """İş başına .json (meta + korunum) ve .npy (resimler, float16); kaldığı yerden sürer."""
    import multiprocessing
    from concurrent.futures import ProcessPoolExecutor
    for k in ("OMP_NUM_THREADS", "MKL_NUM_THREADS", "OPENBLAS_NUM_THREADS"):
        os.environ[k] = "1"
    os.makedirs(os.path.join(CIKTI, "is"), exist_ok=True)
    tp = os.path.join(CIKTI, "on_tablo.json")
    if not os.path.isfile(tp):
        json.dump(on_tablosu(), open(tp, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    kalan = [a for a in isler() if not os.path.isfile(_yol(a) + ".json")]
    with ProcessPoolExecutor(isci, mp_context=multiprocessing.get_context("spawn")) as ex:
        for j, (a, r) in enumerate(zip(kalan, ex.map(_is, kalan))):
            np.save(_yol(a) + ".npy", np.stack([k["X"] for k in r["kayit"]]).astype(np.float16) if r["kayit"]
                    else np.zeros((0, 2, 64, 64), np.float16))
            with open(_yol(a) + ".json.yarim", "w", encoding="utf-8") as f:
                json.dump({"kayit": [{k: v for k, v in x.items() if k != "X"} for x in r["kayit"]],
                           "korunum": r["korunum"]}, f, default=float)
            os.replace(_yol(a) + ".json.yarim", _yol(a) + ".json")
            print(f"{j + 1}/{len(kalan)} {a[1]} {a[2]}: {len(r['kayit'])} aday, "
                  f"{sum(x['karar'] == 'H1' for x in r['kayit'])} H1", flush=True)
    return len(kalan)


# ---------------------------------------------------------------- toplama ve değerlendirme

def topla() -> str:
    """İşler → data/tam_motor75/satirlar.npz (meta, karar, kova, ağ puanı pN)."""
    from gercek.ag_numpy import pA
    X, meta = [], {k: [] for k in ("dosya", "dunya", "t_s", "dm", "w_s", "snr", "karar", "kova", "bilinmiyor")}
    kor = []
    for a in isler():
        J = json.load(open(_yol(a) + ".json", encoding="utf-8"))
        x = np.load(_yol(a) + ".npy")
        assert len(x) == len(J["kayit"]), a
        X.append(x)
        kor += J["korunum"]
        for k in J["kayit"]:
            for c in meta:
                meta[c].append(a[1] if c == "dosya" else (-1 if a[2] is None else a[2]) if c == "dunya" else k[c])
    X = np.concatenate(X) if X else np.zeros((0, 2, 64, 64), np.float16)
    hedef = os.path.join(CIKTI, "satirlar.npz")
    np.savez_compressed(hedef, pN=pA(X), korunum=np.array(kor), **{k: np.array(v) for k, v in meta.items()})
    return hedef


def satirlar() -> list[dict]:
    from gercek.standart_72 import rol
    Y = np.load(os.path.join(CIKTI, "satirlar.npz"))
    return [{"dosya": str(Y["dosya"][i]), "rol": rol(int(Y["dunya"][i])), "dunya": int(Y["dunya"][i]),
             "t_s": float(Y["t_s"][i]), "dm": float(Y["dm"][i]), "snr": float(Y["snr"][i]), "pN": float(Y["pN"][i]),
             "karar": str(Y["karar"][i]), "kova": str(Y["kova"][i]), "bilinmiyor": float(Y["bilinmiyor"][i])}
            for i in range(len(Y["t_s"]))]


def kol_satirlari(sat: list[dict], anahtar: str) -> list[dict]:
    """Yalnız tanının H1 dediği adaylar yarışır; puan = sat[anahtar] (E: snr, E_N: pN)."""
    return [dict(r, puan=float(r[anahtar])) for r in sat if r["karar"] == "H1"]


def degerlendir_kol(rows, liste, sureler, ar) -> dict:
    """72. dalın kuralı aynen (gercek.standart_72.yontem): T dünyalarında saatte 1, C binom, ±0.05 s eşleşme."""
    from gercek.standart_72 import yontem
    return yontem(rows, liste, sureler, ar)


def g2(n_bul, en_bul) -> dict:
    """G2: E_N, N'den çok bulur (tek yönlü kesin McNemar)."""
    from gercek.geri_bulma import mcnemar_tek_yonlu
    n_bul, en_bul = np.asarray(n_bul, bool), np.asarray(en_bul, bool)
    P = mcnemar_tek_yonlu(n_bul, en_bul)
    return {"yalniz_EN": int(np.sum(en_bul & ~n_bul)), "yalniz_N": int(np.sum(n_bul & ~en_bul)), "P": float(P),
            "karar": "TUTTU" if P < 0.05 else "TUTMADI"}


def degerlendir() -> dict:
    """Ön kayıtlı kapılar K, C_E, C_EN, G1, G2 ve betimleyiciler → data/tam_motor75/sonuc.json."""
    from collections import Counter
    from gercek.dunya_analiz import icinde
    from gercek.f4_standart import _ortak, maske, satirlar as f4_satirlar
    sureler, liste, _ = _ortak()
    ar = maske([r for r in f4_satirlar() if r["kaynak"] == "aday"], sureler)    # 72. dalla aynı parlak maske
    Y = np.load(os.path.join(CIKTI, "satirlar.npz"))
    sat = satirlar()
    s72 = json.load(open(os.path.join(KOK, "data", "standart72", "sonuc.json"), encoding="utf-8"))["yontem"]
    out = {"kol": {}, "kapilar": {}, "betimleyici": {}}
    for ad, an in (("E", "snr"), ("E_N", "pN")):
        d = degerlendir_kol(kol_satirlari(sat, an), liste["sinama"], sureler, ar)
        out["kol"][ad] = {**{k: v for k, v in d.items() if k != "_bul"}, "_bul": d["_bul"].tolist()}
    kmax = float(np.max(Y["korunum"])) if Y["korunum"].size else 0.0
    out["kapilar"]["K"] = {"parca": int(Y["korunum"].size), "en_buyuk_hata": kmax,
                           "karar": "TUTTU" if kmax < KORUNUM_SINIRI else "TUTMADI"}
    for no, ad in (("C_E", "E"), ("C_EN", "E_N")):
        P = out["kol"][ad]["p_kalibrasyon"]
        out["kapilar"][no] = {"P": P, "T_ustu": out["kol"][ad]["T_ustu"], "C_ustu": out["kol"][ad]["C_ustu"],
                              "karar": "TUTTU" if P >= 0.01 else "TUTMADI"}
    nE = out["kol"]["E"]["bulunan"]
    out["kapilar"]["G1"] = {"bulunan": nE, "n": out["kol"]["E"]["n"], "karar": "TUTTU" if nE >= 23 else "TUTMADI"}
    out["kapilar"]["G2"] = g2(s72["N"]["sinama"]["_bul"], out["kol"]["E_N"]["_bul"])
    # betimleyiciler
    ileri = [r for r in sat if r["rol"] == "ileri"]
    dunya = [r for r in sat if r["rol"] in ("T", "C") and not icinde(r["t_s"], ar[r["dosya"]])]
    bE = np.array(out["kol"]["E"]["_bul"])
    out["betimleyici"] = {
        "ileri_kova": dict(Counter(r["kova"] for r in ileri)),
        "ileri_karar": dict(Counter(r["karar"] for r in ileri)),
        "ileri_bilinmiyor_ort": float(np.mean([r["bilinmiyor"] for r in ileri])) if ileri else None,
        "dunya_karar": dict(Counter(r["karar"] for r in dunya)),
        "dunya_elenen_pay": float(np.mean([r["karar"] != "H1" for r in dunya])) if dunya else None,
        "liste": [{"dosya": b["dosya"], "t_s": b["t_s"]} for b in liste["sinama"]],
        "E_ile": {o: {"yalniz_E": [i for i in range(len(bE)) if bE[i] and not s72[o]["sinama"]["_bul"][i]],
                      "yalniz_oteki": [i for i in range(len(bE)) if s72[o]["sinama"]["_bul"][i] and not bE[i]]}
                  for o in ("S", "H_a", "N")},
        "s72_bulunan": {o: s72[o]["sinama"]["bulunan"] for o in ("N", "S", "H_a")},
    }
    with open(os.path.join(CIKTI, "sonuc.json"), "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=1, default=float)
    return out


def matlab_girdisi(hedef: str | None = None) -> str:
    """MATLAB çapraz denetimi (matlab/tam_motor75_capraz.m) girdisi: E.csv ve E_N.csv satırları [rol (1 T, 2 C, 3 ileri),
    açık (maske dışı), dosya no, t_s, puan] (yalnız H1), liste.csv (sınama: dosya no, t_s), parametre.csv (bir dünyanın
    maskeli saati), N_bul.csv (72. dal N), beklenen_py.csv (E ve E_N: eşik, bulunan, T_ustu, C_ustu, kalibrasyon P;
    son satır G2: yalnız E_N, yalnız N, P, 0, 0)."""
    from gercek.dunya_analiz import icinde, maskeli_sure
    from gercek.f4_standart import _ortak, maske, satirlar as f4_satirlar
    hedef = hedef or os.path.join(CIKTI, "matlab")
    os.makedirs(hedef, exist_ok=True)
    sureler, liste, _ = _ortak()
    ar = maske([r for r in f4_satirlar() if r["kaynak"] == "aday"], sureler)
    no = {f: i + 1 for i, f in enumerate(sorted(sureler))}
    kod = {"T": 1, "C": 2, "ileri": 3}
    sat = satirlar()
    s72 = json.load(open(os.path.join(KOK, "data", "standart72", "sonuc.json"), encoding="utf-8"))["yontem"]
    bek, bul = [], {}
    for ad, an in (("E", "snr"), ("E_N", "pN")):
        rows = [r for r in kol_satirlari(sat, an) if r["rol"] in kod]
        np.savetxt(os.path.join(hedef, f"{ad}.csv"), [[kod[r["rol"]], 0 if icinde(r["t_s"], ar[r["dosya"]]) else 1,
                   no[r["dosya"]], r["t_s"], r["puan"]] for r in rows], delimiter=",", fmt="%.17g")
        d = degerlendir_kol(rows, liste["sinama"], sureler, ar)
        bul[ad] = d["_bul"]
        bek.append([d["esik"], d["bulunan"], d["T_ustu"], d["C_ustu"], d["p_kalibrasyon"]])
    k = g2(s72["N"]["sinama"]["_bul"], bul["E_N"])
    bek.append([k["yalniz_EN"], k["yalniz_N"], k["P"], 0, 0])
    np.savetxt(os.path.join(hedef, "beklenen_py.csv"), bek, delimiter=",", fmt="%.17g")
    np.savetxt(os.path.join(hedef, "N_bul.csv"), np.array(s72["N"]["sinama"]["_bul"], int), delimiter=",", fmt="%d")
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
    elif kip == "degerlendir":
        print(json.dumps(degerlendir()["kapilar"], ensure_ascii=False, indent=1, default=float))
    elif kip == "matlab":
        print(matlab_girdisi())
