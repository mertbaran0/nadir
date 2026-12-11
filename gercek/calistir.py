"""Tek komutluk giriş noktası: bir dosya kümesini bütün zincirden geçirir (A0 tanıma + kilit → A1/A8 kaynak → çekirdek döngüsü
+ tanı → parlak maske → A2 sınıflar ve donmuş eşikler → kovalar → K4 için A7/A10 terfi ve A5 fikir motoru) ve rapor yazar.
Yeni algoritma yok; 76–81. dalların değiştirilmemiş işlevlerini sırayla çağırır. Ön kayıt docs/superpowers/specs/2026-12-11-calistir-onkayit.md.
Kullanım: py -I -X utf8 gercek/calistir.py <dosya veya klasör>... [--cikti klasör] [--isci 6] [--fikirsiz]
"""
from __future__ import annotations

import json
import os
import sys

import numpy as np

KOK = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, KOK)

RISK_DUNYA = tuple(range(25, 33))
PARLAK_SNR, PARLAK_YARI_S = 15.0, 2.0
ETIKET = ("tespit", "K1", "K2", "K3", "K4")


# ---------------------------------------------------------------- değiştirilebilir adımlar (testte sahtesi konur)

def _kabul(yol: str) -> dict:
    from gercek.zincir_bas import kabul
    return kabul(yol)


def _bagla(yol: str) -> dict:
    """Kaynak bağlama (A8). FRB 20121102A'nın DM penceresi 77. dalın donmuş kaydından gelir (katalog ve 1 413 eklemeden
    yeniden hesaplanmaz; değer aynıdır, MATLAB'da denetlendi)."""
    from gercek import zincir_a8 as A8
    if "FRB 121102" not in A8._PEN:
        z = json.load(open(os.path.join(KOK, "data", "zincir77", "sonuc.json"), encoding="utf-8"))
        A8._PEN["FRB 121102"] = (z["pencere"][0], z["pencere"][1], z["delta"])
    return A8.dosya_bagla(yol)


def _tara_is(a) -> dict:
    from gercek.kor_motor_75b import _is
    return _is(a)


def _sure(yol: str) -> float:
    from moduller.rf.okuyucu import FilDosyasi
    return float(FilDosyasi(yol).sure_s)


def _karar(testler: dict, L: dict, kimlikli: bool) -> str:
    from gercek.kor_motor_75b import karar
    return karar(testler, L, kimlikli)


def _a5_kur(cikti: str, D: dict):
    from gercek import zincir_a5 as A5
    A5.CIKTI = cikti
    A5._dosyalar = lambda: D


def _fikir(bolgeler: list[dict], D: dict, cikti: str, isci: int) -> dict:
    """K4 bölgelerinde dört şablon (80 sıfır dünyalı kapı); döner: bölge sırası → karar şablonu ve kapılar."""
    from gercek import zincir_a5 as A5
    if not bolgeler:
        return {}
    if isci <= 0:
        _a5_kur(cikti, D)
        sonuc = [A5.bolge_isi((b, "sey")) for b in bolgeler]
    else:
        from concurrent.futures import ProcessPoolExecutor
        with ProcessPoolExecutor(isci, initializer=_a5_kur, initargs=(cikti, D)) as ex:
            sonuc = list(ex.map(A5.bolge_isi, [(b, "sey") for b in bolgeler]))
    out = {}
    for i, oo in enumerate(sonuc):
        oo = sorted(oo, key=lambda o: A5.ANAHTAR.index(o["sablon"]))
        k = A5.karar_sablonu(oo)
        out[i] = {"karar": k, "kapilar": [{"sablon": o["sablon"], "kabul": o["kabul"], "p": o["p"],
                                           "kazanc": o["kazanc"]} for o in oo]}
    return out


# ---------------------------------------------------------------- yardımcılar

def dosya_topla(girdiler: list[str]) -> dict:
    """Dosya ve klasörlerden .fil dosyaları: ad (uzantısız) → yol. Aynı ad iki kez gelirse hata."""
    D = {}
    for g in girdiler:
        yollar = [g] if os.path.isfile(g) else [os.path.join(k, f) for k, _, fs in os.walk(g) for f in fs]
        for y in sorted(yollar):
            if y.lower().endswith(".fil"):
                ad = os.path.splitext(os.path.basename(y))[0]
                if ad in D and os.path.abspath(D[ad]) != os.path.abspath(y):
                    raise ValueError(f"aynı ad iki dosyada: {ad}")
                D[ad] = y
    return D


def parlak_maske(ileri: dict, sureler: dict) -> dict:
    """Çekirdeğin ileri taramasında S/N ≥ 15 adayların ±2 s'si, dosya başına."""
    from gercek.dunya_analiz import araliklar
    return {f: araliklar([c["t_s"] for c in ileri.get(f, []) if c["snr"] >= PARLAK_SNR], s, PARLAK_YARI_S)
            for f, s in sureler.items()}


