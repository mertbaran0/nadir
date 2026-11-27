"""Deney motoru arka ucu (31. dal; kullanıcının arayüz yönergesi): veri tanıma + elle tür seçimi, katalog kaydı (yerleşik
kataloglar + data/kataloglar/*.csv), koşu (canlı akış, hız ölçüleri, canlı katalog eşleşmesi, her bulgunun işaretli
görüntüsünün koşu klasörüne kaydı, ZIP) ve anomaliler için ek testler (DM eğrisi, alt bant, sıfır dünya, açıklama).
Analiz zinciri değişmez (studyo/canli ile aynı). Bağlı: arayuz (studyo, canli, renk), gercek, moduller.rf, sentetik.
"""
from __future__ import annotations

import csv
import io
import json
import math
import os
import re
import time
import zipfile

import numpy as np

from arayuz import studyo

KOK = studyo.KOK
VERI = studyo.VERI
KOSU_KOK = os.path.join(VERI, "kosular")
KATALOG_KOK = os.path.join(VERI, "kataloglar")
LOVELL_LISTE = os.path.join(VERI, "lovell", "indirilen", "R1_filelist.txt")
LOVELL_ESLESME = os.path.join(VERI, "lovell", "acik", "eslesme.json")
MODUL_AD = {"radyo_fil": "RF module (radio dynamic spectrum)", "parcacik_csv": "Quark / particle module (dimuon invariant mass)",
            "bl": "Breakthrough Listen module", "isik_kepler": "Kepler light-curve module"}


# ---------------------------------------------------------------- veri tanıma ve elle tür seçimi


KOMUT = {"bl": "py -I gercek/bl_cadence.py ic  (six-scan ON/OFF cadence; stages 47b/48)",
         "isik_kepler": "py -I gercek/olay_49.py --49b yildiz <folder> <seed>  or  py -I gercek/periyodiklik_kepler.py (stages 49b, 57)"}


def cekirdek_tani(yol: str) -> dict:
    """2a: çekirdek kayıt defterinin yarışması (RF, parçacık, BL, Kepler); eşik altı ya da beraberlikte 'bilinmiyor'."""
    from moduller.kayit import varsayilan_kayit
    r = varsayilan_kayit().recognize(yol)
    return {"modul": r.module.name if r.module else None, "durum": r.status,
            "puanlar": {k: {"puan": round(float(v.score), 2), "gerekce": v.reason} for k, v in r.scores.items()}}


def tani(yol: str, zorla: str | None = None) -> dict:
    t = studyo.veri_tani(yol)
    ck = cekirdek_tani(yol)
    t["cekirdek"] = ck
    if t["tur"] == "bilinmiyor" and ck["modul"] in KOMUT:       # BL ve Kepler: modül tanır; canlı tarama arayüzde yok
        ad = {"bl": "Breakthrough Listen module (HDF5 FILTERBANK)", "isik_kepler": "Kepler light-curve module"}[ck["modul"]]
        t.update(tur=ck["modul"], baslik=ad, alt_baslik="Recognized by the core module registry; this module's analysis runs from the command line.",
                 guven=ck["puanlar"][ck["modul"]]["puan"],
                 kanitlar=[{"ad": "core recognition", "deger": ck["puanlar"][ck["modul"]]["gerekce"], "destek": True},
                           {"ad": "analiz komutu", "deger": KOMUT[ck["modul"]], "destek": True}])
    t["dosya"] = {"ad": os.path.basename(yol), "boyut_bayt": os.path.getsize(yol),
                  "bicim": "SIGPROC filterbank (.fil)" if studyo._fil_baslik_mi(yol) else
                  ("CSV" if yol.lower().endswith(".csv") else os.path.splitext(yol)[1] or "bilinmiyor")}
    t["elle"] = False
    t["modul_ad"] = MODUL_AD.get(t["tur"], "no module")
    if zorla and zorla != t["tur"]:
        if zorla not in MODUL_AD:
            raise ValueError(f"unknown module: {zorla}")
        if zorla == "radyo_fil" and not studyo._fil_baslik_mi(yol):
            raise ValueError("This file cannot be read by the RF module: no SIGPROC filterbank header.")
        if zorla == "parcacik_csv":
            raise ValueError("This file cannot be read by the quark/particle module: no E, px, py, pz and Q columns for two muons.")
    if zorla:
        t["elle"] = True
    return t


