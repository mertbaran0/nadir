"""17. dal deneyi (ön kayıt: docs/superpowers/specs/2026-11-11-parcacik-design.md): CMS iki-müon verisinde kalibrasyon
(K1, K2), bilinen cevap (H10), zayıflatma eğrisi (H11) ve aynı analizin çekirdek döngüsüyle yapılması (Ç).
Bağlı: moduller.parcacik (tumsek, modul), cekirdek.
"""
from __future__ import annotations

import json
import os
import sys
from math import comb

if __package__ in (None, ""):
    sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import numpy as np

from moduller.parcacik import tumsek as T

KOK = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CSV = os.path.join(KOK, "data", "parcacik", "indirilen", "MuRun2010B.csv")
CIKTI = os.path.join(KOK, "data", "parcacik", "sonuc")
ORANLAR = (1.0, 0.3, 0.1, 0.03, 0.01)
KAL_TOHUM = range(101, 141)
K1_TOHUM = range(201, 241)
H11_TOHUM = range(301, 321)
ANA = ("J/psi", "Upsilon(1S)", "Z")


def binom_iki(k: int, n: int, p: float) -> float:
    pm = [comb(n, i) * p ** i * (1 - p) ** (n - i) for i in range(n + 1)]
    return float(min(1.0, sum(x for x in pm if x <= pm[k] * (1 + 1e-9))))


def esik_kalibre(d, zy, n_zit: int) -> dict:
    out = {}
    for f in ORANLAR:
        n = max(int(round(n_zit * f)), 1)
        z = [T.en_buyuk_z(T.histogram(T.karistir(d, zy, n, s))) for s in KAL_TOHUM]
        out[f] = {"esik": float(np.percentile(z, 95)), "medyan": float(np.median(z)), "n_olay": n}
    return out


def bul(m: np.ndarray, esik: float) -> list[dict]:
    n = T.histogram(m)
    return T.eslestir(T.tumsekler(T.tara(n, T.zemin(n)), esik))


def cekirdekle(esik: float) -> dict:
    from cekirdek.dongu import LoopConfig, run
    from cekirdek.puanlayici import UNKNOWN, RuleBasedScorer
    from moduller.parcacik.modul import ParcacikModulu
    mod = ParcacikModulu(esik=esik)
    res = run(mod, mod.read(CSV), RuleBasedScorer(), LoopConfig(budget=60))
    satir = []
    for c in res.store.all():
        comp = res.components[c.component_index]
        en = max(c.distribution, key=c.distribution.get)
        satir.append({"tur": comp.params.get("tur"), "m": comp.params.get("m"), "z": comp.params.get("z"),
                      "imza": en, "olasilik": float(c.distribution[en]), "bilinmiyor_payi": float(c.distribution[UNKNOWN]),
                      "kova": c.bucket.value})
    toplam = mod.combine(res.components, res.residual)
    return {"bilesen": len(res.components), "adaylar": sorted(satir, key=lambda s: (s["m"] or 0)),
            "korunum_hata": float(np.max(np.abs(toplam - T.histogram(T.oku(CSV)["M"][T.zit_yuk(T.oku(CSV))]))))}


def calistir() -> dict:
    d = T.oku(CSV)
    zy = T.zit_yuk(d)
    n_zit = int(zy.sum())
    kal = esik_kalibre(d, zy, n_zit)
    e1 = kal[1.0]["esik"]
    # K1
    zk1 = [T.en_buyuk_z(T.histogram(T.karistir(d, zy, n_zit, s))) for s in K1_TOHUM]
    asan = int(sum(z >= e1 for z in zk1))
    k1 = {"asan": asan, "n": len(zk1), "p": binom_iki(asan, len(zk1), 0.05)}
    k1["karar"] = "TUTTU" if k1["p"] >= 0.01 else "TUTMADI"
    # K2
    ayni = bul(d["M"][~zy], e1)
    k2 = {"n_olay": int((~zy).sum()), "tumsek": ayni, "karar": "TUTTU" if len(ayni) <= 1 else "TUTMADI"}
    # H10
    tam = bul(d["M"][zy], e1)
    bulunan = {t["pdg"] for t in tam}
    h10 = {"tumsekler": tam, "bulunan": sorted(bulunan - {"BILINMIYOR"}),
           "bilinmiyor": [t for t in tam if t["pdg"] == "BILINMIYOR"],
           "karar": "KABUL" if set(ANA) <= bulunan else "RED"}
    # H11
    idx = np.flatnonzero(zy)
    h11 = {}
    for f in ORANLAR[1:]:
        say = {a: 0 for a in T.PDG}
        bil = []
        for s in H11_TOHUM:
            rng = np.random.default_rng(s)
            sec = rng.choice(idx, size=kal[f]["n_olay"], replace=False)
            t = bul(d["M"][sec], kal[f]["esik"])
            for a in {x["pdg"] for x in t} - {"BILINMIYOR"}:
                say[a] += 1
            bil.append(sum(x["pdg"] == "BILINMIYOR" for x in t))
        h11[f] = {"esik": kal[f]["esik"], "n_olay": kal[f]["n_olay"],
                  "bulunma": {a: v / len(H11_TOHUM) for a, v in say.items()}, "bilinmiyor_ort": float(np.mean(bil))}
    return {"n_zit": n_zit, "kalibrasyon": {str(k): v for k, v in kal.items()}, "K1": k1, "K2": k2, "H10": h10,
            "H11": {str(k): v for k, v in h11.items()}, "cekirdek": cekirdekle(e1)}


