"""81. dal — bütün zincir sınavı: A0 → A1 → çekirdek + tanı → A8 → A2 → kovalar → K4 için A7/A10 ve A5, tek komutla ve
76–80'in donmuş parametreleriyle. Hiçbir parametrenin görmediği taze dünyalarda (d5–d8, d17–d20) yanlış alarm oranı ve
yönetici kazancı yeniden sınanır. Ön kayıt docs/superpowers/specs/2026-12-11-zincir-sinav-onkayit.md.
Bağlı: gercek.kor_motor_75b (_is), zincir_bas (A0/A1), zincir_a8, zincir_a2, zincir_a7a10, zincir_a5.
Kullanım: py -I -X utf8 gercek/zincir_sinav.py tara [isci] | a5 [isci] | degerlendir | matlab
"""
from __future__ import annotations

import glob
import json
import math
import os
import re
import sys

import numpy as np

KOK = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, KOK)

CIKTI = os.path.join(KOK, "data", "zincir81")
TAZE = (5, 6, 7, 8, 17, 18, 19, 20)
TAZE_EKLE = (5, 6, 7, 8)
N_A5 = 24


def son_etiket(tespit: bool, kova: str) -> str:
    return "tespit" if tespit else kova[:2]


def isler(dosyalar: list[tuple[str, str]] | None = None) -> list[tuple]:
    """(tür, yol, ad, dünya | None): ileri tarama, taze tarama, taze ekleme."""
    if dosyalar is None:
        from gercek.lovell_deney import dosyalar as ds
        dosyalar = [(e["tam"], e["ad"]) for e in ds()]
    return ([("tara", y, a, None) for y, a in dosyalar] + [("tara", y, a, k) for y, a in dosyalar for k in TAZE]
            + [("ekle", y, a, k) for y, a in dosyalar for k in TAZE_EKLE])


def fisher_alt(a: int, n1: int, b: int, n2: int) -> float:
    """Tek yönlü Fisher: 1. grubun oranı 2.'den düşük mü? P(X ≤ a), X hipergeometrik (toplam başarı a + b)."""
    K, N = a + b, n1 + n2
    tum = math.comb(N, n1)
    return float(sum(math.comb(K, i) * math.comb(N - K, n1 - i) for i in range(max(0, n1 - (N - K)), a + 1)) / tum)


def kalibrasyon(n_T: int, n_F: int, pay: float = 0.5) -> float:
    from gercek.dunya_analiz import binom_cift_yonlu
    return float(binom_cift_yonlu(n_F, n_T + n_F, pay)) if n_T + n_F else 1.0


# ---------------------------------------------------------------- tarama (75b işi, değiştirilmeden)

def _yol(a) -> str:
    tur, _, ad, k = a
    return os.path.join(CIKTI, "is", f"{tur}_{ad}_{'ileri' if k is None else k}")