# ---------------------------------------------------------------- katalog kaydı


def _ozgun_ad(yol: str) -> str:
    ad = os.path.basename(yol)
    if os.path.isfile(LOVELL_ESLESME) and os.path.dirname(os.path.realpath(yol)) == os.path.dirname(os.path.realpath(LOVELL_ESLESME)):
        with open(LOVELL_ESLESME, encoding="utf-8") as f:
            for e in json.load(f):
                if e["yol"] == ad:
                    return os.path.basename(e["ozgun_ad"])
    return re.sub(r"^\d{8}-\d{6}_(\d+_)?", "", ad)      # yükleme öneki


def _csv_kataloglar() -> list[dict]:
    out = []
    if not os.path.isdir(KATALOG_KOK):
        return out
    for f in sorted(os.listdir(KATALOG_KOK)):
        if not f.endswith(".csv"):
            continue
        ad = f[:-4]
        meta = {"ad": ad, "modul": "radyo_fil"}
        mj = os.path.join(KATALOG_KOK, ad + ".json")
        if os.path.isfile(mj):
            with open(mj, encoding="utf-8") as fh:
                meta.update(json.load(fh))
        with open(os.path.join(KATALOG_KOK, f), encoding="utf-8") as fh:
            satir = list(csv.DictReader(fh))
        out.append({"id": f"csv:{ad}", "ad": meta["ad"], "modul": meta["modul"], "satir": satir,
                    "aciklama": meta.get("aciklama", "Uploaded catalogue (data/kataloglar)")})
    return out


def kataloglar(t: dict, yol: str = "") -> list[dict]:
    """Bu veri için seçilebilecek kataloglar: uygun mu, kaç kayıt, neden."""
    out = []
    kaynak = (t.get("meta") or {}).get("kaynak")
    gun = (t.get("meta") or {}).get("gun")
    n_ag = 0
    if t["tur"] == "radyo_fil" and kaynak == "FRB 20121102A" and gun:
        from gercek.katalog import katalog_oku
        n_ag = sum(1 for k in katalog_oku(os.path.join(KOK, "data", "gercek", "katalog", "all_bursts_bary.csv")) if k.gun == gun)
    out.append({"id": "aggarwal2021", "ad": "Aggarwal et al. 2021 — FRB 20121102A (Arecibo)", "modul": "radyo_fil",
                "uygun": n_ag > 0, "n": n_ag, "neden": f"{n_ag} bursts on this day" if n_ag else "source or day does not match"})
    n_lv = len(_lovell_satirlari(yol)) if t["tur"] == "radyo_fil" and yol else 0
    out.append({"id": "rajwade2020", "ad": "Rajwade et al. 2020 — FRB 121102 (Lovell)", "modul": "radyo_fil",
                "uygun": n_lv > 0, "n": n_lv, "neden": f"{n_lv} bursts in this file" if n_lv else "file not in the list"})
    from moduller.parcacik import tumsek as T
    out.append({"id": "pdg", "ad": "PDG mass table (Particle Data Group)", "modul": "parcacik_csv",
                "uygun": t["tur"] == "parcacik_csv", "n": len(T.PDG), "neden": ", ".join(T.PDG)})
    for c in _csv_kataloglar():
        out.append({"id": c["id"], "ad": c["ad"], "modul": c["modul"], "uygun": c["modul"] == t["tur"], "n": len(c["satir"]),
                    "neden": c["aciklama"]})
    out.append({"id": "yok", "ad": "No catalogue — anomaly search only", "modul": "*", "uygun": True, "n": 0,
                "neden": "all candidates count as off-catalogue"})
    return out


def _lovell_satirlari(yol: str) -> list[dict]:
    if not os.path.isfile(LOVELL_LISTE) or not yol:
        return []
    from gercek.lovell import liste_oku
    ad = _ozgun_ad(yol)
    return [b for b in liste_oku(LOVELL_LISTE) if b["dosya"] == ad]


