"""18. dal analizi (ön kayıt: docs/superpowers/specs/2026-11-11-derin-ag-design.md): Colab'ın ürettiği CNN puanlarıyla
S5 (C dünyalarında kalibrasyon) ve H12 (aynı dünya eşiğinde CNN > 15. dalın "yeni" MLP'si, McNemar) ölçülür; röntgen
katkısı (yalnız frekans–zaman CNN'i) ve katalog dışı adaylar (FAR/q, Hewitt listesi) raporlanır. Katalog yalnız burada,
son ölçümde kullanılır. Ayrıca Colab'a gidecek meta.npz (parlak darbe maskesi bayrakları) burada üretilir.
Bağlı: gercek.dunya_analiz, gercek.siniflandirici, gercek.geri_bulma, gercek.bagimsiz_liste.
"""
from __future__ import annotations

import json
import os
import sys

if __package__ in (None, ""):
    sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import numpy as np

from gercek.dunya_analiz import (A_YON, B_YON, C_YON, MASKE_SNR, _esle, araliklar, binom_cift_yonlu, far_q, icinde,
                                 maskeli_sure)
from gercek.geri_bulma import mcnemar_tek_yonlu
from gercek.siniflandirici import egit, puan_esigi, puanla

KOK = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
KLASOR = os.path.join(KOK, "data", "gercek", "derin_ag")


def maskeler(eski: list[dict], sureler: dict) -> dict:
    return {g: araliklar([float(r["t_s"]) for r in eski if r["gun"] == g and r["kaynak"] == "ileri_aday"
                          and float(r["snr"]) >= MASKE_SNR], sureler[g]) for g in sureler}


def meta_uret(R, eski, sureler) -> np.ndarray:
    """Her resim için: parlak darbe maskesine düşen bir dünya adayı mı (15. daldaki gibi eğitim/eşikten çıkarılır)."""
    mk = maskeler(eski, sureler)
    return np.array([k == "dunya_aday" and icinde(float(t), mk[g]) for g, k, t in zip(R["gun"], R["kaynak"], R["t_s"])])


def _satirlar(R, idx):
    return [{"t_s": repr(float(R["t_s"][i])), "dm": repr(float(R["dm"][i])), "w_s": repr(float(R["w_s"][i])),
             "snr": repr(float(R["snr"][i]))} for i in idx]


def mlp_bulunanlar(dunya, eski, katalog, sureler) -> set:
    """15. dalın "yeni" MLP'sinin dünya (B) eşiğinde bulduğu katalog kimlikleri — dunya_analiz.degerlendir'in aynısı."""
    mk = maskeler(eski, sureler)
    saat = {g: maskeli_sure(sureler[g], mk[g]) / 3600 for g in sureler}
    dz = [r for r in dunya if r["kaynak"] == "dunya_aday" and not icinde(float(r["t_s"]), mk[r["gun"]])]
    bul = set()
    for g in sorted(sureler):
        x = [h for h in sureler if h != g]
        model = egit([r for r in dunya if r["gun"] in x and r["kaynak"] == "ekleme"] +
                     [r for r in dz if r["gun"] in x and r["yon"] in A_YON])[:3]
        pB = puanla(model, [r for r in dz if r["gun"] == g and r["yon"] in B_YON])
        esik = puan_esigi(pB, len(B_YON) * saat[g])
        ileri = [r for r in eski if r["gun"] == g and r["kaynak"] == "ileri_aday"]
        es, _ = _esle(ileri, puanla(model, ileri), esik, [d for d in katalog if d.gun == g])
        bul |= es
    return bul


