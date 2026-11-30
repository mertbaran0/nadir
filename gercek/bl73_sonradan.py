"""73. dal erratumu (30 Kasım 2026; hakem raporu 5, Bulgu 1–2). SONRADAN, KÖR DEĞİL: ön kayıtlı A0 kararı koşulduğu gibi
kalır. Ön kayıtlı `bl_cband.degerlendir` listedeki MJD sütununa (57991'in gün kesri) günü eklemiyordu; burada eklenir ve
yayımlanmış iki zaman kümesi (ATel #10675; Zhang ve ark. 2018 Tablo 2 'saniye' sütunu) dondurulmuş adaylarla karşılaştırılır.
Bağlı: gercek.bl_cband (topla, CIKTI), astropy (yalnız 4 saatlik fark betimlemesi için).
"""
from __future__ import annotations

import csv
import json
import os
import sys

if __package__ in (None, ""):
    sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import numpy as np

GUN = 57991
TOL = 0.2                       # ön kayıtlı eşleşme toleransı (s) + yarım genişlik
KOK = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LISTE = os.path.join(KOK, "data", "bl73_liste")


def tam_mjd(x: float) -> float:
    """Listedeki değer gün kesriyse (< 1) gözlem gününü ekler."""
    return GUN + x if x < 1 else x


def taramaya_dusen(degerler, taramalar: dict, gun_ekle: bool = True) -> list[tuple[str, float]]:
    """MJD değerleri → (tarama, taramadan beri s). taramalar: {no: (tstart_mjd, süre_s)}. gun_ekle=False ön kayıtlı
    değerlendirmenin (hatalı) davranışıdır."""
    out = []
    for m in degerler:
        m = tam_mjd(m) if gun_ekle else m
        for no, (t0, s) in taramalar.items():
            t = (m - t0) * 86400
            if 0 <= t <= s:
                out.append((no, t))
                break
    return out


def eslesen(liste, adaylar: dict, esik: float | None) -> list[bool]:
    """Her (tarama, t) için ±(0.2 s + w/2) içinde (esik verilirse S/N ≥ esik) bir ileri aday var mı."""
    return [any(abs(r["t_s"] - t) <= TOL + r["w_s"] / 2 and (esik is None or r["snr"] >= esik) for r in adaylar.get(no, []))
            for no, t in liste]


def kayma_uydur(t_ref, t_liste) -> tuple[float, float]:
    """t_liste − t_ref = a·t_ref + b (en küçük kareler)."""
    a, b = np.polyfit(np.asarray(t_ref, float), np.asarray(t_liste, float) - np.asarray(t_ref, float), 1)
    return float(a), float(b)


def esleme_uydur(g, t) -> tuple[float, float]:
    """t = a·g + b (en küçük kareler): listenin gün kesrinden saniyesi (g) → iki taramalı mutlak zaman (t)."""
    a, b = np.polyfit(np.asarray(g, float), np.asarray(t, float), 1)
    return float(a), float(b)


def rastlanti(liste, adaylar: dict, sureler: dict, esik: float | None, n: int = 2000, tohum: int = 1) -> np.ndarray:
    """Bütün liste aynı rastgele kaydırmayla (tarama içinde dolanarak) kaydırılınca eşleşme sayısı dağılımı."""
    rng = np.random.default_rng(tohum)
    h = np.zeros(n, int)
    for i in range(n):
        k = rng.uniform(5, min(sureler.values()) - 5)
        h[i] = sum(eslesen([(no, (t + k) % sureler[no]) for no, t in liste], adaylar, esik))
    return h


def _veri(klasor: str):
    from gercek.bl_cband import topla
    v = topla(klasor)
    taramalar = {}
    for no in sorted(v["sureler"]):
        g = json.load(open(os.path.join(klasor, no, "geo.json"), encoding="utf-8"))
        taramalar[no] = (float(g["baslik"]["tstart"]), v["sureler"][no])
    ileri = {}
    for r in v["satir"]:
        if r["rol"] == "ileri":
            ileri.setdefault(r["dosya"], []).append(r)
    return v, taramalar, ileri