def rapor_yaz(s: dict) -> str:
    k = s["kalibrasyon"]
    md = ["# İkinci alan: CMS iki-müon verisinde kuark–karşı-kuark tümsekleri (17. dal)", "",
          "Ön kayıt (zıt yüklü spektrum görülmeden commit edildi): `docs/superpowers/specs/2026-11-11-parcacik-design.md`. "
          "Veri: CERN Açık Veri kaydı 700 (CMS, 2010), `docs/veri/cms-dimuon.md`. Kod: `moduller/parcacik/`, `parcacik/deney.py`. "
          f"Zıt yüklü olay: {s['n_zit']}.", "",
          "## Eşik (olay karıştırma dünyalarından, %95 yüzdelik)", "",
          "| Veri oranı | Olay | Eşik Z* | Sıfır dünyada en büyük z (medyan) |", "|---|---|---|---|"]
    for f, v in k.items():
        md.append(f"| {float(f):g} | {v['n_olay']} | {v['esik']:.2f} | {v['medyan']:.2f} |")
    k1, k2, h10 = s["K1"], s["K2"], s["H10"]
    md += ["", f"**K1 — taze karıştırma dünyaları:** {k1['n']} dünyanın {k1['asan']}'i eşiği aştı (beklenen ~2); binom p = "
           f"{k1['p']:.3f} → **{k1['karar']}**.",
           f"**K2 — gerçek aynı-yüklü çiftler** ({k2['n_olay']} olay): eşiği aşan tümsek {len(k2['tumsek'])} (sınır ≤ 1) → "
           f"**{k2['karar']}**." + ("" if not k2["tumsek"] else " Yerleri: " + ", ".join(f"{t['m']:.2f} GeV (z = {t['z']:.1f})" for t in k2["tumsek"])), "",
           "## H10 — bilinen cevap (tüm zıt yüklü veri)", "",
           "| Tümsek kütlesi (GeV) | z | Genişlik σ(ln m) | En yakın PDG | PDG kütlesi | Sapma | Karar |", "|---|---|---|---|---|---|---|"]
    for t in h10["tumsekler"]:
        md.append(f"| {t['m']:.3f} | {t['z']:.1f} | {t['sigma_ln']:.3f} | {t['pdg'] if t['pdg'] != 'BILINMIYOR' else '–'} | "
                  f"{t['pdg_m']:.4f} | {100 * (t['m'] / t['pdg_m'] - 1):+.2f}% | {t['pdg']} |")
    md += ["", f"**H10** (J/ψ, Υ(1S), Z bulunur ve doğru eşleşir): **{h10['karar']}**. Bulunan PDG parçacıkları: "
           f"{', '.join(h10['bulunan'])}. BİLİNMİYOR tümsek: {len(h10['bilinmiyor'])} (sahte beklentisi ~0.05).", "",
           "## H11 — zayıflatma eğrisi (yalnız rapor; her oranda 20 rastgele alt örnek)", "",
           "| Oran | Olay | Eşik | " + " | ".join(T.PDG) + " | BİLİNMİYOR (ortalama) |", "|---|---|---|" + "---|" * len(T.PDG) + "---|"]
    for f, v in s["H11"].items():
        md.append(f"| {float(f):g} | {v['n_olay']} | {v['esik']:.2f} | " + " | ".join(f"{v['bulunma'][a]:.2f}" for a in T.PDG)
                  + f" | {v['bilinmiyor_ort']:.2f} |")
    c = s["cekirdek"]
    md += ["", "## Ç — aynı analiz çekirdek döngüsüyle (çekirdekte hiçbir değişiklik yok)", "",
           f"Bileşen sayısı {c['bilesen']}; yeniden birleştirme hatası (en büyük) {c['korunum_hata']:.1e} olay. Kovalar:", "",
           "| Bileşen | Kütle (GeV) | z | En olası imza | Olasılık | BİLİNMİYOR payı | Kova |", "|---|---|---|---|---|---|---|"]
    for a in c["adaylar"]:
        md.append(f"| {a['tur']} | {'' if a['m'] is None else f'{a[chr(109)]:.3f}'} | {'' if a['z'] is None else f'{a[chr(122)]:.1f}'} | "
                  f"{a['imza']} | {a['olasilik']:.2f} | {a['bilinmiyor_payi']:.2f} | {a['kova']} |")
    md += ["", "Sınır: bu, eğitim amaçlı bir veri kümesidir (kaynak: tam fizik analizine uygun değil). Amaç yeni parçacık "
           "bulmak değil; aynı çekirdeğin bambaşka bir veri türünde bilinen cevabı bulup yanılma hızını kendisinin ölçtüğünü "
           "göstermektir.", "", "Yorum (sonuçlar görüldükten sonra): `docs/sonuclar/parcacik_yorum.md`.", ""]
    yol = os.path.join(KOK, "docs", "sonuclar", "parcacik.md")
    with open(yol, "w", encoding="utf-8") as f:
        f.write("\n".join(md))
    return yol


if __name__ == "__main__":
    os.makedirs(CIKTI, exist_ok=True)
    s = calistir()
    with open(os.path.join(CIKTI, "sonuc.json"), "w", encoding="utf-8") as f:
        json.dump(s, f, ensure_ascii=False, indent=1, default=float)
    print(json.dumps({k: s[k] for k in ("kalibrasyon", "K1")}, ensure_ascii=False, default=float))
    print("K2", s["K2"]["karar"], len(s["K2"]["tumsek"]), "| H10", s["H10"]["karar"], s["H10"]["bulunan"], "bilinmiyor", len(s["H10"]["bilinmiyor"]))
    print(rapor_yaz(s))