def _isler_calistir(isler: list[tuple], cikti: str, isci: int) -> dict:
    """Çekirdek işleri; her biri diske yazılır ve yeniden başlatılırsa atlanır. Döner: iş → kayıt (resim ayrı .npy)."""
    os.makedirs(os.path.join(cikti, "is"), exist_ok=True)
    yol = lambda a: os.path.join(cikti, "is", f"{a[2]}_{'ileri' if a[3] is None else a[3]}")  # noqa: E731
    kalan = [a for a in isler if not os.path.isfile(yol(a) + ".json")]

    def yaz(a, r):
        X = [x["X"] for x in r["kayit"]]
        np.save(yol(a) + ".npy", np.stack(X).astype(np.float16) if X else np.zeros((0, 2, 64, 64), np.float16))
        with open(yol(a) + ".json.yarim", "w", encoding="utf-8") as f:
            json.dump({**{k: v for k, v in r.items() if k != "kayit"},
                       "kayit": [{k: v for k, v in x.items() if k != "X"} for x in r["kayit"]]}, f, default=float)
        os.replace(yol(a) + ".json.yarim", yol(a) + ".json")

    if isci <= 0:
        for a in kalan:
            yaz(a, _tara_is(a))
    else:
        import multiprocessing
        from concurrent.futures import ProcessPoolExecutor
        for v in ("OMP_NUM_THREADS", "MKL_NUM_THREADS", "OPENBLAS_NUM_THREADS"):
            os.environ[v] = "1"
        with ProcessPoolExecutor(isci, mp_context=multiprocessing.get_context("spawn")) as ex:
            for j, (a, r) in enumerate(zip(kalan, ex.map(_tara_is, kalan))):
                yaz(a, r)
                print(f"çekirdek {j + 1}/{len(kalan)} {a[2]} {'ileri' if a[3] is None else 'd' + str(a[3])}: "
                      f"{len(r['kayit'])} aday", flush=True)
    return {a: json.load(open(yol(a) + ".json", encoding="utf-8")) | {"_npy": yol(a) + ".npy"} for a in isler}


def _donmus() -> dict:
    """Lovell'de kalibre edilmiş donmuş parametreler: tanı tablosu L, 78 eşikleri, 79 s0/d0."""
    J = lambda *p: json.load(open(os.path.join(KOK, "data", *p), encoding="utf-8"))  # noqa: E731
    return {"L": J("tam_motor75", "on_tablo.json"), "z78": J("zincir78", "sonuc.json")["kol"],
            "z79": J("zincir79", "sonuc.json")}


def _terfi(uyeler: list[dict], s0: float, d0: float) -> list[dict]:
    """K4 üyeleri arasında terfi önerileri (cekirdek.terfi, değiştirilmeden). K'dan az üyeyle öneri olamaz."""
    from gercek.zincir_a7a10 import K, uye_tanimla
    if len(uyeler) < K:
        return []
    from cekirdek.terfi import oneri
    T = []
    for u in uyeler:
        d = uye_tanimla(np.load(u["_npy"])[u["_i"]][0].astype(float))
        T.append(((u["dosya"], None), d["tanimlayici"], d["puan"]))
    return [{k: v for k, v in o.items()} for o in oneri(T, s0, d0, K)]


# ---------------------------------------------------------------- ana akış