def darbeler(katalog_id: str, t: dict, yol: str) -> list[dict]:
    if katalog_id == "aggarwal2021":
        from gercek.katalog import katalog_oku
        return [{"kimlik": k.kimlik, "t_s": round(k.t_s, 4), "dm": k.dm, "snr": k.snr}
                for k in katalog_oku(os.path.join(KOK, "data", "gercek", "katalog", "all_bursts_bary.csv"))
                if k.gun == (t.get("meta") or {}).get("gun")]
    if katalog_id == "rajwade2020":
        return [{"kimlik": f"L{i + 1}", "t_s": b["t_s"], "dm": None, "snr": None} for i, b in enumerate(_lovell_satirlari(yol))]
    if katalog_id == "pdg":
        from moduller.parcacik import tumsek as T
        return [{"kimlik": k, "m": v} for k, v in T.PDG.items()]
    if katalog_id.startswith("csv:"):
        for c in _csv_kataloglar():
            if c["id"] == katalog_id:
                return [{"kimlik": r.get("kimlik") or f"K{i + 1}", **{k: (float(v) if k != "kimlik" and v not in ("", None) else v)
                                                                      for k, v in r.items() if k != "kimlik"}}
                        for i, r in enumerate(c["satir"])]
    return []


# ---------------------------------------------------------------- parametreler (basit + gelişmiş)


DUYARLILIK = {"dusuk": 8.0, "orta": 6.0, "yuksek": 5.0}


def param(tur: str, q: dict) -> dict:
    q = dict(q)
    if tur == "radyo_fil":
        if q.get("duyarlilik") in DUYARLILIK and not q.get("esik"):
            q["esik"] = str(DUYARLILIK[q["duyarlilik"]])
        if q.get("sure_s") and not q.get("adet"):
            q["adet"] = str(max(1, math.ceil(float(q["sure_s"]) / 8.0)))
    return studyo.param_dogrula(tur, q)


# ---------------------------------------------------------------- koşu


def _kosu_klasoru(kosu: str) -> str:
    if not re.fullmatch(r"[A-Za-z0-9_-]{1,64}", kosu or ""):
        raise ValueError("invalid run identifier")
    return os.path.join(KOSU_KOK, kosu)


def yeni_kosu() -> str:
    return time.strftime("%Y%m%d-%H%M%S")


def _kutu_ciz(rgb, x0, x1, y0, y1, renk, kalin=1):
    h, w, _ = rgb.shape
    x0, x1, y0, y1 = max(0, x0), min(w - 1, x1), max(0, y0), min(h - 1, y1)
    for k in range(kalin):
        rgb[max(y0 - k, 0), x0:x1 + 1] = renk
        rgb[min(y1 + k, h - 1), x0:x1 + 1] = renk
        rgb[y0:y1 + 1, max(x0 - k, 0)] = renk
        rgb[y0:y1 + 1, min(x1 + k, w - 1)] = renk


RENK = {"katalog": (46, 204, 113), "anomali": (255, 159, 67), "aday": (94, 234, 212), "bilinmiyor": (192, 132, 252),
        "yanlis_alarm": (150, 150, 150)}
ON_EK = {"katalog": "katalog", "anomali": "anomali", "aday": "aday", "bilinmiyor": "bilinmiyor", "yanlis_alarm": "yanlis"}