def tara(isci: int = 6) -> int:
    import multiprocessing
    from concurrent.futures import ProcessPoolExecutor
    from gercek.kor_motor_75b import _is
    from gercek.zincir_bas import kabul
    for v in ("OMP_NUM_THREADS", "MKL_NUM_THREADS", "OPENBLAS_NUM_THREADS"):
        os.environ[v] = "1"
    os.makedirs(os.path.join(CIKTI, "is"), exist_ok=True)
    I = isler()
    a0 = os.path.join(CIKTI, "a0_once.json")
    if not os.path.isfile(a0):
        K = {a[2]: kabul(a[1]) for a in I if a[0] == "tara" and a[3] is None}
        json.dump({k: {"kabul": v["kabul"], "neden": v["neden"], "sha256": v.get("sha256")} for k, v in K.items()},
                  open(a0, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    kabul_ok = {k for k, v in json.load(open(a0, encoding="utf-8")).items() if v["kabul"]}
    kalan = [a for a in I if a[2] in kabul_ok and not os.path.isfile(_yol(a) + ".json")]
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


# ---------------------------------------------------------------- zincir kararları

def _yukle(desen: str) -> list[tuple[str, int | None, dict, int]]:
    """(dosya, dünya, kayıt, resim sırası) — data/zincir81/is."""
    out = []
    for f in sorted(glob.glob(os.path.join(CIKTI, "is", desen))):
        m = re.match(r"^(tara|ekle)_(.+)_(\d+|ileri)\.json$", os.path.basename(f))
        for i, r in enumerate(json.load(open(f, encoding="utf-8"))["kayit"]):
            out.append((m.group(2), None if m.group(3) == "ileri" else int(m.group(3)), r, i))
    return out


def baglam() -> dict:
    """Donmuş parametreler: L, maske, A8 penceresi (yeniden hesaplanır ve kayıtla karşılaştırılır), blok sınıfları,
    78 eşikleri, 79 s0/d0."""
    from gercek.f4_standart import _ortak, maske, satirlar as f4
    from gercek.zincir_a2 import RISK_DUNYA, _is_kayit, blok_riski, siniflar
    sureler, liste, _ = _ortak()
    ar = maske([r for r in f4() if r["kaynak"] == "aday"], sureler)
    L = json.load(open(os.path.join(KOK, "data", "tam_motor75", "on_tablo.json"), encoding="utf-8"))
    z77 = json.load(open(os.path.join(KOK, "data", "zincir77", "sonuc.json"), encoding="utf-8"))
    z78 = json.load(open(os.path.join(KOK, "data", "zincir78", "sonuc.json"), encoding="utf-8"))
    z79 = json.load(open(os.path.join(KOK, "data", "zincir79", "sonuc.json"), encoding="utf-8"))
    dunya = [(f, r["t_s"]) for f, k, r in _is_kayit("tara_*.json") if k in RISK_DUNYA]
    return {"sureler": sureler, "liste": liste["sinama"], "ar": ar, "L": L, "pen": tuple(z77["pencere"]),
            "sinif": siniflar(blok_riski(dunya, sureler, ar)), "z78": z78["kol"], "s0": z79["s0"], "d0": z79["d0"]}


def kararlar(B: dict, dosya: str, r: dict, dm_anahtar: str = "dm", puan_anahtar: str = "snr") -> dict:
    """Bir aday için zincir kararları: H1 (A8 penceresiyle), sınıf, Y_E/Y_S yönetici ve küresel geçişleri, son etiket."""
    from gercek.kor_motor_75b import karar
    from gercek.zincir_a2 import _blok
    from gercek.zincir_a8 import kimlik_yeniden
    dm, p = r.get(dm_anahtar), r.get(puan_anahtar)
    if dm is None or p is None:
        return {"bulundu": False}
    c = B["sinif"].get((dosya, _blok(r["t_s"])), 0)
    h1 = karar(kimlik_yeniden(r["testler"], dm, B["pen"]), B["L"], True) == "H1"
    E, S = B["z78"]["Y_E"], B["z78"]["Y_S"]
    o = {"bulundu": True, "sinif": c, "h1": h1,
         "E": h1 and p >= E["esik"][c], "E_kuresel": h1 and p >= E["kuresel_esik"],
         "S": p >= S["esik"][c], "S_kuresel": p >= S["kuresel_esik"]}
    o["etiket"] = son_etiket(o["E"], r["kova"])
    return o


# ---------------------------------------------------------------- A5 (taze K4)

def a5_bolgeleri() -> list[dict]:
    K = [(f, k, r["t_s"]) for f, k, r, _ in _yukle("tara_*.json") if k is not None and r["kova"].startswith("K4")]
    K = sorted(K, key=lambda x: (x[0], x[1], x[2]))[:N_A5]
    return [{"kume": "taze", "dosya": f, "dunya": k, "t_s": t, "tur": None, "tohum": None} for f, k, t in K]


def a5_calistir(isci: int = 4) -> int:
    from concurrent.futures import ProcessPoolExecutor
    from gercek import zincir_a5 as A5
    for v in ("OMP_NUM_THREADS", "MKL_NUM_THREADS", "OPENBLAS_NUM_THREADS"):
        os.environ[v] = "1"
    A5.CIKTI = CIKTI
    B = a5_bolgeleri()
    n = 0
    with ProcessPoolExecutor(isci, initializer=_a5_kur) as ex:
        for oo in ex.map(A5.bolge_isi, [(b, "sey") for b in B]):
            n += len(oo)
            print(f"{n}/{4 * len(B)} {oo[0]['bolge']['dosya']} d{oo[0]['bolge']['dunya']} "
                  f"{[(o['sablon'], round(o['p'], 4)) for o in oo]}", flush=True)
    return n


def _a5_kur():
    from gercek import zincir_a5 as A5
    A5.CIKTI = CIKTI


# ---------------------------------------------------------------- değerlendirme

def degerlendir() -> dict:
    from gercek.dunya_analiz import icinde, maskeli_sure
    from gercek.standart_72 import TOL_S
    from gercek.zincir_a2 import mcnemar
    from gercek.zincir_a7a10 import oneri_say, uye_tanimla
    from gercek.zincir_a5 import ANAHTAR
    from gercek.zincir_bas import kilit
    B = baglam()
    acik = lambda f, t: not icinde(t, B["ar"][f])  # noqa: E731
    o: dict = {"kapilar": {}}

    # Z1a: ileri tarama 75b ile aynı
    from gercek.zincir_bas import ayni_adaylar
    fark = []
    for f in sorted(glob.glob(os.path.join(CIKTI, "is", "tara_*_ileri.json"))):
        a = json.load(open(f, encoding="utf-8"))["kayit"]
        b = json.load(open(os.path.join(KOK, "data", "kor75b", "is", os.path.basename(f)), encoding="utf-8"))["kayit"]
        if not ayni_adaylar(a, b):
            fark.append(os.path.basename(f))

    # ileri son rapor
    ileri = [(f, r, kararlar(B, f, r)) for f, k, r, _ in _yukle("tara_*_ileri.json")]
    def bulunan(anahtar):
        return int(sum(any(d[anahtar] and f == s["dosya"] and abs(r["t_s"] - s["t_s"]) <= TOL_S for f, r, d in ileri)
                       for s in B["liste"]))
    nE, nS = bulunan("E"), bulunan("S")
    k4_ileri = sum(1 for f, r, d in ileri if d["etiket"] == "K4")
    o["ileri"] = {"aday": len(ileri), "Y_E": nE, "Y_S": nS, "K4": k4_ileri, "fark_75b": fark}
    o["kapilar"]["Z1"] = {"fark_dosya": len(fark), "Y_E": nE, "Y_S": nS, "K4": k4_ileri,
                          "karar": "TUTTU" if not fark and nE == 24 and nS == 24 and k4_ileri == 1 else "TUTMADI"}

    # taze: aşımlar
    taze = [(f, k, r, i, kararlar(B, f, r)) for f, k, r, i in _yukle("tara_*.json") if k is not None]
    sure = sum(maskeli_sure(s, B["ar"][f]) for f, s in B["sureler"].items()) / 3600
    asim = {}
    for kol, ad in (("Y_E", "E"), ("Y_S", "S")):
        nF = sum(1 for f, k, r, i, d in taze if d[ad] and acik(f, r["t_s"]))
        nFk = sum(1 for f, k, r, i, d in taze if d[ad + "_kuresel"] and acik(f, r["t_s"]))
        nT = B["z78"][kol]["T_ustu"]
        asim[kol] = {"n_T": nT, "n_F": nF, "n_F_kuresel": nFk, "P": kalibrasyon(nT, nF),
                     "P_kuresel": kalibrasyon(B["z78"][kol]["T_ustu_kuresel"], nFk)}
    o["taze_asim"] = asim
    o["kapilar"]["Z2"] = {**{k: {"n_T": v["n_T"], "n_F": v["n_F"], "P": v["P"]} for k, v in asim.items()},
                          "sure_saat": sure * len(TAZE),
                          "karar": "TUTTU" if min(v["P"] for v in asim.values()) >= 0.01 else "TUTMADI"}

    # taze eklemeler
    E = [(f, k, r, kararlar(B, f, r, "dm_bulunan", "snr_bulunan")) for f, k, r, _ in _yukle("ekle_*.json")]
    n_den = sum(json.load(open(p, encoding="utf-8"))["deneme"] for p in glob.glob(os.path.join(CIKTI, "is", "ekle_*.json")))
    yS = np.array([d.get("S", False) for *_, d in E], bool)
    yK = np.array([d.get("S_kuresel", False) for *_, d in E], bool)
    yE = np.array([d.get("E", False) for *_, d in E], bool)
    P3a = float(mcnemar(yK, yS))
    a78 = B["z78"]["Y_S"]
    P3b = fisher_alt(int(yS.sum()), len(E), int(a78["ayri_yonetici"]), int(a78["ayri_n"]))
    o["taze_ekleme"] = {"deneme": n_den, "bulunan_cekirdek": len(E), "Y_S_yonetici": int(yS.sum()),
                        "Y_S_kuresel": int(yK.sum()), "yalniz_yonetici": int(np.sum(yS & ~yK)),
                        "yalniz_kuresel": int(np.sum(yK & ~yS)), "Y_E_yonetici": int(yE.sum()),
                        "ayri_78": [a78["ayri_yonetici"], a78["ayri_n"]]}
    o["kapilar"]["Z3a"] = {"yalniz_yonetici": int(np.sum(yS & ~yK)), "yalniz_kuresel": int(np.sum(yK & ~yS)), "P": P3a,
                           "karar": "TUTTU" if P3a < 0.05 else "TUTMADI"}
    o["kapilar"]["Z3b"] = {"taze": [int(yS.sum()), len(E)], "ayri_78": [a78["ayri_yonetici"], a78["ayri_n"]], "P": P3b,
                           "karar": "TUTTU" if P3b >= 0.01 else "TUTMADI"}

    # Z4: hesap tutma, korunum, A0/A1
    from collections import Counter
    tum = [d for *_, d in ileri] + [d for *_, d in taze]
    et = Counter(d["etiket"] for d in tum)
    kor = max(max(np.atleast_1d(json.load(open(p, encoding="utf-8"))["korunum"]).tolist() or [0.0])
              for p in glob.glob(os.path.join(CIKTI, "is", "*.json")))       # tarama listesi ve A5 tek değer
    a0 = json.load(open(os.path.join(CIKTI, "a0_once.json"), encoding="utf-8"))
    from gercek.lovell_deney import dosyalar
    yol = {e["ad"]: e["tam"] for e in dosyalar()}
    sha_ayni = sum(kilit(yol[k]) == v["sha256"] for k, v in a0.items() if v["kabul"])
    n_kabul = sum(v["kabul"] for v in a0.values())
    o["etiketler"] = {"ileri": dict(Counter(d["etiket"] for *_, d in ileri)), "taze": dict(Counter(d["etiket"] for *_, d in taze))}
    o["kapilar"]["Z4"] = {"aday": len(tum), "etiket_toplam": sum(et.values()), "korunum": kor, "a0_kabul": n_kabul,
                          "sha_ayni": sha_ayni,
                          "karar": "TUTTU" if sum(et.values()) == len(tum) and kor < 1e-9 and n_kabul == 31
                          and sha_ayni == 31 else "TUTMADI"}

    # Z5a: A7/A10 (taze K4)
    U = []
    for f, k, r, i, d in taze:
        if d["etiket"] == "K4":
            X = np.load(_yol(("tara", None, f, k)) + ".npy", mmap_mode="r")
            u = uye_tanimla(np.asarray(X[i][0], float))
            U.append(((f, k), u["tanimlayici"], u["puan"]))
    n_oneri = oneri_say(U, B["s0"], B["d0"])
    o["kapilar"]["Z5a"] = {"K4_taze": len(U), "oneri": n_oneri, "karar": "TUTTU" if n_oneri == 0 else "TUTMADI"}

    # Z5b: A5
    R: dict = {}
    for p in glob.glob(os.path.join(CIKTI, "is", "sey_taze_*.json")):
        j = json.load(open(p, encoding="utf-8"))
        b = j["bolge"]
        R.setdefault((b["dosya"], b["dunya"], b["t_s"]), {})[j["sablon"]] = j
    R = {k: v for k, v in R.items() if len(v) == 4}
    n5 = len(R)
    y5 = sum(any(v[a]["kabul"] for a in ANAHTAR) for v in R.values())
    from gercek.zincir_a5 import ikiterim_ust
    P5 = ikiterim_ust(y5, n5, 0.05) if n5 else float("nan")
    kor5 = max((v[a]["korunum"] for v in R.values() for a in ANAHTAR), default=0.0)
    o["a5"] = {k[0] + f" d{k[1]} t={k[2]}": {a: v[a]["p"] for a in ANAHTAR} for k, v in R.items()}
    o["kapilar"]["Z5b"] = {"bolge": n5, "kabul_bolge": y5, "P": P5, "korunum": kor5,
                           "karar": "TUTTU" if n5 and P5 >= 0.01 else ("BEKLIYOR" if not n5 else "TUTMADI")}
    os.makedirs(CIKTI, exist_ok=True)
    json.dump(o, open(os.path.join(CIKTI, "sonuc.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1, default=float)
    return o


def matlab_girdisi(hedef: str | None = None) -> str:
    """matlab/zincir81_capraz.m girdisi:
    taze.csv [açık (maske dışı), sınıf, h1, puan] (taze tarama adayları); esik.csv [Y_E 3 sınıf eşiği, Y_E küresel,
    Y_S 3 sınıf eşiği, Y_S küresel, n_T(Y_E), n_T(Y_S)]; ekle.csv [sınıf, h1, puan] (çekirdeğin bulduğu taze eklemeler);
    a5.csv [bölge no, şablon, kazanç, 80 sıfır kazancı]; etiket.csv [etiket kodu (0 tespit, 1–4 K1–K4)];
    beklenen_py.csv [n_F E, n_F S, P2 E, P2 S, yalnız yön., yalnız küresel, P3a, S yakalanan, n ekleme, P3b, A5 kabul
    bölge, A5 n, P5, tespit, K1, K2, K3, K4]."""
    from gercek.dunya_analiz import icinde
    o = json.load(open(os.path.join(CIKTI, "sonuc.json"), encoding="utf-8"))
    B = baglam()
    h = hedef or os.path.join(CIKTI, "matlab")
    os.makedirs(h, exist_ok=True)
    T = []
    for f, k, r, _ in _yukle("tara_*.json"):
        if k is None:
            continue
        d = kararlar(B, f, r)
        T.append([0 if icinde(r["t_s"], B["ar"][f]) else 1, d["sinif"], int(d["h1"]), r["snr"]])
    np.savetxt(os.path.join(h, "taze.csv"), T, delimiter=",", fmt="%.17g")
    Z = B["z78"]
    np.savetxt(os.path.join(h, "esik.csv"), [[*Z["Y_E"]["esik"], Z["Y_E"]["kuresel_esik"], *Z["Y_S"]["esik"],
                                             Z["Y_S"]["kuresel_esik"], Z["Y_E"]["T_ustu"], Z["Y_S"]["T_ustu"],
                                             Z["Y_S"]["ayri_yonetici"], Z["Y_S"]["ayri_n"]]], delimiter=",", fmt="%.17g")
    Ek = []
    for f, k, r, _ in _yukle("ekle_*.json"):
        d = kararlar(B, f, r, "dm_bulunan", "snr_bulunan")
        if d["bulundu"]:
            Ek.append([d["sinif"], int(d["h1"]), r["snr_bulunan"]])
    np.savetxt(os.path.join(h, "ekle.csv"), Ek, delimiter=",", fmt="%.17g")
    from gercek.zincir_a5 import ANAHTAR
    A, no = [], {}
    for p in sorted(glob.glob(os.path.join(CIKTI, "is", "sey_taze_*.json"))):
        j = json.load(open(p, encoding="utf-8"))
        key = (j["bolge"]["dosya"], j["bolge"]["dunya"], j["bolge"]["t_s"])
        no.setdefault(key, len(no) + 1)
        A.append([no[key], ANAHTAR.index(j["sablon"]) + 1, j["kazanc"], *j["bos"]])
    np.savetxt(os.path.join(h, "a5.csv"), A or np.zeros((0, 83)), delimiter=",", fmt="%.17g")
    kod = {"tespit": 0, "K1": 1, "K2": 2, "K3": 3, "K4": 4}
    et = [kod[kararlar(B, f, r)["etiket"]] for f, k, r, _ in _yukle("tara_*.json")]
    np.savetxt(os.path.join(h, "etiket.csv"), np.array(et)[:, None], delimiter=",", fmt="%d")
    k = o["kapilar"]
    from collections import Counter
    c = Counter(et)
    np.savetxt(os.path.join(h, "beklenen_py.csv"), [[k["Z2"]["Y_E"]["n_F"], k["Z2"]["Y_S"]["n_F"], k["Z2"]["Y_E"]["P"],
                                                    k["Z2"]["Y_S"]["P"], k["Z3a"]["yalniz_yonetici"],
                                                    k["Z3a"]["yalniz_kuresel"], k["Z3a"]["P"], k["Z3b"]["taze"][0],
                                                    k["Z3b"]["taze"][1], k["Z3b"]["P"], k["Z5b"]["kabul_bolge"],
                                                    k["Z5b"]["bolge"], k["Z5b"]["P"], *[c.get(i, 0) for i in range(5)]]],
               delimiter=",", fmt="%.17g")
    return h


if __name__ == "__main__":
    kip = sys.argv[1] if len(sys.argv) > 1 else "degerlendir"
    if kip == "tara":
        print(tara(int(sys.argv[2]) if len(sys.argv) > 2 else 6))
    elif kip == "a5":
        print(a5_calistir(int(sys.argv[2]) if len(sys.argv) > 2 else 4))
    elif kip == "degerlendir":
        print(json.dumps(degerlendir(), ensure_ascii=False, indent=1, default=float))
    elif kip == "matlab":
        print(matlab_girdisi())
