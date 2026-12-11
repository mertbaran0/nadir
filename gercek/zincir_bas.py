"""76. dal — zincirin başı: bir dosya motora girmeden önce A0 tanıma (kayıt defteri yarışması), A0 tür profili (başlık
alanlarının veriyle denetimi), okuyucu geometrisinin başlıkla karşılaştırılması ve A1 kilidi (orijinal dosyanın SHA-256'sı
işten önce ve sonra). Tanınmayan ya da çelişkili veri işlenmez, tahmin yapılmaz. Ön kayıt
docs/superpowers/specs/2026-12-10-zincir-a0-onkayit.md. Bağlı: moduller.kayit, cekirdek.tur_profili, cekirdek.zarf,
gercek.pencere_lovell, gercek.tam_motor_75. Kullanım: py -I -X utf8 gercek/zincir_bas.py degerlendir
"""
from __future__ import annotations

import json
import os
import struct
import sys
import tempfile

import numpy as np

KOK = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, KOK)

CIKTI = os.path.join(KOK, "data", "zincir76")
_KD = None


def _kayit():
    global _KD
    if _KD is None:
        from moduller.kayit import varsayilan_kayit
        _KD = varsayilan_kayit()
    return _KD


def kilit(yol: str) -> str:
    from cekirdek.zarf import sha256_file
    return sha256_file(yol)


def kilit_ayni(yol: str, once: str) -> bool:
    return kilit(yol) == once


def geometri_uyumu(alanlar: dict, tsamp_s: float, f_mhz) -> dict:
    """Okuyucunun kullandığı geometri (tsamp, kanal frekansları) profilin başlık alanlarıyla aynı mı?"""
    f = np.asarray(f_mhz, float)
    n = int(alanlar["nchans"][0])
    sorun = []
    if not np.isclose(float(alanlar["tsamp"][0]), tsamp_s, rtol=1e-12, atol=0):
        sorun.append(f"tsamp: başlık {alanlar['tsamp'][0]}, okuyucu {tsamp_s}")
    if f.size != n:
        sorun.append(f"nchans: başlık {n}, okuyucu {f.size}")
    else:
        bek = float(alanlar["fch1"][0]) + float(alanlar["foff"][0]) * np.arange(n)
        if not np.allclose(np.sort(f), np.sort(bek), rtol=0, atol=1e-6):
            sorun.append("frekans tablosu başlıktaki fch1/foff ile uyuşmuyor")
    return {"uyumlu": not sorun, "sorun": sorun}


def kabul(yol: str) -> dict:
    """Zincirin başı. Döner: kabul (bool), neden, modul, profil, geometri, sha256."""
    from cekirdek.tur_profili import profil
    kd = _kayit()
    try:
        p = profil(kd, yol)
    except Exception as e:                       # profil çıkarılamayan veri işlenmez
        return {"kabul": False, "neden": f"celiskili: profil çıkarılamadı ({type(e).__name__}: {e})", "modul": None}
    if p["modul"] is None:
        return {"kabul": False, "neden": f"bilinmiyor ({p['tanima']})", "modul": None, "profil": p}
    if p["modul"] != "rf":
        return {"kabul": False, "neden": f"bilinmiyor: bu zincir rf modülü için, tanınan {p['modul']}", "modul": p["modul"],
                "profil": p}
    cel = {k: v for k, v in p["alanlar"].items() if v[1] == "celiskili"}
    if cel:
        return {"kabul": False, "neden": "celiskili alan: " + "; ".join(f"{k} ({v[2]})" for k, v in cel.items()),
                "modul": "rf", "profil": p}
    from moduller.rf.okuyucu import FilDosyasi
    d = FilDosyasi(yol)
    g = geometri_uyumu(p["alanlar"], d.geometri.tsamp_s, d.geometri.f_mhz)
    if not g["uyumlu"]:
        return {"kabul": False, "neden": "celiskili geometri: " + "; ".join(g["sorun"]), "modul": "rf", "profil": p,
                "geometri": g}
    return {"kabul": True, "neden": "rf; çelişki yok", "modul": "rf", "profil": p, "geometri": g, "sha256": kilit(yol)}


# ---------------------------------------------------------------- tuzaklar (geçici klasörde; orijinale dokunmaz)

def tuzak_nchans(kaynak: str, hedef: str, yeni: int, n_bayt: int = 8 << 20) -> str:
    """Lovell dosyasının ilk n_bayt'ının kopyası; başlıktaki nchans değeri değiştirilir."""
    with open(kaynak, "rb") as f:
        b = bytearray(f.read(n_bayt))
    anahtar = struct.pack("<i", 6) + b"nchans"
    i = bytes(b).find(anahtar)
    if i < 0:
        raise ValueError("nchans alanı bulunamadı")
    j = i + len(anahtar)
    b[j:j + 4] = struct.pack("<i", int(yeni))
    with open(hedef, "wb") as f:
        f.write(bytes(b))
    return hedef


def tuzaklar(d: str, lovell: str) -> list[tuple[str, str]]:
    p1 = os.path.join(d, "rastgele.fil")
    with open(p1, "wb") as f:
        f.write(np.random.default_rng(76).integers(0, 256, 200000, dtype=np.uint8).tobytes())
    p2 = tuzak_nchans(lovell, os.path.join(d, "nchans801.fil"), 801)
    p3 = os.path.join(d, "a.json")
    with open(p3, "w", encoding="utf-8") as f:
        json.dump({"tur": "deneme"}, f)
    return [("rastgele .fil", p1), ("nchans 801", p2), ("json", p3)]