def calistir(girdiler: list[str], cikti: str, isci: int = 6, fikir: bool = True) -> dict:
    from gercek.zincir_a2 import _blok, blok_riski, siniflar
    from gercek.zincir_a8 import kimlik_yeniden
    from gercek.zincir_sinav import son_etiket
    os.makedirs(cikti, exist_ok=True)
    D = dosya_topla(girdiler)
    R: dict = {"dosyalar": {}, "uyari": []}

    # A0: tanıma ve kilit; reddedilenler nedeniyle rapora girer
    kabul = {}
    for ad, y in D.items():
        k = _kabul(y)
        R["dosyalar"][ad] = {"yol": y, "kabul": bool(k["kabul"]), "neden": k["neden"], "sha256_once": k.get("sha256")}
        if k["kabul"]:
            kabul[ad] = y
    # A1/A8: kaynak ve DM penceresi
    for ad, y in kabul.items():
        b = _bagla(y)
        R["dosyalar"][ad].update({"kaynak": b.get("kaynak"), "bag_durum": b.get("durum"), "pencere": b.get("pencere"),
                                  "kol": "Y_E" if b.get("pencere") else "Y_S"})
    # çekirdek döngüsü: ileri veri ve risk dünyaları
    isler = [("tara", y, ad, k) for ad, y in kabul.items() for k in (None, *RISK_DUNYA)]
    S = _isler_calistir(isler, cikti, isci)
    ileri = {a[2]: S[a]["kayit"] for a in isler if a[3] is None}
    sureler = {ad: _sure(y) for ad, y in kabul.items()}
    kor = [float(v) for a in isler for v in np.atleast_1d(S[a].get("korunum", []))]
    # parlak maske ve A2 parça sınıfları (oturum içinde sıralanır)
    ar = parlak_maske(ileri, sureler)
    dunya = [(a[2], c["t_s"]) for a in isler if a[3] is not None for c in S[a]["kayit"]]
    sinif = siniflar(blok_riski(dunya, sureler, ar))
    P = _donmus()
    # kararlar ve son etiket
    k4 = []
    for ad in kabul:
        r = R["dosyalar"][ad]
        pen = r["pencere"]
        kol = P["z78"][r["kol"]]
        A = []
        for i, c in enumerate(ileri[ad]):
            sn = sinif.get((ad, _blok(c["t_s"])), 0)
            h1 = _karar(kimlik_yeniden(c["testler"], c["dm"], pen), P["L"], pen is not None) == "H1"
            gec = (h1 or r["kol"] == "Y_S") and c["snr"] >= kol["esik"][sn]
            a = {"t_s": c["t_s"], "dm": c["dm"], "snr": c["snr"], "kova": c["kova"], "sinif": int(sn), "h1": bool(h1),
                 "gecti": bool(gec), "kuresel_gecti": bool((h1 or r["kol"] == "Y_S") and c["snr"] >= kol["kuresel_esik"]),
                 "maskeli": any(x <= c["t_s"] <= y for x, y in ar[ad]), "etiket": son_etiket(gec, c["kova"])}
            A.append(a)
            if a["etiket"] == "K4":
                k4.append({"dosya": ad, "t_s": c["t_s"], "_i": i, "_npy": S[("tara", kabul[ad], ad, None)]["_npy"]})
        r.update({"adaylar": A, "maske": [list(x) for x in ar[ad]], "sure_s": sureler[ad]})
    # A7/A10 terfi ve A5 fikir motoru (yalnız K4)
    R["k4"] = len(k4)
    R["terfi_onerileri"] = _terfi(k4, P["z79"]["s0"], P["z79"]["d0"])
    if fikir and k4:
        B = [{"kume": "ileri", "dosya": u["dosya"], "dunya": None, "t_s": float(u["t_s"]), "tur": None, "tohum": None}
             for u in k4]
        F = _fikir(B, kabul, os.path.join(cikti, "fikir"), isci)
        R["fikir"] = [{**{k: v for k, v in u.items() if not k.startswith("_")}, **F.get(i, {})} for i, u in enumerate(k4)]
    # kilit sonrası ve korunum
    if isci > 0 or os.environ.get("NADIR_KILIT_SONRA"):
        from gercek.zincir_bas import kilit
        for ad, y in kabul.items():
            R["dosyalar"][ad]["sha256_sonra"] = kilit(y)
            R["dosyalar"][ad]["degismedi"] = R["dosyalar"][ad]["sha256_sonra"] == R["dosyalar"][ad]["sha256_once"]
    R["korunum_en_buyuk"] = max(kor) if kor else 0.0
    if any(R["dosyalar"][ad].get("kaynak") != "FRB 121102" for ad in kabul):
        R["uyari"].append("Eşikler ve tanı tablosu Lovell / FRB 20121102A verisinde kalibre edildi; başka kaynakta ya da "
                          "teleskopta kalibre edilmeden doğru sayılmaz.")
    json.dump(R, open(os.path.join(cikti, "rapor.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1, default=float)
    open(os.path.join(cikti, "rapor.md"), "w", encoding="utf-8").write(ozet(R))
    return R


def ozet(R: dict) -> str:
    s = ["# NADIR çalıştırma raporu", ""]
    for u in R["uyari"]:
        s.append(f"> {u}")
    s += ["", "| Dosya | Kabul | Kaynak | Kol | Aday | Tespit | K4 |", "|---|---|---|---|---|---|---|"]
    for ad, r in R["dosyalar"].items():
        A = r.get("adaylar", [])
        s.append(f"| {ad} | {'evet' if r['kabul'] else 'hayır: ' + r['neden']} | {r.get('kaynak') or '-'} | "
                 f"{r.get('kol', '-')} | {len(A)} | {sum(a['etiket'] == 'tespit' for a in A)} | "
                 f"{sum(a['etiket'] == 'K4' for a in A)} |")
    s += ["", f"En büyük korunum hatası: {R['korunum_en_buyuk']:.2e}", f"Açıklanamayan (K4) aday: {R['k4']}",
          f"Terfi önerisi: {len(R['terfi_onerileri'])}"]
    for f in R.get("fikir", []):
        s.append(f"- {f['dosya']} t = {f['t_s']:.2f} s: fikir motoru kararı {f.get('karar') or 'açıklanamadı'}")
    return "\n".join(s) + "\n"


if __name__ == "__main__":
    import argparse
    ap = argparse.ArgumentParser(description="NADIR: bütün zinciri bir dosya kümesinde çalıştırır.")
    ap.add_argument("girdi", nargs="+")
    ap.add_argument("--cikti", default=os.path.join(KOK, "data", "calistir"))
    ap.add_argument("--isci", type=int, default=6)
    ap.add_argument("--fikirsiz", action="store_true")
    g = ap.parse_args()
    R = calistir(g.girdi, g.cikti, g.isci, not g.fikirsiz)
    print(ozet(R))
