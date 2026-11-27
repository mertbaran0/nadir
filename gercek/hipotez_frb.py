"""FRB için ayırıcı tanı (yol haritası 6c; ön kayıt: docs/superpowers/specs/2026-11-12-hipotez-uretec-design.md;
yöntem: kullanıcının beyin fırtınası 8). Hipotezler: H1 gerçek darbe, H2 parazit/alet, H3 işlemsel kalıntı (dosya ya da
parça sınırı), H4 gürültü dalgalanması, + BİLİNMİYOR. Testler: kimlik (DM), sınır (zaman damgası modülo parça), dm0,
tek_kanal, doygunluk (8 bit). Olabilirlikler G (katalogla eşleşen gerçek) ve S (sıfır dünya yanlışı) kümelerinden, gün
gün çapraz; H2/H3'ün bazıları ön bilgidir (kalibre edilmedi). Bağlı: cekirdek.hipotez, gercek.kanit, gercek.kesit.
"""
from __future__ import annotations

import json
import os
import sys

if __package__ in (None, ""):
    sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import numpy as np

from cekirdek.hipotez import AyiriciTani, Hipotez, Test

PARCA_S = 12207 * 655.36e-6        # tarama parçası (seyreltilmiş örnek × süre)
HIPOTEZLER = [Hipotez("H1", 0.30, 0, "gerçek darbe"), Hipotez("H2", 0.30, 0, "parazit / alet"),
              Hipotez("H3", 0.30, 1, "işlemsel kalıntı (dosya / parça sınırı)"), Hipotez("H4", 0.30, 0, "gürültü dalgalanması")]
MALIYET = {"kimlik": 1.0, "sinir": 1.0, "dm0": 5.0, "tek_kanal": 5.0, "doygunluk": 10.0}
ON_BILGI = {  # kalibre EDİLMEDİ — ön kayıtta yazılı
    "kimlik": {"H2": "H4", "H3": "H4"},
    "sinir": {"H2": "H1", "H3": 0.95},
    "dm0": {"H2": 0.8, "H3": "H4"},
    "tek_kanal": {"H2": 0.6, "H3": "H4"},
    "doygunluk": {"H2": 0.5, "H3": "H4"},
}


def sonuclar(o: dict) -> dict[str, str]:
    e = lambda b: "evet" if b else "hayir"
    t, sure = float(o["t_s"]), float(o["sure_s"])
    parca = abs(t - round(t / PARCA_S) * PARCA_S) <= 0.010
    return {"kimlik": e(540.0 <= o["dm"] <= 600.0),
            "sinir": e(t <= 1.0 or sure - t <= 1.0 or parca),
            "dm0": e(o["dm0_orani"] > 0.5),
            "tek_kanal": e(o["en_parlak_kanal_payi"] > 0.2),
            "doygunluk": e(o["doygun_oran"] > 0.01)}


def olabilirlikler(G: list[dict], S: list[dict]) -> dict:
    """{test: {hipotez: {sonuç: P}}}; H1 ← G, H4 ← S (Laplace +1); H2/H3 ön bilgi (ON_BILGI)."""
    sg, ss = [sonuclar(o) for o in G], [sonuclar(o) for o in S]
    L = {}
    for t in MALIYET:
        frek = lambda k: (sum(x[t] == "evet" for x in k) + 1) / (len(k) + 2)
        h = {"H1": frek(sg), "H4": frek(ss)}
        for hip, v in ON_BILGI[t].items():
            h[hip] = h[v] if isinstance(v, str) else v
        L[t] = {a: {"evet": p, "hayir": 1 - p} for a, p in h.items()}
    return L


def tani(o: dict, L: dict) -> dict:
    s = sonuclar(o)
    testler = [Test(t, MALIYET[t], ("evet", "hayir"), L[t]) for t in MALIYET]
    return AyiriciTani(HIPOTEZLER, testler, bilinmiyor_onsel=0.05).calistir(lambda t: s[t])


# ---------------------------------------------------------------- gerçek veri