# ---------------------------------------------------------------- değerlendirme

ALANLAR = ("t_s", "dm", "snr", "karar", "kova")


def ayni_adaylar(a: list[dict], b: list[dict]) -> bool:
    if len(a) != len(b):
        return False
    anahtar = lambda r: tuple(r[k] for k in ALANLAR)  # noqa: E731
    return sorted(map(anahtar, a)) == sorted(map(anahtar, b))


def _75a_ileri(ad: str) -> list[dict]:
    from gercek.tam_motor_75 import CIKTI as C75
    with open(os.path.join(C75, "is", f"{ad}_ileri.json"), encoding="utf-8") as f:
        return json.load(f)["kayit"]


def _is(e: dict) -> dict:
    """Bir dosya: zincir başı → (kabul ise) 75a ileri işi → kilit tekrar → 75a kaydıyla karşılaştırma."""
    from gercek.tam_motor_75 import _is as is75
    k = kabul(e["tam"])
    out = {"ad": e["ad"], "kabul": k["kabul"], "neden": k["neden"], "modul": k.get("modul"),
           "alanlar": k.get("profil", {}).get("alanlar", {}), "sha_once": k.get("sha256")}
    if not k["kabul"]:
        return out
    r = is75((e["tam"], e["ad"], None))
    kay = [{kk: v for kk, v in c.items() if kk != "X"} for c in r["kayit"]]
    out.update(sha_sonra=kilit(e["tam"]), n_aday=len(kay), ayni_75a=ayni_adaylar(kay, _75a_ileri(e["ad"])),
               korunum=max(r["korunum"]) if r["korunum"] else 0.0)
    return out


def degerlendir(isci: int = 6) -> dict:
    from concurrent.futures import ProcessPoolExecutor
    from gercek.lovell_deney import dosyalar
    for k in ("OMP_NUM_THREADS", "MKL_NUM_THREADS", "OPENBLAS_NUM_THREADS"):
        os.environ[k] = "1"
    D = dosyalar()
    with ProcessPoolExecutor(isci) as ex:
        sat = list(ex.map(_is, D))
    with tempfile.TemporaryDirectory() as td:
        tz = [{"tuzak": ad, **{k: v for k, v in kabul(p).items() if k in ("kabul", "neden")}}
              for ad, p in tuzaklar(td, D[0]["tam"])]
    kab = [s for s in sat if s["kabul"]]
    o = {"satirlar": sat, "tuzaklar": tz, "kapilar": {
        "Z1": {"rf": sum(s["modul"] == "rf" for s in sat), "n": len(sat)},
        "Z2": {"celiskisiz": len(kab), "n": len(sat)},
        "Z3": {"ayni_sha": sum(s.get("sha_sonra") == s.get("sha_once") for s in kab), "n": len(sat)},
        "Z4": {"ayni_75a": sum(bool(s.get("ayni_75a")) for s in kab), "n": len(sat)},
        "Z5": {"islenmeyen": sum(not t["kabul"] for t in tz), "n": len(tz)}}}
    for ad, kp in o["kapilar"].items():
        kp["karar"] = "TUTTU" if list(kp.values())[0] == kp["n"] else "TUTMADI"
    os.makedirs(CIKTI, exist_ok=True)
    with open(os.path.join(CIKTI, "sonuc.json"), "w", encoding="utf-8") as f:
        json.dump(o, f, ensure_ascii=False, indent=1, default=str)
    return o


def matlab_girdisi(hedef: str | None = None) -> str:
    """MATLAB çapraz denetimi (matlab/zincir76_capraz.m): her dosyanın ilk 4 MB'ı (u8.bin), nchans; beklenen: n-8..n+8
    katlama istatistikleri ve oran (Python moduller.rf.denetim.kanal_periyodu ile aynı formül)."""
    from gercek.lovell_deney import dosyalar
    from moduller.rf.denetim import KATLAMA_BAYT, fil_bas_oku
    hedef = hedef or os.path.join(CIKTI, "matlab")
    os.makedirs(hedef, exist_ok=True)
    bek = []
    for i, e in enumerate(dosyalar()):
        h, ham, _ = fil_bas_oku(e["tam"])
        n = int(h["nchans"])
        ham[:KATLAMA_BAYT].tofile(os.path.join(hedef, f"d{i + 1:02d}.bin"))
        x = np.asarray(ham, float).ravel()[:KATLAMA_BAYT]
        st = []
        for p in range(n - 8, n + 9):
            k = x.size // p
            y = x[:k * p].reshape(k, p)
            st.append(float(np.var(y.mean(0)) / max(np.var(y) / k, 1e-300)))
        oran = st[8] / max(st[7], st[9], 1e-300)
        bek.append([n, oran] + st)
    np.savetxt(os.path.join(hedef, "beklenen_py.csv"), bek, delimiter=",", fmt="%.17g")
    return hedef


if __name__ == "__main__":
    kip = sys.argv[1] if len(sys.argv) > 1 else "degerlendir"
    if kip == "degerlendir":
        o = degerlendir(int(sys.argv[2]) if len(sys.argv) > 2 else 6)
        print(json.dumps({"kapilar": o["kapilar"], "tuzaklar": o["tuzaklar"]}, ensure_ascii=False, indent=1))
    elif kip == "matlab":
        print(matlab_girdisi())
