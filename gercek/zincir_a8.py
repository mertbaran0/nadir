"""77. dal — zincir adım 2 (A8): başlıktaki konum kaynak tablosuna bağlanır; bağlanan kaynağın DM penceresi başka teleskoptaki
darbe kataloğundan (Aggarwal 2021) ve motorun kendi DM ölçüm hatasından (75b eğitim eklemeleri) önceden yazılmış kuralla
çıkar; kimlik testi bu pencereyle yeniden hesaplanır ve 72. dalın eşit yanlış alarm kuralıyla değerlendirilir. Ön kayıt
docs/superpowers/specs/2026-12-10-zincir-a8-onkayit.md. Bağlı: moduller.rf.kaynaklar, gercek.katalog, gercek.kor_motor_75b.
Kullanım: py -I -X utf8 gercek/zincir_a8.py degerlendir | matlab
"""
from __future__ import annotations

import glob
import json
import os
import struct
import sys

import numpy as np

KOK = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, KOK)

CIKTI = os.path.join(KOK, "data", "zincir77")


def pencere(katalog_dm, hata) -> tuple[float, float, float]:
    """[P2.5(katalog) − δ, P97.5(katalog) + δ], δ = P97.5(|DM hatası|); numpy doğrusal ara değer."""
    d = float(np.percentile(np.abs(np.asarray(hata, float)), 97.5))
    k = np.asarray(katalog_dm, float)
    return float(np.percentile(k, 2.5) - d), float(np.percentile(k, 97.5) + d), d


def katalog_dm() -> np.ndarray:
    from gercek.katalog import katalog_oku
    return np.array([x.dm for x in katalog_oku(os.path.join(KOK, "data", "gercek", "katalog", "all_bursts_bary.csv"))])


def dm_hatalari() -> np.ndarray:
    """75b eğitim eklemeleri (d25–d32, motor yolundan): bulunan eklemelerde |bulunan − eklenen| DM."""
    out = []
    for f in sorted(glob.glob(os.path.join(KOK, "data", "kor75b", "is", "ekle_*.json"))):
        for r in json.load(open(f, encoding="utf-8"))["kayit"]:
            if r.get("dm_bulunan") is not None:
                out.append(abs(float(r["dm_bulunan"]) - float(r["dm"])))
    return np.array(out)


_PEN: dict = {}


def kaynak_penceresi(kaynak: str):
    if kaynak != "FRB 121102":       # yalnız bu kaynağın DM kataloğu var; öbürleri için önbilgi yok
        return None
    if kaynak not in _PEN:
        _PEN[kaynak] = pencere(katalog_dm(), dm_hatalari())
    return _PEN[kaynak]


def dosya_bagla(yol: str) -> dict:
    from moduller.rf.denetim import fil_bas_oku
    from moduller.rf.kaynaklar import bagla_konum, sigproc_derece
    h, _, _ = fil_bas_oku(yol, 0)
    if "src_raj" not in h or "src_dej" not in h:
        return {"durum": "yeni", "neden": "başlıkta konum yok", "pencere": None}
    ra, de = sigproc_derece(h["src_raj"], saat=True), sigproc_derece(h["src_dej"])
    b = bagla_konum(ra, de)
    p = kaynak_penceresi(b["kaynak"]) if b["durum"] == "eslesme" else None
    return {**b, "ra": ra, "dec": de, "baslik_adi": h.get("source_name"), "pencere": None if p is None else list(p[:2]),
            "delta": None if p is None else p[2]}


def kimlik_yeniden(testler: dict, dm: float, pen) -> dict:
    t = {k: v for k, v in testler.items() if k != "kimlik"}
    if pen is not None:
        t["kimlik"] = "evet" if pen[0] <= float(dm) <= pen[1] else "hayir"
    return t