def sonradan(klasor: str | None = None) -> dict:
    from gercek.bl_cband import CIKTI
    klasor = klasor or CIKTI
    v, tar, ileri = _veri(klasor)
    E = json.load(open(os.path.join(klasor, "esikler.json"), encoding="utf-8"))
    eS, eN = E["S"]["esik"], E["N"]["esik"]
    sure = {no: s for no, (_, s) in tar.items()}
    no11, no12 = sorted(tar)
    ofs12 = (tar[no12][0] - tar[no11][0]) * 86400
    out = {"not": "SONRADAN, KÖR DEĞİL (erratum 30 Kasım 2026); ön kayıtlı A0 kararı değişmez", "esik_S": eS, "esik_N": eN,
           "tarama12_kaydirma_s": ofs12}

    Z = list(csv.DictReader(open(os.path.join(LISTE, "zhang2018_tablo2.csv"), encoding="utf-8-sig")))
    mjd = [float(r["Bary_TOA(MJD)"]) for r in Z]
    sec = [float(r["Bary_TOA(sec)"]) for r in Z]
    # 1) ön kayıtlı yol, gün eklenerek
    l1 = taramaya_dusen(mjd, tar)
    out["mjd_gun_eklenerek"] = {"taramada": len(l1), "her_SN": sum(eslesen(l1, ileri, None)),
                                "S_esik": sum(eslesen(l1, ileri, eS)), "zamanlar": [(n, round(t, 3)) for n, t in l1],
                                "gun_eklenmeden_taramada": len(taramaya_dusen(mjd, tar, gun_ekle=False))}
    # 2) ATel #10675 (tarama başından s)
    A = list(csv.DictReader([x for x in open(os.path.join(LISTE, "atel10675.csv"), encoding="utf-8") if not x.startswith("#")]))
    la = [(no11 if r["burst"].startswith("11") else no12, float(r["time_s"])) for r in A]
    e = eslesen(la, ileri, eS)
    fark = [min((abs(c["t_s"] - t) for c in ileri[no] if c["snr"] >= eS), default=None) for no, t in la]
    h = rastlanti(la, ileri, sure, eS)
    pN = [max((c["pN"] for c in ileri[no] if abs(c["t_s"] - t) <= TOL + c["w_s"] / 2), default=None) for no, t in la]
    out["atel"] = {"n": len(la), "S_esik": sum(e), "en_buyuk_fark_s": max(f for f in fark if f is not None),
                   "rastlanti_ort": float(h.mean()), "rastlanti_en_cok": int(h.max()),
                   "N_esik_ustu": sum(p is not None and p >= eN for p in pN), "pN_en_kucuk": min(p for p in pN if p is not None)}
    # 3) Zhang 'saniye' sütunu: ham ve doğrusal kayma (ATel ile ortak darbelerden) düzeltilmiş
    lz = [(no11, t) if t <= sure[no11] else (no12, t - ofs12) for t in sec if t <= sure[no11] or 0 <= t - ofs12 <= sure[no12]]
    ta = [t + (0 if no == no11 else ofs12) for no, t in la]
    cift = [(x, min(sec, key=lambda s: abs(s - x))) for x in ta]
    cift = [(x, s) for x, s in cift if abs(s - x) < 0.45]
    a, b = kayma_uydur([c[0] for c in cift], [c[1] for c in cift])
    artik = np.std([s - x - (a * x + b) for x, s in cift])
    lzd = []
    for no, t in lz:
        mutlak = t + (0 if no == no11 else ofs12)
        lzd.append((no, t - (a * mutlak + b)))
    out["zhang_saniye"] = {"taramada": len(lz), "ham_her_SN": sum(eslesen(lz, ileri, None)), "ham_S_esik": sum(eslesen(lz, ileri, eS)),
                           "kayma_egim": a, "kayma_sabit_s": b, "kayma_artik_s": float(artik), "ortak_darbe": len(cift),
                           "duz_her_SN": sum(eslesen(lzd, ileri, None)), "duz_S_esik": sum(eslesen(lzd, ileri, eS)),
                           "duz_N_esik": sum(eslesen(lzd, {k: [r for r in v_ if r["pN"] >= eN] for k, v_ in ileri.items()}, None))}
    # 3b) Gajjar ve ark. 2018 Tablo 1'in 21 darbesi (Zhang satırlarıyla; MJD 57991+; aynı 4 sa kayıklık): ATel ile ortak darbelerden doğrusal eşleme
    # tablonun kendisi depoda tutulmaz (yeniden dağıtım koşulu belirsiz): 21 darbe Zhang listesindeki satırlarıyla eşlenir
    zsatir = {r["Burst_index"]: r for r in Z}
    G = [{"pulse": r["pulse"], "mjd_frac": zsatir[r["zhang_burst_index"]]["Bary_TOA(MJD)"]}
         for r in csv.DictReader([x for x in open(os.path.join(LISTE, "gajjar2018_zhang_satir.csv"), encoding="utf-8")
                                  if not x.startswith("#")])]
    gs = np.array([(float(r["mjd_frac"]) - float(G[0]["mjd_frac"])) * 86400 for r in G])
    ta_s = sorted(ta)
    ortak = []
    for x in ta_s:
        j = int(np.argmin(np.abs(gs + ta_s[0] - x)))
        if abs(gs[j] + ta_s[0] - x) < 0.5:
            ortak.append((gs[j], x))
    a2, b2 = esleme_uydur([o[0] for o in ortak], [o[1] for o in ortak])
    lg = []
    for r, g_ in zip(G, gs):
        t = a2 * g_ + b2
        lg.append((r["pulse"], no11, t) if t < ofs12 else (r["pulse"], no12, t - ofs12))
    L = [(no, t) for _, no, t in lg]
    eA, eS_, eN_ = eslesen(L, ileri, None), eslesen(L, ileri, eS), eslesen(L, {k: [r for r in v_ if r["pN"] >= eN] for k, v_ in ileri.items()}, None)
    fark = [min(abs(c["t_s"] - t) for c in ileri[no] if c["snr"] >= eS) for (no, t), y in zip(L, eS_) if y]
    hg = rastlanti(L, ileri, sure, eS)
    out["gajjar2018"] = {"n": len(lg), "ortak_atel": len(ortak), "her_SN": sum(eA), "S_esik": sum(eS_), "N_esik": sum(eN_),
                         "en_buyuk_fark_s": max(fark), "rastlanti_ort": float(hg.mean()), "rastlanti_en_cok": int(hg.max()),
                         "eslesmeyen_S": [(ad, no, round(t, 3), bool(x)) for (ad, no, t), x, y in zip(lg, eA, eS_) if not y]}
    # ATel'in 11E ve 11F girdileri aynı adaya düşer: ayrı aday sayısı
    ayri = set()
    for no, t in la:
        c = [x for x in ileri[no] if x["snr"] >= eS and abs(x["t_s"] - t) <= TOL + x["w_s"] / 2]
        if c:
            ayri.add((no, round(min(c, key=lambda x: abs(x["t_s"] - t))["t_s"], 4)))
    out["atel"]["ayri_aday"] = len(ayri)
    # 4) ağ puanları
    out["pN"] = {}
    for rol in ("ileri", "T", "C"):
        p = np.array([r["pN"] for r in v["satir"] if r["rol"] == rol])
        out["pN"][rol] = {"n": int(p.size), "ortanca": float(np.median(p)), "en_buyuk": float(p.max()), "yarim_ustu": int((p > 0.5).sum())}
    # 5) MJD sütunu ile verinin barisentrik zamanı arasındaki fark (astropy; ATel ile eşleşen Zhang satırları)
    try:
        out["mjd_farki"] = _mjd_farki(la, ofs12, tar[no11][0], sec, mjd)
    except Exception as e_:                      # astropy/IERS yoksa betimleme atlanır
        out["mjd_farki"] = {"hata": repr(e_)}
    with open(os.path.join(klasor, "sonradan.json"), "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=1, default=float)
    return out


def _mjd_farki(la, ofs12, t0, sec, mjd) -> dict:
    import warnings
    import astropy.units as u
    from astropy.coordinates import EarthLocation, SkyCoord
    from astropy.time import Time
    from astropy.utils import iers
    iers.conf.auto_download = False
    iers.conf.auto_max_age = None
    warnings.filterwarnings("ignore")
    gbt = EarthLocation.from_geodetic(-79.8398 * u.deg, 38.4331 * u.deg, 807 * u.m)
    kay = SkyCoord("05h31m58.70s", "+33d08m52.5s", frame="icrs")
    d = []
    for i, (no, t) in enumerate(la):
        x = t + (0 if no == "0011" else ofs12)
        j = int(np.argmin([abs(s - x) for s in sec]))
        if abs(sec[j] - x) > 0.45:
            continue
        tt = Time(t0 + x / 86400, format="mjd", scale="utc", location=gbt)
        bary = (tt.tdb + tt.light_travel_time(kay, "barycentric")).mjd
        d.append((bary - tam_mjd(mjd[j])) * 86400)
    d = np.array(d)
    return {"n": int(d.size), "ortalama_s": float(d.mean()), "std_s": float(d.std()), "eksi_4sa_s": float(d.mean() - 14400)}


def matlab_girdisi(klasor: str | None = None) -> str:
    """matlab/bl73_sonradan_capraz.m girdisi (data/bl73/matlab_sonradan/): adaylar.csv [tarama 1/2, t_s, w_s, snr],
    tarama.csv [tstart_mjd, süre_s] (2 satır), beklenen_py.csv [S eşiği, gün eklenince taramada, eşleşen her S/N, ATel eşik
    üstü, Zhang saniye taramada, ham eşik üstü, kayma eğimi, kayma sabiti, düzeltilmiş eşik üstü, Gajjar n, her S/N, eşik üstü]. Listeler MATLAB'da CSV'den
    ayrıca okunur."""
    from gercek.bl_cband import CIKTI
    klasor = klasor or CIKTI
    _, tar, ileri = _veri(klasor)
    o = json.load(open(os.path.join(klasor, "sonradan.json"), encoding="utf-8"))
    h = os.path.join(klasor, "matlab_sonradan")
    os.makedirs(h, exist_ok=True)
    nolar = sorted(tar)
    np.savetxt(os.path.join(h, "adaylar.csv"), [[i + 1, r["t_s"], r["w_s"], r["snr"]] for i, no in enumerate(nolar) for r in ileri[no]],
               delimiter=",", fmt="%.17g")
    np.savetxt(os.path.join(h, "tarama.csv"), [list(tar[no]) for no in nolar], delimiter=",", fmt="%.17g")
    m, a, z = o["mjd_gun_eklenerek"], o["atel"], o["zhang_saniye"]
    np.savetxt(os.path.join(h, "beklenen_py.csv"), [[o["esik_S"], m["taramada"], m["her_SN"], a["S_esik"], z["taramada"],
               z["ham_S_esik"], z["kayma_egim"], z["kayma_sabit_s"], z["duz_S_esik"], o["gajjar2018"]["n"],
               o["gajjar2018"]["her_SN"], o["gajjar2018"]["S_esik"]]], delimiter=",", fmt="%.17g")
    return h


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "matlab":
        print(matlab_girdisi())
    else:
        print(json.dumps(sonradan(), ensure_ascii=False, indent=1, default=float))