def degerlendir(R, maskeli: np.ndarray, puan: np.ndarray, katalog, sureler: dict, mk: dict) -> dict:
    """Bir puan dizisi (CNN sürümü) için gün başına B eşiği, C denetimi, katalog eşleşmesi ve katalog dışı FAR/q."""
    gun, kaynak, yon = R["gun"], R["kaynak"], R["yon"]
    saat = {g: maskeli_sure(sureler[g], mk[g]) / 3600 for g in sureler}
    out, bul, disi, arka, t_arka = {"gunler": {}}, set(), [], {}, {}
    nB = nC = 0
    tB = tC = 0.0
    for g in sorted(sureler):
        temiz = (gun == g) & (kaynak == "dunya_aday") & ~maskeli
        b_i = np.flatnonzero(temiz & np.isin(yon, B_YON))
        c_i = np.flatnonzero(temiz & np.isin(yon, C_YON))
        pB, pC = puan[b_i], puan[c_i]
        esik = puan_esigi(pB, len(B_YON) * saat[g])
        ileri = np.flatnonzero((gun == g) & (yon == "ileri"))
        es, d = _esle(_satirlar(R, ileri), puan[ileri], esik, [k for k in katalog if k.gun == g])
        bul |= es
        b, c = int(np.sum(pB >= esik)), int(np.sum(pC >= esik))
        nB, nC = nB + b, nC + c
        tB, tC = tB + len(B_YON) * saat[g], tC + len(C_YON) * saat[g]
        arka[g], t_arka[g] = np.concatenate([pB, pC]), (len(B_YON) + len(C_YON)) * saat[g]
        disi += [(g, r, p) for r, p in d]
        out["gunler"][g] = {"esik": float(esik), "bulunan": len(es), "katalog_disi": len(d), "B_ustu": b, "C_ustu": c}
    p = binom_cift_yonlu(nC, nB + nC, tC / (tB + tC)) if tB + tC else 1.0
    out["S5"] = {"B_ustu": nB, "C_ustu": nC, "B_hiz": nB / tB, "C_hiz": nC / tC, "p": p,
                 "karar": "TUTTU" if p >= 0.01 else "TUTMADI"}
    far, q = far_q([(g, pp) for g, _, pp in disi], arka, t_arka, sum(sureler.values()) / 3600)
    out["bulunan"] = sorted(bul)
    out["katalog_disi"] = sorted([{"gun": g, "t_s": float(r["t_s"]), "dm": float(r["dm"]), "snr": float(r["snr"]),
                                   "far_saatte": float(f), "q": float(qq)} for (g, r, _), f, qq in zip(disi, far, q)],
                                 key=lambda a: a["q"])
    return out


def karsilastir(cnn: set, mlp: set, katalog) -> dict:
    kim = [d.kimlik for d in katalog]
    v = lambda s: np.array([k in s for k in kim])
    p = mcnemar_tek_yonlu(v(mlp), v(cnn))
    return {"cnn": len(cnn), "mlp": len(mlp), "yalniz_cnn": len(cnn - mlp), "yalniz_mlp": len(mlp - cnn), "p": p,
            "karar": "KABUL" if p < 0.05 else "RED"}


if __name__ == "__main__":
    from gercek.dunya_analiz import _oku
    from gercek.katalog import katalog_oku
    from gercek.zemin_yarisi import _sureler_yollar
    sureler, _ = _sureler_yollar()
    eski = _oku(os.path.join(KOK, "data", "gercek", "siniflandirici_svd_prizma", "kume.csv"))
    R = np.load(os.path.join(KLASOR, "resimler.npz"), allow_pickle=False)
    if len(sys.argv) > 1 and sys.argv[1] == "meta":
        m = meta_uret(R, eski, sureler)
        np.savez_compressed(os.path.join(KLASOR, "meta.npz"), maskeli=m)
        print("meta.npz:", int(m.sum()), "maskeli /", m.size)
        sys.exit(0)
    P = np.load(os.path.join(KLASOR, "puanlar.npz"), allow_pickle=False)
    maskeli = np.load(os.path.join(KLASOR, "meta.npz"))["maskeli"]
    kat = katalog_oku()
    mk = maskeler(eski, sureler)
    tam = degerlendir(R, maskeli, P["tam"], kat, sureler, mk)
    ft = degerlendir(R, maskeli, P["ft"], kat, sureler, mk)
    mlp = mlp_bulunanlar(_oku(os.path.join(KOK, "data", "gercek", "dunya", "kume.csv")), eski, kat, sureler)
    s = {"S5": tam["S5"], "H12": karsilastir(set(tam["bulunan"]), mlp, kat), "ft": karsilastir(set(ft["bulunan"]), mlp, kat),
         "ft_S5": ft["S5"], "tam": tam, "ft_ayrinti": ft, "colab": {"bilgi": json.loads(str(P["bilgi"])),
                                                                      "torch": str(P["torch"]), "cihaz": str(P["cihaz"])}}
    with open(os.path.join(KLASOR, "sonuc.json"), "w", encoding="utf-8") as f:
        json.dump(s, f, ensure_ascii=False, indent=1)
    print(json.dumps({k: s[k] for k in ("S5", "H12", "ft", "ft_S5")}, ensure_ascii=False, indent=1))
