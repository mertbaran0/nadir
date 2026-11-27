"""Aday sınıflandırıcı — gün gün çapraz: bir günün ters verisiyle (ters adaylar = 0, eklenen darbeler = 1) eğit;
öbür günde eşiği ters adaylardan seç (saatte ≤ 1 yanlış alarm), ileri adaylarda katalogla geri kazanımı ölç. Katalog yalnız
son ölçümde kullanılır. Bağlı: cekirdek.ogrenme, gercek.kiyas, gercek.egitim_kumesi.
"""
from __future__ import annotations

import os
import sys

if __package__ in (None, ""):
    sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import numpy as np

from cekirdek.ogrenme import MLP, LojistikRegresyon, Standartlastirici, sicaklik_bul, softmax
from gercek.aday_ozellik import OZELLIKLER
from gercek.kiyas import Aday, eslestir


def _X(rows):
    return np.array([[float(r[k]) for k in OZELLIKLER] for r in rows])


def puan_esigi(p_ters: np.ndarray, sure_saat: float, saatte: float = 1.0) -> float:
    """Tutulan günün ters adaylarında en çok saatte·süre kadarının aşabildiği en küçük puan eşiği."""
    izin = int(np.floor(saatte * sure_saat))
    if p_ters.size <= izin:
        return 0.0
    s = np.sort(p_ters)[::-1]
    return float(np.nextafter(s[izin], np.inf))  # (izin+1)'inci en yüksek puanın hemen üstü; eşitler de dışarıda


def egit(rows: list[dict], tohum: int = 0):
    egitim = [r for r in rows if r["sinif"] in ("0", "1")]
    X, y = _X(egitim), np.array([int(r["sinif"]) for r in egitim])
    rng = np.random.default_rng(tohum)
    d = rng.uniform(size=len(y)) < 0.2
    olcek = Standartlastirici().uydur(X[~d])
    Ze, Zd = olcek.donustur(X[~d]), olcek.donustur(X[d])
    adaylar = {"lojistik": LojistikRegresyon(2).egit(Ze, y[~d], adim=2000),
               "mlp": MLP(2, gizli=32, tohum=tohum).egit(Ze, y[~d], adim=3000, oran=0.01)}
    nll = {a: float(-np.mean(np.log(np.clip(softmax(m.logit(Zd))[np.arange(d.sum()), y[d]], 1e-12, None))))
           for a, m in adaylar.items()}
    sec = min(nll, key=nll.get)
    T = sicaklik_bul(adaylar[sec].logit(Zd), y[d])
    return olcek, adaylar[sec], T, {"secilen": sec, "dogrulama_nll": nll, "sicaklik": T, "n": int(len(y)),
                                    "n_olumlu": int(y.sum())}


def puanla(model, rows) -> np.ndarray:
    olcek, m, T = model
    return m.olasilik(olcek.donustur(_X(rows)), T)[:, 1] if rows else np.array([])


def capraz(rows: list[dict], katalog, sureler: dict, saatte: float = 1.0) -> dict:
    gunler = sorted(sureler)
    out, top = {}, {"bulunan": 0, "katalog_disi": 0, "n_katalog": 0}
    for g in gunler:
        egitim_rows = [r for r in rows if r["gun"] != g]
        olcek, m, T, bilgi = egit(egitim_rows)
        ters = [r for r in rows if r["gun"] == g and r["kaynak"] == "ters_aday"]
        ileri = [r for r in rows if r["gun"] == g and r["kaynak"] == "ileri_aday"]
        p_t, p_i = puanla((olcek, m, T), ters), puanla((olcek, m, T), ileri)
        esik = puan_esigi(p_t, sureler[g] / 3600, saatte)
        ust = [Aday(float(r["t_s"]), float(r["dm"]), float(r["w_s"]), float(r["snr"]))
               for r, p in zip(ileri, p_i) if p >= esik]
        kat = [d for d in katalog if d.gun == g]
        es = eslestir(kat, ust)
        # eğri: ters yanlış alarm hızına karşı geri kazanım
        egri = []
        for q in (0.5, 0.9, 0.99, 0.999):
            e2 = float(np.quantile(p_t, q)) if p_t.size else 0.0
            u2 = [Aday(float(r["t_s"]), float(r["dm"]), float(r["w_s"]), float(r["snr"])) for r, p in zip(ileri, p_i) if p >= e2]
            egri.append({"ters_yanlis_saatte": float(np.sum(p_t >= e2)) / (sureler[g] / 3600),
                         "bulunan": len(eslestir(kat, u2)), "aday": len(u2)})
        out[g] = {"egitim": bilgi, "esik": esik, "n_ters": len(ters), "n_ileri": len(ileri),
                  "ters_esigi_asan": int(np.sum(p_t >= esik)), "bulunan": len(es), "n_katalog": len(kat),
                  "katalog_disi": len(ust) - len(es), "eslesen": sorted(es), "egri": egri,
                  "disi": sorted([(round(a.t_s, 3), round(a.dm, 1), round(a.w_s * 1e3, 2), round(a.snr, 1))
                                  for a in ust if a not in es.values()], key=lambda x: -x[3])[:15]}
        top["bulunan"] += len(es)
        top["katalog_disi"] += len(ust) - len(es)
        top["n_katalog"] += len(kat)
    top["geri_kazanim"] = top["bulunan"] / max(top["n_katalog"], 1)
    return {"gunler": out, "toplam": top}


if __name__ == "__main__":
    import json

    from gercek.egitim_kumesi import kume_oku
    from gercek.katalog import katalog_oku
    from gercek.rapor import _sureler
    klasor = sys.argv[1] if len(sys.argv) > 1 else "siniflandirici"   # 12. dal: siniflandirici_svd_prizma
    s = capraz(kume_oku(os.path.join("data", "gercek", klasor, "kume.csv")), katalog_oku(), _sureler())
    with open(os.path.join("data", "gercek", klasor, "sonuc.json"), "w", encoding="utf-8") as f:
        json.dump(s, f, ensure_ascii=False, indent=1)
    print(json.dumps(s["toplam"], ensure_ascii=False))
    for g, o in s["gunler"].items():
        print(g, {k: o[k] for k in ("esik", "n_ters", "n_ileri", "ters_esigi_asan", "bulunan", "n_katalog", "katalog_disi")},
              o["egitim"]["secilen"])
        print("   egri:", o["egri"])
