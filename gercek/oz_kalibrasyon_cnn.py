"""F1 (62. dal; ön kayıt docs/superpowers/specs/2026-11-26-cnn-sertifika-f1-onkayit.md): 41. dalın öz kalibrasyon sertifikasını
ve DM yan bant cetvelini 18. dalın evrişimli ağına (CNN) uygular. Neden: makalenin manşetindeki "saatte 1 yanlış alarm" CNN
sonucudur ve sertifika yalnız S/N kuralıyla koşulmuştu. Bağlı: cekirdek.kalibrasyon_denetci, gercek (oz_kalibrasyon, yan_bant,
katalog, kiyas), data/gercek/derin_ag (puanlar, resimler, meta).
"""
from __future__ import annotations

import json
import os
import sys

if __package__ in (None, ""):
    sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import numpy as np

from cekirdek.kalibrasyon_denetci import Aile, cetvel, denetle, poisson_araligi

KOK = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DA = os.path.join(KOK, "data", "gercek", "derin_ag")
CIKTI = os.path.join(KOK, "data", "gercek", "oz_kalibrasyon")
B_YON = [f"d{k}" for k in range(9, 21)]
C_YON = [f"d{k}" for k in range(21, 25)]
KUME_DM = (612.0, 620.0)          # değişke ii: yan bant kümelenmesi (19. dal eki)
DOSYA_SONU = ("57644", 5960.0)    # değişke iii: bilinen dosya sonu kalıntısı (13. dal)


def degiskede(gun: str, t_s: float, dm: float, degiske: str) -> bool:
    """Aday, önceden belirlenmiş duyarlılık değişkesinde (i, ii, iii) sayılır mı."""
    if degiske == "i":
        return True
    if KUME_DM[0] <= dm <= KUME_DM[1]:
        return False
    if degiske == "ii":
        return True
    if degiske == "iii":
        return not (gun == DOSYA_SONU[0] and t_s > DOSYA_SONU[1])
    raise ValueError(degiske)


def birlesik_aralik(gunler: list[dict]) -> dict:
    """İki günün C ailesi sayımlarını birleştirir (Garwood %95). Bir gün "aralikli" ise gün aralıklarının birleşimi."""
    k = sum(g["C_sayim"] for g in gunler)
    s = sum(g["C_saat"] for g in gunler)
    lo, hi = poisson_araligi(int(k))
    out = {"durum": "gecerli", "nokta": k / s, "alt": lo / s, "ust": hi / s, "sayim": k, "saat": s}
    if any(g["durum"] != "gecerli" for g in gunler):
        out.update({"durum": "aralikli", "alt": min(g["alt"] for g in gunler), "ust": max(g["ust"] for g in gunler)})
    return out


def yazma_kurali(uyumlu: dict) -> str:
    """Ön kayıttaki makaleye yazma kuralı: değişke → cetvel sertifikayla uyumlu mu."""
    if uyumlu["i"]:
        return "uyumlu"
    if not uyumlu["ii"] and not uyumlu["iii"]:
        return "ucunde_uyumsuz"
    return "yalniz_i_ii"


def _veri():
    R = np.load(os.path.join(DA, "resimler.npz"))
    P = np.nan_to_num(np.load(os.path.join(DA, "puanlar.npz"))["tam"]).astype(np.float64)
    M = np.load(os.path.join(DA, "meta.npz"))["maskeli"]
    return R, P, M


def _katalogda(R, il_idx, gun):
    from gercek.katalog import katalog_oku
    from gercek.kiyas import Aday, eslestir
    ad = [Aday(float(R["t_s"][k]), float(R["dm"][k]), float(R["w_s"][k]), float(R["snr"][k])) for k in il_idx]
    es = {id(v) for v in eslestir([d for d in katalog_oku() if d.gun == gun], ad).values()}
    return np.array([id(a) in es for a in ad], bool)


def aile_gun(gun: str) -> tuple[Aile, dict]:
    """Gün başına C ailesi (eşik d9–d20, denetim d21–d24), CNN puanlarıyla. (a) ölçülmedi; (b) S1 ile aynı (S/N)."""
    from gercek.dunya_analiz import icinde
    from gercek.oz_kalibrasyon import _arecibo_temel, alet_bolgesinde
    from moduller.rf.sifir_aileleri import AILELER
    R, P, M = _veri()
    sureler, oku, ileri, maske, saat, kat = _arecibo_temel()
    gm = R["gun"] == gun
    dunya = (R["kaynak"] == "dunya_aday") & ~M & gm
    B = dunya & np.isin(R["yon"], B_YON)
    C = dunya & np.isin(R["yon"], C_YON)
    s1 = saat[gun]
    # (b): alet bölgesindeki adayların S/N'si — gerçek (ileri, katalog dışı, maske dışı) ve B dünyaları (önbellek taraması)
    from gercek.oz_kalibrasyon import _katalog_disi
    g_alet = np.array([a.snr for a in _katalog_disi(ileri[gun], kat, gun)
                       if not icinde(a.t_s, maske[gun]) and alet_bolgesinde(a.dm, a.snr)])
    d_alet = np.array([a.snr for y in B_YON for a in oku(gun, y)
                       if not icinde(a.t_s, maske[gun]) and alet_bolgesinde(a.dm, a.snr)])
    aile = Aile("C", AILELER["C"], P[B], s1 * len(B_YON), P[C], s1 * len(C_YON), None, g_alet, d_alet, s1,
                s1 * len(B_YON))
    return aile, {"saat": s1, "B": np.flatnonzero(B), "maske": maske[gun]}