def tuzak_dej(kaynak: str, hedef: str, kaydir_der: float, n_bayt: int = 1 << 20) -> str:
    """Lovell dosyasının ilk n_bayt'ının kopyası; başlıktaki src_dej kaydir_der derece kaydırılır (orijinale dokunmaz)."""
    from moduller.rf.kaynaklar import sigproc_derece
    with open(kaynak, "rb") as f:
        b = bytearray(f.read(n_bayt))
    anahtar = struct.pack("<i", 7) + b"src_dej"
    i = bytes(b).find(anahtar)
    if i < 0:
        raise ValueError("src_dej alanı bulunamadı")
    j = i + len(anahtar)
    (v,) = struct.unpack("<d", bytes(b[j:j + 8]))
    d = sigproc_derece(v) + kaydir_der
    a = abs(d); g = int(a); m = int((a - g) * 60); s = (a - g - m / 60) * 3600
    b[j:j + 8] = struct.pack("<d", (1 if d >= 0 else -1) * (g * 10000 + m * 100 + s))
    with open(hedef, "wb") as f:
        f.write(bytes(b))
    return hedef


def degerlendir() -> dict:
    import tempfile
    from gercek.f4_standart import _ortak, maske, satirlar as f4
    from gercek.kor_motor_75b import karar, satirlar
    from gercek.lovell_deney import dosyalar
    from gercek.standart_72 import yontem
    D = dosyalar()
    bag = {e["ad"]: dosya_bagla(e["tam"]) for e in D}
    with tempfile.TemporaryDirectory() as td:
        tz = dosya_bagla(tuzak_dej(D[0]["tam"], os.path.join(td, "kay.fil"), 1.0))
    sureler, liste, _ = _ortak()
    ar = maske([r for r in f4() if r["kaynak"] == "aday"], sureler)
    L = json.load(open(os.path.join(KOK, "data", "tam_motor75", "on_tablo.json"), encoding="utf-8"))
    sat = satirlar()
    ad_yol = {e["ad"]: e["ad"] for e in D}
    pen_dosya = {}
    for r in sat:                                         # satırın dosyası ad ya da tam yol olabilir
        k = os.path.basename(r["dosya"])
        pen_dosya[r["dosya"]] = bag.get(k, bag.get(ad_yol.get(k, ""), {})).get("pencere")
    rows, degisen = [], 0
    for r in sat:
        p = pen_dosya[r["dosya"]]
        t = kimlik_yeniden(r["testler"], r["dm"], p)
        degisen += t.get("kimlik") != r["testler"].get("kimlik")
        if karar(t, L, True) == "H1":
            rows.append(dict(r, puan=r["snr"]))
    d = yontem(rows, liste["sinama"], sureler, ar)
    ayr = [b["ayrim_yay_dk"] for b in bag.values()]
    pen = next(b for b in bag.values() if b.get("pencere"))
    o = {"baglama": bag, "tuzak": tz, "pencere": pen["pencere"], "delta": pen["delta"],
         "n_katalog": int(katalog_dm().size), "n_hata": int(dm_hatalari().size),
         "E_oto": {**{k: v for k, v in d.items() if k != "_bul"}, "_bul": d["_bul"].tolist(), "uygun": len(rows)},
         "kimlik_degisen": int(degisen), "n_satir": len(sat),
         "kapilar": {
             "B1": {"bagli": sum(b["durum"] == "eslesme" and b["kaynak"] == "FRB 121102" for b in bag.values()),
                    "n": len(bag), "ayrim_en_buyuk": max(ayr)},
             "B2": {"tuzak_durum": tz["durum"], "pencere": tz["pencere"]},
             "B3": {"P": d["p_kalibrasyon"]},
             "B4": {"bulunan": d["bulunan"], "n": d["n"]}}}
    k = o["kapilar"]
    k["B1"]["karar"] = "TUTTU" if k["B1"]["bagli"] == k["B1"]["n"] else "TUTMADI"
    k["B2"]["karar"] = "TUTTU" if tz["durum"] == "yeni" and tz["pencere"] is None else "TUTMADI"
    k["B3"]["karar"] = "TUTTU" if d["p_kalibrasyon"] >= 0.01 else "TUTMADI"
    k["B4"]["karar"] = "TUTTU" if d["bulunan"] >= 23 else "TUTMADI"
    os.makedirs(CIKTI, exist_ok=True)
    json.dump(o, open(os.path.join(CIKTI, "sonuc.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1, default=float)
    return o


def matlab_girdisi(hedef: str | None = None) -> str:
    """matlab/zincir77_capraz.m girdisi: katalog_dm.csv, hata.csv, konum.csv (dosya: ra, dec derece), E_oto.csv [rol, açık,
    dosya no, t_s, puan] (Python'un H1 kümesi), liste.csv, parametre.csv, beklenen_py.csv (alt, üst, δ; eşik, bulunan,
    T_ustu, C_ustu, P; en büyük ayrım)."""
    from gercek.dunya_analiz import icinde, maskeli_sure
    from gercek.f4_standart import _ortak, maske, satirlar as f4
    from gercek.kor_motor_75b import karar, satirlar
    from gercek.standart_72 import yontem
    o = json.load(open(os.path.join(CIKTI, "sonuc.json"), encoding="utf-8"))
    hedef = hedef or os.path.join(CIKTI, "matlab")
    os.makedirs(hedef, exist_ok=True)
    np.savetxt(os.path.join(hedef, "katalog_dm.csv"), katalog_dm(), fmt="%.17g")
    np.savetxt(os.path.join(hedef, "hata.csv"), dm_hatalari(), fmt="%.17g")
    np.savetxt(os.path.join(hedef, "konum.csv"), [[b["ra"], b["dec"]] for b in o["baglama"].values()], delimiter=",",
               fmt="%.17g")
    sureler, liste, _ = _ortak()
    ar = maske([r for r in f4() if r["kaynak"] == "aday"], sureler)
    no = {f: i + 1 for i, f in enumerate(sorted(sureler))}
    kod = {"T": 1, "C": 2, "ileri": 3}
    L = json.load(open(os.path.join(KOK, "data", "tam_motor75", "on_tablo.json"), encoding="utf-8"))
    pen = tuple(o["pencere"])
    rows = [dict(r, puan=r["snr"]) for r in satirlar()
            if karar(kimlik_yeniden(r["testler"], r["dm"], pen), L, True) == "H1" and r["rol"] in kod]
    np.savetxt(os.path.join(hedef, "E_oto.csv"), [[kod[r["rol"]], 0 if icinde(r["t_s"], ar[r["dosya"]]) else 1,
               no[r["dosya"]], r["t_s"], r["puan"]] for r in rows], delimiter=",", fmt="%.17g")
    d = yontem(rows, liste["sinama"], sureler, ar)
    np.savetxt(os.path.join(hedef, "liste.csv"), [[no[b["dosya"]], b["t_s"]] for b in liste["sinama"]], delimiter=",",
               fmt="%.17g")
    np.savetxt(os.path.join(hedef, "parametre.csv"), [[sum(maskeli_sure(s, ar[f]) for f, s in sureler.items()) / 3600]],
               delimiter=",", fmt="%.17g")
    np.savetxt(os.path.join(hedef, "beklenen_py.csv"),
               [[pen[0], pen[1], o["delta"], 0, 0], [d["esik"], d["bulunan"], d["T_ustu"], d["C_ustu"], d["p_kalibrasyon"]],
                [o["kapilar"]["B1"]["ayrim_en_buyuk"], 0, 0, 0, 0]], delimiter=",", fmt="%.17g")
    return hedef


if __name__ == "__main__":
    kip = sys.argv[1] if len(sys.argv) > 1 else "degerlendir"
    if kip == "degerlendir":
        o = degerlendir()
        print(json.dumps({"pencere": o["pencere"], "delta": o["delta"], "n_katalog": o["n_katalog"], "n_hata": o["n_hata"],
                          "kimlik_degisen": o["kimlik_degisen"], "kapilar": o["kapilar"]}, ensure_ascii=False, indent=1,
                         default=float))
    elif kip == "matlab":
        print(matlab_girdisi())