def _ozellik_is(a):
    """Bir aday için dm0 oranı, en parlak kanal payı (ham, normalleştirilmiş kesit; yön/dünya dahil) ve 8 bit doygunluk."""
    from gercek.egitim_kumesi import YARIM_PENCERE_S
    from gercek.kanit import kanitlar
    from gercek.kesit import ham_kesit, hazirla
    from moduller.rf.okuyucu import FilDosyasi
    from sentetik.fizik import K_DM
    yol, o = a
    d = FilDosyasi(yol)
    t = o["t_s"]
    out = dict(o, sure_s=d.sure_s, dm0_orani=float("nan"), en_parlak_kanal_payi=float("nan"), doygun_oran=0.0)
    if t - YARIM_PENCERE_S >= 0 and t + YARIM_PENCERE_S <= d.sure_s:
        x, geo = ham_kesit(d, t - YARIM_PENCERE_S, t + YARIM_PENCERE_S)
        z, m = hazirla(x, geo, o["yon"], yontem="ham")
        i0 = int(round(YARIM_PENCERE_S / geo.tsamp_s))
        w = max(int(round(o["w_s"] / geo.tsamp_s)), 1)
        k = kanitlar(z, m, geo, o["dm"], i0 - w // 2, w)
        out["dm0_orani"], out["en_parlak_kanal_payi"] = float(k["dm0_orani"]), float(k["en_parlak_kanal_payi"])
    # 8 bit doygunluk: ham veride adayın süpürmesini kapsayan pencerede (aktif kanallar)
    g = d.geometri
    sup = K_DM * o["dm"] * (1124.53 ** -2 - 1774.53 ** -2)
    bas = max(int((t - 0.05) / g.tsamp_s), 0)
    n = int((sup + 0.1) / g.tsamp_s)
    ham = np.asarray(d._mm[bas:bas + n])
    akt = ham.std(0) > 0
    if akt.any():
        h = ham[:, akt]
        out["doygun_oran"] = float(np.mean((h == 0) | (h == 255)))
    return out


def ogeler() -> list[dict]:
    """G: CNN'in kabul ettiği katalogla eşleşen ileri adaylar; S: aynı eşiği aşan B ∪ C sıfır dünya adayları;
    A: CNN'in kabul ettiği katalog dışı ileri adaylar."""
    from gercek.katalog import katalog_oku
    from gercek.kiyas import Aday, eslestir
    kok = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    D = lambda *p: os.path.join(kok, "data", "gercek", *p)
    R = np.load(D("derin_ag", "resimler.npz"))
    P = np.nan_to_num(np.load(D("derin_ag", "puanlar.npz"))["tam"])
    M = np.load(D("derin_ag", "meta.npz"))["maskeli"]
    es = {g: o["esik"] for g, o in json.load(open(D("derin_ag", "sonuc.json"), encoding="utf-8"))["tam"]["gunler"].items()}
    kat = katalog_oku()
    out = []
    bc = {f"d{i}" for i in range(9, 25)}
    for g in sorted(es):
        idx = [i for i in np.flatnonzero(R["gun"] == g) if P[i] >= es[g]]
        il = [i for i in idx if R["yon"][i] == "ileri"]
        ad = [Aday(float(R["t_s"][i]), float(R["dm"][i]), float(R["w_s"][i]), float(R["snr"][i])) for i in il]
        eid = {id(v) for v in eslestir([d for d in kat if d.gun == g], ad).values()}
        for i, a in zip(il, ad):
            out.append({"grup": "G" if id(a) in eid else "A", "gun": g, "yon": "ileri", "t_s": a.t_s, "dm": a.dm,
                        "w_s": a.w_s, "snr": a.snr})
        for i in idx:
            if R["kaynak"][i] == "dunya_aday" and R["yon"][i] in bc and not M[i]:
                out.append({"grup": "S", "gun": g, "yon": str(R["yon"][i]), "t_s": float(R["t_s"][i]),
                            "dm": float(R["dm"][i]), "w_s": float(R["w_s"][i]), "snr": float(R["snr"][i])})
    return out


def calistir() -> dict:
    from gercek.dunya_deney import _yollar
    yol = _yollar()
    og = ogeler()
    from concurrent.futures import ProcessPoolExecutor
    with ProcessPoolExecutor(max((os.cpu_count() or 4) - 2, 1)) as ex:
        oz = list(ex.map(_ozellik_is, [(yol[o["gun"]], o) for o in og], chunksize=4))
    for o in oz:  # özellik hesaplanamayan (kenar) adaylar: dm0/tek_kanal ölçülemedi → "hayır" yerine nötr değer
        for k in ("dm0_orani", "en_parlak_kanal_payi"):
            if not np.isfinite(o[k]):
                o[k] = 0.0
    gunler = sorted({o["gun"] for o in oz})
    sonuc = []
    for g in gunler:
        x = [h for h in gunler if h != g]
        L = olabilirlikler([o for o in oz if o["gun"] in x and o["grup"] == "G"],
                           [o for o in oz if o["gun"] in x and o["grup"] == "S"])
        for o in oz:
            if o["gun"] == g:
                r = tani(o, L)
                sonuc.append({**{k: o[k] for k in ("grup", "gun", "yon", "t_s", "dm", "snr", "dm0_orani",
                                                    "en_parlak_kanal_payi", "doygun_oran")}, **r, "testler": sonuclar(o)})
    oran = lambda grup, h: float(np.mean([s["karar"] == h for s in sonuc if s["grup"] == grup]))
    v3 = [s for s in sonuc if s["grup"] == "A" and s["gun"] == "57644" and abs(s["t_s"] - 5964.38) < 0.1]
    return {"V1_G_H1": oran("G", "H1"), "V2_S_H1": oran("S", "H1"),
            "V3": v3[0]["karar"] if v3 else "aday listede yok",
            "V": {"V1": oran("G", "H1") >= 0.8, "V2": oran("S", "H1") <= 0.2, "V3": bool(v3 and v3[0]["karar"] == "H3")},
            "n": {gr: sum(s["grup"] == gr for s in sonuc) for gr in ("G", "S", "A")},
            "A_dagilim": {h: sum(s["karar"] == h for s in sonuc if s["grup"] == "A") for h in ("H1", "H2", "H3", "H4", "BILINMIYOR")},
            "ort_test": float(np.mean([len(s["yapilan"]) for s in sonuc])),
            "ilk_test": {t: sum(1 for s in sonuc if s["yapilan"] and s["yapilan"][0]["test"] == t) for t in MALIYET},
            "adaylar": sonuc}


if __name__ == "__main__":
    s = calistir()
    kok = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    with open(os.path.join(kok, "data", "gercek", "derin_ag", "hipotez.json"), "w", encoding="utf-8") as f:
        json.dump(s, f, ensure_ascii=False, indent=1, default=float)
    print(json.dumps({k: v for k, v in s.items() if k != "adaylar"}, ensure_ascii=False, indent=1))
