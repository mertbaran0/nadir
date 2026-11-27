"""40. dal analizi (ön kayıt docs/superpowers/specs/2026-11-19-ag-lovell-design.md): Colab puanlarıyla (pA dondurulmuş Arecibo
ağı, pB Lovell'de yeniden eğitilmiş) eşik dünyalarında saatte 1 yanlış alarm eşiği, K1 (sınama grubunda bulunan liste darbesi
≥ 19/24), K2 (denetim dünyaları binom), ön uçla (S/N ≥ 8.58) ve A–B arasında McNemar; katalog dışı eşik üstü adaylar.
Bağlı: gercek.dunya_analiz, gercek.siniflandirici, gercek.geri_bulma, gercek.lovell, gercek.lovell_deney, gercek.yan_bant.
"""
from __future__ import annotations

import json
import os
import sys

if __package__ in (None, ""):
    sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import numpy as np

KOK = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
KLASOR = os.path.join(KOK, "data", "lovell", "ag")
TOL_S = 0.05


def degerlendir(satir: list[dict], liste: list[dict], sureler: dict, snr_esigi: float, anahtar: str, grup: str = "sinama",
                maske_snr: float = 15.0, maske_yari_s: float = 2.0) -> dict:
    """satir: aday satırları (dosya, dunya, rol, kaynak, t_s, dm, snr, grup, puan); liste: liste darbeleri (dosya, t_s)."""
    from gercek.dunya_analiz import araliklar, binom_cift_yonlu, icinde, maskeli_sure
    from gercek.geri_bulma import mcnemar_tek_yonlu
    from gercek.siniflandirici import puan_esigi
    aday = [r for r in satir if r["kaynak"] == "aday"]
    parlak = {}
    for r in aday:
        if r["rol"] == "ileri" and r["snr"] >= maske_snr:
            parlak.setdefault(r["dosya"], []).append(r["t_s"])
    ar = {f: araliklar(parlak.get(f, []), s, maske_yari_s) for f, s in sureler.items()}
    acik = lambda r: not icinde(r["t_s"], ar[r["dosya"]])

    def saat(rol):
        dun = sorted({r["dunya"] for r in aday if r["rol"] == rol})
        return sum(maskeli_sure(s, ar[f]) for f, s in sureler.items()) * len(dun) / 3600
    pB = np.array([r[anahtar] for r in aday if r["rol"] == "esik" and acik(r)])
    sB, sC = saat("esik"), saat("denetim")
    esik = puan_esigi(pB, sB, 1.0)
    kB = int(np.sum(pB >= esik))
    kC = int(sum(r[anahtar] >= esik for r in aday if r["rol"] == "denetim" and acik(r)))
    ileri = [r for r in aday if r["rol"] == "ileri" and r["grup"] == grup]
    bul_ag, bul_snr = [], []
    for b in liste:
        es = [r for r in ileri if r["dosya"] == b["dosya"] and abs(r["t_s"] - b["t_s"]) <= TOL_S]
        bul_ag.append(any(r[anahtar] >= esik for r in es))
        bul_snr.append(any(r["snr"] >= snr_esigi for r in es))
    bul_ag, bul_snr = np.array(bul_ag, bool), np.array(bul_snr, bool)
    disi = [r for r in ileri if r[anahtar] >= esik and not any(b["dosya"] == r["dosya"] and abs(b["t_s"] - r["t_s"]) <= TOL_S
                                                              for b in liste)]
    return {"esik": esik, "esik_saat": sB, "denetim_saat": sC,
            "K1": {"n": int(bul_ag.size), "bulunan": int(bul_ag.sum()), "karar": "TUTTU" if bul_ag.sum() >= 19 else "TUTMADI"},
            "K2": {"B_ustu": kB, "C_ustu": kC, "p": binom_cift_yonlu(kC, kB + kC, sC / (sB + sC)) if kB + kC else 1.0},
            "onuc": {"bulunan": int(bul_snr.sum()), "mcnemar_p_ag_ustun": mcnemar_tek_yonlu(bul_snr, bul_ag),
                     "yalniz_ag": int(np.sum(bul_ag & ~bul_snr)), "yalniz_onuc": int(np.sum(bul_snr & ~bul_ag))},
            "katalog_disi": [{k: r[k] for k in ("dosya", "t_s", "dm", "snr", anahtar)} for r in disi],
            "_bulunan": bul_ag.tolist()}


def liste_grubu(g_es: list[dict]) -> list[dict]:
    """Gruptaki dosyaların tüm liste darbeleri (ön kayıt: sınamada 24; kenar filtresi yok, tarama tüm dosyayı kapsar)."""
    from gercek.lovell import liste_oku
    from gercek.lovell_deney import LISTE
    ad = {e["ad"] for e in g_es}
    return [b for b in liste_oku(LISTE) if b["dosya"] in ad]


def calistir() -> dict:
    from gercek.dunya_analiz import binom_cift_yonlu  # noqa: F401
    from gercek.geri_bulma import mcnemar_tek_yonlu
    from gercek.lovell import liste_oku
    from gercek.lovell_deney import LISTE, bolustur, dosyalar
    from moduller.rf.okuyucu import FilDosyasi
    V = np.load(os.path.join(KLASOR, "resimler_lovell.npz"))
    P = np.load(os.path.join(KLASOR, "puanlar_lovell_ag.npz"))
    assert int(P["n"]) == len(V["rol"]), "puan dosyası resim dosyasıyla uyuşmuyor"
    satir = [{"dosya": str(V["dosya"][i]), "dunya": int(V["dunya"][i]), "rol": str(V["rol"][i]), "kaynak": str(V["kaynak"][i]),
              "t_s": float(V["t_s"][i]), "dm": float(V["dm"][i]), "snr": float(V["snr"][i]), "grup": str(V["grup"][i]),
              "pA": float(P["pA"][i]), "pB": float(P["pB"][i])} for i in range(len(V["rol"]))]
    es = dosyalar()
    sureler = {e["ad"]: FilDosyasi(e["tam"]).sure_s for e in es}
    on, sin = bolustur(es)
    with open(os.path.join(KOK, "data", "lovell", "sonuc_ek1", "on_olcum.json"), encoding="utf-8") as f:
        snr_esigi = json.load(f)["esik_snr"]
    out = {}
    for grup, g_es in (("sinama", sin), ("on", on)):
        liste = liste_grubu(g_es)
        out[grup] = {k: degerlendir(satir, liste, sureler, snr_esigi, k, grup) for k in ("pA", "pB")}
        a, b = np.array(out[grup]["pA"].pop("_bulunan")), np.array(out[grup]["pB"].pop("_bulunan"))
        out[grup]["A_B"] = {"yalniz_A": int(np.sum(a & ~b)), "yalniz_B": int(np.sum(b & ~a)), "mcnemar_p_A_ustun": mcnemar_tek_yonlu(b, a)}
    with open(os.path.join(KLASOR, "sonuc.json"), "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=1, default=float)
    return out


if __name__ == "__main__":
    print(json.dumps(calistir(), ensure_ascii=False, indent=1, default=float))