def cetvel_gun(gun: str, esik: float, degiske: str) -> dict:
    """Gün başına yan bant sayımı k_g (ileri, katalog dışı, maske dışı, puan ≥ eşik, değişkede) ve pay f_g."""
    from gercek.dunya_analiz import icinde
    from gercek.yan_bant import bolge
    R, P, M = _veri()
    _, ek = aile_gun(gun)
    il = np.flatnonzero((R["yon"] == "ileri") & (R["gun"] == gun) & (P >= esik))
    kd = ~_katalogda(R, il, gun)
    k = 0
    for j, dis in zip(il, kd):
        t, dm = float(R["t_s"][j]), float(R["dm"][j])
        if dis and bolge(dm) == "Y" and not icinde(t, ek["maske"]) and degiskede(gun, t, dm, degiske):
            k += 1
    b = ek["B"][P[ek["B"]] >= esik]
    yb = [bolge(float(R["dm"][j])) == "Y" and degiskede(gun, float(R["t_s"][j]), float(R["dm"][j]), degiske) for j in b]
    f = float(np.mean(yb)) if len(yb) else float("nan")
    return {"k": k, "f": f, "n_B_ustu": int(len(b)), "saat": ek["saat"]}


def _jsonla(o):
    if isinstance(o, dict):
        return {k: _jsonla(v) for k, v in o.items()}
    if isinstance(o, (list, tuple)):
        return [_jsonla(v) for v in o]
    if isinstance(o, (np.floating, np.integer, np.bool_)):
        return o.item()
    return o


def calistir() -> dict:
    s = json.load(open(os.path.join(DA, "sonuc.json"), encoding="utf-8"))
    gunler, sert = [], {}
    g0 = True
    for g, o in s["tam"]["gunler"].items():
        aile, _ = aile_gun(g)
        c = denetle([aile])
        sert[g] = c
        kB = int(np.sum(aile.esik_puan >= c["esik"]))
        kC = int(np.sum(aile.denetim_puan >= c["esik"]))
        g0 &= abs(c["esik"] - o["esik"]) <= 1e-12 and kB == o["B_ustu"] and kC == o["C_ustu"]
        a = c["aileler"]["C"]
        gunler.append({"gun": g, "durum": c["durum"], "C_sayim": a["sayim"], "C_saat": a["saat"],
                       "alt": c["hiz"]["alt"], "ust": c["hiz"]["ust"], "esik": c["esik"]})
    if not g0:
        return {"G0": "TUTMADI", "gunler": gunler, "sertifika": sert}
    bir = birlesik_aralik(gunler)
    birlesik = {"hiz": {"nokta": bir["nokta"], "alt": bir["alt"], "ust": bir["ust"]}, "durum": bir["durum"]}
    cetveller, uyum = {}, {}
    for d in ("i", "ii", "iii"):
        parca = {gg["gun"]: cetvel_gun(gg["gun"], gg["esik"], d) for gg in gunler}
        k = sum(p["k"] for p in parca.values())
        etkin = sum(p["saat"] * p["f"] for p in parca.values())
        cv = cetvel(birlesik, k, etkin)
        cetveller[d] = {"gunler": parca, "k": k, "etkin_saat": etkin, **cv}
        uyum[d] = bool(cv["uyumlu"])
    out = {"G0": "TUTTU", "gunler": gunler, "sertifika": sert, "birlesik": bir, "cetvel": cetveller, "uyumlu": uyum,
           "G1": "TUTTU" if not uyum["i"] else "TUTMADI", "yazma_kurali": yazma_kurali(uyum)}
    os.makedirs(CIKTI, exist_ok=True)
    with open(os.path.join(CIKTI, "F1_cnn.json"), "w", encoding="utf-8") as f:
        json.dump(_jsonla(out), f, ensure_ascii=False, indent=1, default=float)
    return out


if __name__ == "__main__":
    o = calistir()
    print(json.dumps(_jsonla({k: v for k, v in o.items() if k != "sertifika"}), ensure_ascii=False, indent=1, default=float))