def _bulgu_goruntusu(s: dict, a: dict) -> bytes:
    """Yalnız bulgunun bölgesi (yakın plan; derin ağın gördüğü 18. dal görüntüsü): solda bulgunun DM'ine göre hizalanmış
    frekans–zaman (darbe ortada dik çizgi), sağda bulgunun çevresinde DM–zaman (±50 DM); bulgu ikisinde de kutuyla işaretli."""
    from arayuz.renk import png_rgb, renkle
    from gercek.goruntu import goruntu
    g = goruntu(s["_z"], s["_m"], s["_geo"], float(a["dm"]), int(a["i0"]), int(a["w_ornek"]))
    K = 4
    sol = np.repeat(np.repeat(renkle(g[0]), K, 0), K, 1)                  # satır 0 = en yüksek frekans (üstte)
    sag = np.repeat(np.repeat(renkle(g[1][::-1]), K, 0), K, 1)          # üstte büyük DM
    r = RENK.get(a.get("durum"), (255, 255, 255))
    h, w, _ = sol.shape
    _kutu_ciz(sol, w // 2 - 3 * K, w // 2 + 3 * K, 2, h - 3, r, 2)       # darbe sütunu
    _kutu_ciz(sag, w // 2 - 4 * K, w // 2 + 4 * K, h // 2 - 4 * K, h // 2 + 4 * K, r, 2)
    ara = np.full((h, 8, 3), 20, np.uint8)
    return png_rgb(np.concatenate([sol, ara, sag], 1))


def akis(yol: str, tur: str, katalog_id: str, p: dict, kosu: str, katalog: list[dict] | None = None):
    """Olaylar: basla, asama*, parca*, eslesme*, metrik*, bitti. Bulgular koşu klasörüne kaydedilir."""
    t = tani(yol, zorla=tur)
    klasor = _kosu_klasoru(kosu)
    os.makedirs(os.path.join(klasor, "bulgular"), exist_ok=True)
    kat = katalog if katalog is not None else darbeler(katalog_id, t, yol)
    kat_ad = next((k["ad"] for k in kataloglar(t, yol) if k["id"] == katalog_id), "given catalogue")
    yield "basla", {"kosu": kosu, "tani": {k: t[k] for k in ("tur", "baslik", "alt_baslik", "modul_ad")}, "katalog": kat_ad,
                    "n_katalog": len(kat), "parametre": p}
    gen = _radyo(yol, t, p, kat, klasor) if tur == "radyo_fil" else _parcacik(yol, t, p, kat, klasor)
    ozet = None
    for olay, v in gen:
        if olay == "bitti":
            ozet = v
        yield olay, v
    with open(os.path.join(klasor, "kosu.json"), "w", encoding="utf-8") as f:
        json.dump({"kosu": kosu, "dosya": os.path.basename(yol), "tur": tur, "katalog": kat_ad, "parametre": p,
                   "ozet": ozet}, f, ensure_ascii=False, indent=1, default=float)


def _radyo(yol, t, p, kat, klasor):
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
    aralik = [k for k in kat if k.get("t_s") is not None and t0 <= float(k["t_s"]) < t1]
    nbayt = int(d.baslik.get("nbits", 8)) / 8 * d.n_kanal
    yield "asama", {"ad": "katalog", "metin": f"{len(kat)} entries · {len(aralik)} in the range to scan"}
    yield "asama", {"ad": "algoritma", "metin": f"{'SVD prism' if p['yontem'] == 'svd_prizma' else 'no cleaning'} → "
                                               f"dedispersion (DM {p['dm_alt']:g}–{p['dm_ust']:g}) → boxcar filter, S/N ≥ {p['esik']:g}"}
    pk = None
    if p["puanla"] > 0 and t.get("ogrenen_uygun"):
        from gercek.ogrenen_puanlayici import canli_puanlayici
        pk = canli_puanlayici(t["meta"]["gun"], asimetrik=p["asimetrik"])
    yield "asama", {"ad": "anomali", "metin": "learned scorer + catalogue comparison" if pk else "catalogue comparison"}
    bas = time.time()
    veri_s, bayt = 0.0, 0.0
    bulunan, n_bulgu, sonuc = set(), 0, []
    lovell = bool(_lovell_satirlari(yol))       # 37. dal: Lovell dosyası → yerel tanı tablosu
    for i in range(i0, i1):
        s = canli.parca_isle(d, i, esik=p["esik"], yontem=p["yontem"], puanlayici=pk, puanla=p["puanla"],
                             dm_aralik=(p["dm_alt"], p["dm_ust"]), olcek=(p["olcek_alt"], p["olcek_ust"]), diziler=True,
                             kimlik=tuple(t["meta"]["kimlik"]) if (t.get("meta") or {}).get("kimlik") else None,
                             tani_kalibre=bool(t.get("ogrenen_uygun")) or lovell,   # tablo yalnız kalibre edildiği aletlerde güvenilir
                             tani_tablo="lovell" if lovell else "arecibo",
                             bilinmeyen_alet="lovell" if lovell else (f"arecibo_{(t.get('meta') or {}).get('gun')}"
                                                                      if (t.get("meta") or {}).get("gun") in ("57644", "57645") else None))
        for a in s["adaylar"]:
            es = [k for k in aralik if abs(float(k["t_s"]) - a["t_s"]) <= 0.05]
            ek = min(es, key=lambda k: abs(float(k["t_s"]) - a["t_s"])) if es else None
            a["katalog_eslesme"] = ek["kimlik"] if ek else None
            a["durum"] = studyo._durum(a, a["katalog_eslesme"], pk is not None)
            a["anomali"] = a["durum"] in ("anomali", "aday") and ek is None
            ad = f"{ON_EK[a['durum']]}_t{a['t_s']:.3f}s_DM{a['dm']:.1f}_SN{a['snr']:.1f}.png"
            with open(os.path.join(klasor, "bulgular", ad), "wb") as f:
                f.write(_bulgu_goruntusu(s, a))
            a["goruntu"] = ad
            n_bulgu += 1
            sonuc.append(dict(a))
            if ek is not None:
                bulunan.add(ek["kimlik"])
                yield "eslesme", {"aday": {k: a[k] for k in ("t_s", "dm", "snr", "w_ms")}, "katalog": ek,
                                  "fark_ms": round(1e3 * (a["t_s"] - float(ek["t_s"])), 1)}
        s["katalog"] = [{"kimlik": k["kimlik"], "t_s": float(k["t_s"]), "x": round((float(k["t_s"]) - s["t0"]) / max(s["t1"] - s["t0"], 1e-9), 4),
                         "bulundu": k["kimlik"] in bulunan} for k in aralik if s["t0"] <= float(k["t_s"]) < s["t1"]]
        for k in ("_temiz", "_dmt", "_z", "_m", "_geo"):
            s.pop(k, None)
        s["sira"], s["toplam"] = i - i0, i1 - i0
        yield "parca", s
        veri_s += s["t1"] - s["t0"]
        bayt += (s["t1"] - s["t0"]) / d.geometri.tsamp_s * nbayt
        gecen = max(time.time() - bas, 1e-6)
        yield "metrik", {"yuzde": round(100 * (i - i0 + 1) / (i1 - i0), 1), "gecen_s": round(gecen, 1), "veri_s": round(veri_s, 1),
                         "hiz_x": round(veri_s / gecen, 2), "mb_s": round(bayt / 1e6 / gecen, 2),
                         "kalan_s": round(gecen / (i - i0 + 1) * (i1 - i - 1), 1), "n_aday": len(sonuc)}
    yield "bitti", {"n_aday": len(sonuc), "n_katalog_eslesen": len(bulunan), "n_katalog_aralikta": len(aralik),
                    "n_anomali": sum(a["anomali"] for a in sonuc), "n_bulgu": n_bulgu, "kacan": [k for k in aralik if k["kimlik"] not in bulunan],
                    "bulgular": sonuc, "kalibre": p["kalibre"], "uyarilar": p["uyarilar"],
                    "not": "Off-catalogue candidates are not verified discoveries; extra tests and independent observation are needed."}


def _parcacik(yol, t, p, kat, klasor):
    bas = time.time()
    sonuc, n = [], 0
    for olay, v in studyo._parcacik_akis(yol, t, p):
        if olay == "katalog":
            continue
        if olay == "parca":
            n += 1
            for a in v["adaylar"]:
                sonuc.append(dict(a))
                with open(os.path.join(klasor, "bulgular", f"{ON_EK.get(a['durum'], 'aday')}_m{a['m']:.3f}GeV_z{a['z']:.1f}.json"),
                          "w", encoding="utf-8") as f:
                    json.dump(a, f, ensure_ascii=False, indent=1, default=float)
                if a.get("katalog_eslesme"):
                    yield "eslesme", {"aday": {"m": a["m"], "z": a["z"]}, "katalog": {"kimlik": a["katalog_eslesme"],
                                      "m": next((k["m"] for k in kat if k["kimlik"] == a["katalog_eslesme"]), None)},
                                      "fark_yuzde": a.get("pdg_fark_yuzde")}
            yield olay, v
            gecen = max(time.time() - bas, 1e-6)
            yield "metrik", {"yuzde": round(100 * n / v["toplam"], 1), "gecen_s": round(gecen, 1), "hiz_x": None,
                             "mb_s": round(os.path.getsize(yol) / 1e6 * n / v["toplam"] / gecen, 2),
                             "kalan_s": round(gecen / n * (v["toplam"] - n), 1), "n_aday": len(sonuc)}
            continue
        if olay == "bitti":
            v = {**v, "n_bulgu": len(sonuc), "bulgular": sonuc, "kacan": []}
        yield olay, v


def zip_kosu(kosu: str) -> bytes:
    klasor = _kosu_klasoru(kosu)
    if not os.path.isdir(klasor):
        raise ValueError("run not found")
    tampon = io.BytesIO()
    with zipfile.ZipFile(tampon, "w", zipfile.ZIP_DEFLATED) as z:
        for d, _, dosyalar in os.walk(klasor):
            for f in dosyalar:
                tam = os.path.join(d, f)
                z.write(tam, os.path.relpath(tam, klasor).replace(os.sep, "/"))
    return tampon.getvalue()


# ---------------------------------------------------------------- ek testler (anomaliler için)


def _kesit(yol: str, t_s: float):
    from gercek.kesit import ham_kesit
    from gercek.tarama import normallestir
    from kiyas.yontemler import YONTEMLER
    from moduller.rf.okuyucu import FilDosyasi
    d = FilDosyasi(yol)
    a = max(t_s - 3.0, 0.0)
    b = min(t_s + 5.0, d.sure_s)
    x, geo = ham_kesit(d, a, b)
    z, m = normallestir(x)
    return z, m, geo, int(round((t_s - a) / geo.tsamp_s)), YONTEMLER["svd_prizma"]


def _snr(z, m, geo, dm, o, w):
    from gercek.aday_ozellik import _kutu, _sigma
    from moduller.rf.arama import dedisperse
    seri = dedisperse(np.where(m[:, None], z, 0.0), float(dm), geo)
    pul = slice(max(o - 3 * w - 60, 0), min(o + 4 * w + 60, seri.size))
    med, sig = _sigma(seri, pul)
    return _kutu(seri, w, o - w - 40, o + w + 40, med, sig)[0]


def ek_test(yol: str, tur: str, a: dict, test: str) -> dict:
    if test == "aciklama":
        return studyo.aciklama(yol, a)
    if tur != "radyo_fil":
        raise ValueError("this test exists only in the RF module")
    if test not in ("dm_egrisi", "alt_bant", "sifir_dunya"):
        raise ValueError(f"bilinmeyen test: {test}")
    z, m, geo, o, svd = _kesit(yol, float(a["t_s"]))
    zt = np.array(svd(z, geo), dtype=np.float64)
    zt[~m] = 0.0
    w = max(int(round(float(a["w_ms"]) / 1e3 / geo.tsamp_s)), 1)
    dm = float(a["dm"])
    if test == "dm_egrisi":
        dms = np.linspace(max(dm - 150, 0), dm + 150, 61)
        s = [round(float(_snr(zt, m, geo, d, o, w)), 2) for d in dms]
        return {"test": test, "dm": dms.round(1).tolist(), "snr": s, "tepe_dm": float(dms[int(np.argmax(s))]),
                "yorum": "For a burst from the sky the S/N peaks at the right DM and falls on both sides; for local interference it rises towards DM 0 or is flat."}
    if test == "alt_bant":
        aktif = np.flatnonzero(m)
        gruplar = np.array_split(aktif, 4)
        out = []
        for g in gruplar:
            mm = np.zeros_like(m)
            mm[g] = True
            out.append(round(float(_snr(zt, mm, geo, dm, o, w)), 2))
        f = np.asarray(geo.f)
        return {"test": test, "bant_mhz": [[round(float(f[g].min()), 1), round(float(f[g].max()), 1)] for g in gruplar], "snr": out,
                "yorum": "A broadband burst shows in many sub-bands; narrow-band interference concentrates in one (FRB 121102 bursts can also be narrow-band)."}
    from gercek.dunya import permutasyon
    gercek = float(_snr(zt, m, geo, dm, o, w))
    dunya = []
    for k in (21, 22, 23, 24):
        pz = permutasyon(z.shape[0], np.flatnonzero(m), k, True)
        zk, mk = z[pz], m[pz]
        zk = np.array(svd(zk, geo), dtype=np.float64)
        zk[~mk] = 0.0
        dunya.append(round(float(_snr(zk, mk, geo, dm, o, w)), 2))
    return {"test": test, "gercek_snr": round(gercek, 2), "dunya_snr": dunya,
            "yorum": "In a null world the channels are shuffled block by block: a real dispersed burst cannot add up and disappears; broadband interference remains."}
