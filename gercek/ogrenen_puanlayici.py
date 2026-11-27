"""Öğrenen puanlayıcının gerçek veride eğitimi ve çekirdeğe bağlanması (23. dal, yol haritası 6a; ön kayıt:
docs/superpowers/specs/2026-11-12-ogrenen-puanlayici-design.md). Etiket: katalogla eşleşen ileri aday = gerçek, sıfır dünya
adayı = yanlış. Kova kararı (aday / bilinen / BİLİNMİYOR) BirlesikPuanlayici'nın dağılımından; hiçbir aday silinmez.
Bağlı: cekirdek.ogrenme, cekirdek.puanlayici, cekirdek.kovalar, gercek.dunya_analiz (maske, binom), gercek.siniflandirici
(eşik), gercek.kiyas (eşleştirme), moduller.rf.imzalar.
"""
from __future__ import annotations

import json
import os
import sys

if __package__ in (None, ""):
    sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import numpy as np

from cekirdek.kovalar import BucketStore, Candidate
from cekirdek.modul_arayuzu import Component, Provenance, Signature
from cekirdek.ogrenme import (MLP, LojistikRegresyon, MahalanobisAcikKume, Standartlastirici, ece, model_kaydet,
                              sicaklik_bul, softmax)
from cekirdek.puanlayici import UNKNOWN, BirlesikPuanlayici, OgrenenPuanlayici, RuleBasedScorer
from gercek.aday_ozellik import OZELLIKLER
from gercek.kiyas import Aday, eslestir
from moduller.rf.imzalar import RF_IMZALARI

KOK = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CIKTI = os.path.join(KOK, "data", "gercek", "ogrenen")
ILERI_KUME = os.path.join(KOK, "data", "gercek", "siniflandirici_svd_prizma", "kume.csv")
DUNYA_KUME = os.path.join(KOK, "data", "gercek", "dunya", "kume.csv")
KAPSAM = ("yanlis_alarm", "frb_tek_darbe")   # sınıf sırası: 0 = yanlış alarm, 1 = gerçek darbe
A_YON = [f"d{k}" for k in range(1, 9)]
B_YON = [f"d{k}" for k in range(9, 21)]
C_YON = [f"d{k}" for k in range(21, 25)]
DM_PENCERE = (560.0, 575.0)
# 26. dal (kullanıcının "asimetrik yabancılık" önerisi; ön kayıt Ek 1): bu özelliklerin YALNIZ artı ("daha darbe gibi")
# yöndeki aşırılığı açık küme uzaklığına katılmaz. Model, özellikler ve sınıflandırıcı olasılıkları değişmez.
TEK_YONLU = ("tayf_kesir",)
SURUM = "ogrenen-23"


class YanlisAlarmImza(Signature):
    """Gürültü/parazit kaynaklı yanlış aday. Kural tabanlı tanıyamaz (match = 0); yalnız öğrenen puanlar."""

    name = "yanlis_alarm"

    def features(self, component: Component) -> np.ndarray:
        return np.zeros(0)

    def match(self, component: Component) -> float:
        return 0.0


IMZALAR: list[Signature] = list(RF_IMZALARI) + [YanlisAlarmImza()]


# ---------------------------------------------------------------- yardımcılar


def ozellik(r: dict) -> np.ndarray:
    return np.array([float(r[k]) for k in OZELLIKLER])


def _X(rows) -> np.ndarray:
    return np.array([ozellik(r) for r in rows]).reshape(-1, len(OZELLIKLER))


def wilson(k: int, n: int, z: float = 1.959964) -> tuple[float, float]:
    if n == 0:
        return 0.0, 1.0
    p = k / n
    m = z * z / n
    c = (p + m / 2) / (1 + m)
    h = z * np.sqrt(p * (1 - p) / n + m / (4 * n)) / (1 + m)
    return float(max(c - h, 0.0)), float(min(c + h, 1.0))


def ece_ust(P: np.ndarray, y: np.ndarray, n: int = 1000, tohum: int = 0, yuzde: float = 95.0) -> float:
    """ECE'nin bootstrap üst yüzdeliği."""
    rng = np.random.default_rng(tohum)
    y = np.asarray(y)
    v = [ece(P[i], y[i]) for i in (rng.integers(0, len(y), len(y)) for _ in range(n))]
    return float(np.percentile(v, yuzde))


def tek_cift(rows: list[dict]) -> tuple[list[dict], list[dict]]:
    """Zamana göre sırala; çift sıralar eğitim, tek sıralar değerlendirme."""
    s = sorted(rows, key=lambda r: float(r["t_s"]))
    return s[0::2], s[1::2]


def katalog_etiketi(rows: list[dict], katalog) -> list[int]:
    """Gün gün bire bir eşleşme (gercek.kiyas.eslestir): eşleşen satır 1, öbürleri 0."""
    out = [0] * len(rows)
    for g in sorted({r["gun"] for r in rows}):
        idx = [i for i, r in enumerate(rows) if r["gun"] == g]
        ad = [Aday(float(rows[i]["t_s"]), float(rows[i]["dm"]), float(rows[i]["w_s"]), float(rows[i]["snr"])) for i in idx]
        es = {id(a) for a in eslestir([d for d in katalog if d.gun == g], ad).values()}
        for i, a in zip(idx, ad):
            out[i] = int(id(a) in es)
    return out


def _bulunan(rows, kabul, katalog) -> set:
    out = set()
    for g in sorted({r["gun"] for r in rows}):
        ad = [Aday(float(r["t_s"]), float(r["dm"]), float(r["w_s"]), float(r["snr"]))
              for r, k in zip(rows, kabul) if k and r["gun"] == g]
        out |= set(eslestir([d for d in katalog if d.gun == g], ad))
    return out


# ---------------------------------------------------------------- eğitim, puanlayıcı, kova


def paket_egit(Xp: np.ndarray, Xn: np.ndarray, tohum: int = 0) -> dict:
    """Olumlu (1) ve olumsuz (0) özelliklerden OgrenenPuanlayici paketi. Sınıf başına %20 doğrulama (katmanlı); lojistik
    ve MLP doğrulama NLL'siyle seçilir (8./15. daldaki tarif); sıcaklık ve Mahalanobis yüzdelikleri doğrulamadan."""
    X = np.vstack([Xn, Xp])
    y = np.r_[np.zeros(len(Xn), int), np.ones(len(Xp), int)]
    rng = np.random.default_rng(tohum)
    d = np.zeros(len(y), bool)
    for c in (0, 1):
        i = np.flatnonzero(y == c)
        d[rng.choice(i, max(int(round(0.2 * i.size)), 1), replace=False)] = True
    olcek = Standartlastirici().uydur(X[~d])
    Ze, Zd = olcek.donustur(X[~d]), olcek.donustur(X[d])
    adaylar = {"lojistik": LojistikRegresyon(2).egit(Ze, y[~d], adim=2000),
               "mlp": MLP(2, gizli=32, tohum=tohum).egit(Ze, y[~d], adim=3000, oran=0.01)}
    nll = {a: float(-np.mean(np.log(np.clip(softmax(m.logit(Zd))[np.arange(d.sum()), y[d]], 1e-12, None))))
           for a, m in adaylar.items()}
    sec = min(nll, key=nll.get)
    T = sicaklik_bul(adaylar[sec].logit(Zd), y[d])
    acik = MahalanobisAcikKume().uydur(Ze, y[~d], Zd, y[d])
    return {"siniflar": list(KAPSAM), "olcek": olcek, "model": adaylar[sec], "sicaklik": T, "acik_kume": acik,
            "bilgi": {"secilen": sec, "dogrulama_nll": nll, "sicaklik": T, "n_olumlu": int(len(Xp)),
                      "n_olumsuz": int(len(Xn)), "ozellikler": list(OZELLIKLER)}}


def p_ikili(paket: dict, X: np.ndarray) -> np.ndarray:
    """Açık küme payı katılmamış, sıcaklıkla ölçeklenmiş ikili olasılık (ECE için)."""
    if len(X) == 0:
        return np.zeros((0, 2))
    return paket["model"].olasilik(paket["olcek"].donustur(X), paket["sicaklik"])


def aday_bileseni(r: dict) -> Component:
    """Tarama adayı → çekirdek bileşeni. Provenance 'tek_darbe' (adayı tek darbe araması çıkardı); veri taşınmaz,
    özellikler params['ozellik']'te."""
    return Component(params={"gun": r.get("gun"), "t_s": float(r["t_s"]), "dm": float(r["dm"]), "w_s": float(r["w_s"]),
                             "snr": float(r["snr"]), "ozellik": ozellik(r)},
                     provenance=Provenance("tek_darbe", 0, 0, None), data=np.zeros(1))


def _bilesen_ozelligi(c: Component) -> np.ndarray:
    """Aday özelliği yoksa (ör. canlı döngüdeki RF tek darbe bileşeni) NaN: öğrenen payını BİLİNMİYOR'a verir."""
    o = c.params.get("ozellik")
    return np.full(len(OZELLIKLER), np.nan) if o is None else np.asarray(o, float)


def birlesik(paket: dict) -> BirlesikPuanlayici:
    return BirlesikPuanlayici(RuleBasedScorer(), OgrenenPuanlayici(_bilesen_ozelligi, paket), KAPSAM)


def aday_puani(d: dict, tur: str) -> float:
    if tur == "p_frb":
        return float(d["frb_tek_darbe"])
    if tur == "bilinen_degil":
        return float(1.0 - d["yanlis_alarm"])
    raise ValueError(f"bilinmeyen puan türü: {tur}")


def kova_karari(d: dict, puan: float, esik: float) -> str:
    bilinen = max((v for k, v in d.items() if k != UNKNOWN), default=0.0)
    if d.get(UNKNOWN, 0.0) >= bilinen:
        return "BILINMIYOR"
    return "aday" if puan >= esik else "bilinen"


def dagilimlar(rows, pu) -> list[dict]:
    return [pu.score(aday_bileseni(r), IMZALAR) for r in rows]


def kovala(rows, pu, esik: float, puan_turu: str, dag: list[dict] | None = None):
    """Her adayı kova deposuna ekler (silme yok, geçmiş yazılır). Dönüş: (depo, kararlar, puanlar)."""
    dag = dag if dag is not None else dagilimlar(rows, pu)
    store = BucketStore()
    kararlar, puanlar = [], []
    for i, (r, d) in enumerate(zip(rows, dag)):
        p = aday_puani(d, puan_turu)
        k = kova_karari(d, p, esik)
        store.add(Candidate(id=f"a{i}", component_index=i, distribution=dict(d)),
                  f"23. dal kova kararı: {k} (puan {p:.4f}, eşik {esik:.4f})", SURUM, i)
        kararlar.append(k)
        puanlar.append(p)
    return store, kararlar, np.array(puanlar)


def _esik(puan_B: np.ndarray, saat: float) -> float:
    from gercek.siniflandirici import puan_esigi
    return puan_esigi(np.asarray(puan_B, float), saat, 1.0)


# ---------------------------------------------------------------- veri


def veri_yukle() -> dict:
    from gercek.dunya_analiz import MASKE_SNR, _oku, araliklar, icinde, maskeli_sure
    from gercek.katalog import KATALOG_YOLU, katalog_oku
    from gercek.zemin_yarisi import _sureler_yollar
    sureler, _ = _sureler_yollar()
    eski, dunya = _oku(ILERI_KUME), _oku(DUNYA_KUME)
    kat = katalog_oku(os.path.join(KOK, KATALOG_YOLU))
    maske = {g: araliklar([float(r["t_s"]) for r in eski if r["gun"] == g and r["kaynak"] == "ileri_aday"
                           and float(r["snr"]) >= MASKE_SNR], sureler[g]) for g in sureler}
    ileri = [r for r in eski if r["kaynak"] == "ileri_aday"]
    for r, e in zip(ileri, katalog_etiketi(ileri, kat)):
        r["etiket"] = e
    dz = [r for r in dunya if r["kaynak"] == "dunya_aday" and r["yon"] in A_YON + B_YON + C_YON
          and not icinde(float(r["t_s"]), maske[r["gun"]])]
    ek = [r for r in dunya if r["kaynak"] == "ekleme"]
    return {"sureler": sureler, "saat": {g: maskeli_sure(sureler[g], maske[g]) / 3600 for g in sureler},
            "katalog": kat, "ileri": ileri, "dunya": dz, "ekleme": ek}


def _sec(rows, gun, yonler=None):
    return [r for r in rows if r["gun"] == gun and (yonler is None or r["yon"] in yonler)]


# ---------------------------------------------------------------- ön ölçüm


YAPILANDIRMALAR = [("katalog", "p_frb"), ("katalog", "bilinen_degil"), ("katalog+ekleme", "p_frb"),
                   ("katalog+ekleme", "bilinen_degil")]   # sıra = eşitlikte tercih (basit önce)


def on_olcum(V: dict, gun: str = "57644") -> dict:
    """Yalnız 57644 ve d1–d8: d1–d4 eğitim, d5–d6 eşik, d7–d8 değerlendirme; katalog olumluları tek/çift bölünür."""
    pos = [r for r in V["ileri"] if r["gun"] == gun and r["etiket"] == 1]
    pe, pd = tek_cift(pos)
    n_tr, n_B, n_C = (_sec(V["dunya"], gun, [f"d{k}" for k in ks]) for ks in ((1, 2, 3, 4), (5, 6), (7, 8)))
    ek_tr = _sec(V["ekleme"], gun, ["d1", "d2", "d3", "d4"])
    saat_B = 2 * V["saat"][gun]
    snr_esik = _esik(np.array([float(r["snr"]) for r in n_B]), saat_B)
    k_snr = int(sum(float(r["snr"]) >= snr_esik for r in pd))
    out = {"gun": gun, "n_olumlu_egitim": len(pe), "n_olumlu_deger": len(pd), "n_ekleme": len(ek_tr),
           "n_olumsuz": {"egitim": len(n_tr), "esik": len(n_B), "deger": len(n_C)}, "saat_esik": saat_B,
           "snr_kural": {"esik": snr_esik, "bulunan": k_snr}, "yapilandirmalar": []}
    for olumlu, tur in YAPILANDIRMALAR:
        Xp = _X(pe + (ek_tr if olumlu == "katalog+ekleme" else []))
        paket = paket_egit(Xp, _X(n_tr))
        pu = birlesik(paket)
        dB, dD, dC = dagilimlar(n_B, pu), dagilimlar(pd, pu), dagilimlar(n_C, pu)
        esik = _esik(np.array([aday_puani(d, tur) for d in dB]), saat_B)
        _, kD, puanD = kovala(pd, pu, esik, tur, dD)
        _, kC, puanC = kovala(n_C, pu, esik, tur, dC)
        P = np.vstack([p_ikili(paket, _X(pd)), p_ikili(paket, _X(n_C))])
        y = np.r_[np.ones(len(pd), int), np.zeros(len(n_C), int)]
        k = int(np.sum(puanD >= esik))
        uC = int(sum(x == "BILINMIYOR" for x in kC))
        out["yapilandirmalar"].append({
            "olumlu": olumlu, "puan": tur, "model": paket["bilgi"]["secilen"], "sicaklik": paket["sicaklik"],
            "esik": esik, "bulunan": k, "n": len(pd), "geri_kazanim": k / max(len(pd), 1),
            "C_esik_ustu": int(np.sum(puanC >= esik)), "ece": ece(P, y), "ece_ust": ece_ust(P, y),
            "C_bilinmiyor": uC, "n_C": len(n_C),
            "deger_bilinmiyor": int(sum(x == "BILINMIYOR" for x in kD))})
    en = max(out["yapilandirmalar"], key=lambda c: c["bulunan"])   # max ilkini döndürür: eşitlikte basit olan
    out["secilen"] = {"olumlu": en["olumlu"], "puan": en["puan"]}
    out["esikler"] = {"R_min": wilson(en["bulunan"], en["n"])[0], "E_max": en["ece_ust"],
                      "U_max": wilson(en["C_bilinmiyor"], en["n_C"])[1]}
    return out


# ---------------------------------------------------------------- asıl sınama


def asil_sinama(V: dict, secim: dict, esikler: dict, kaydet: bool = True, paketler: dict | None = None) -> dict:
    """paketler verilirse ({gün: paket}) modeller yeniden eğitilmez; dondurulmuş paketler kullanılır (26. dal)."""
    from gercek.dunya_analiz import binom_cift_yonlu
    from gercek.geri_bulma import mcnemar_tek_yonlu
    gunler = sorted(V["sureler"])
    olumlu, tur = secim["olumlu"], secim["puan"]
    kat = V["katalog"]
    out = {"secim": secim, "esikler": esikler, "katlar": {}}
    bul_o, bul_k = set(), set()
    P_all, y_all = [], []
    uC = nC_top = nB_ust = nC_ust = 0
    tB = tC = 0.0
    eslesen_top = 0
    kova_say = {"aday": 0, "bilinen": 0, "BILINMIYOR": 0}
    u_kat = [0, 0]
    u_disi = [0, 0]
    disi_kabul = []
    for g in gunler:
        h = [x for x in gunler if x != g][0]
        pos = [r for r in V["ileri"] if r["gun"] == h and r["etiket"] == 1]
        if olumlu == "katalog+ekleme":
            pos = pos + _sec(V["ekleme"], h, A_YON)
        paket = paketler[g] if paketler is not None else paket_egit(_X(pos), _X(_sec(V["dunya"], h, A_YON)))
        if kaydet and paketler is None:
            os.makedirs(CIKTI, exist_ok=True)
            model_kaydet(os.path.join(CIKTI, f"model_sina_{g}.json"), {**paket, "bilgi": {
                **paket["bilgi"], "egitim_gunu": h, "sinanan_gun": g, "secim": secim, "imzalar": [s.name for s in IMZALAR]}})
        pu = birlesik(paket)
        B, C, I = _sec(V["dunya"], g, B_YON), _sec(V["dunya"], g, C_YON), [r for r in V["ileri"] if r["gun"] == g]
        sB, sC = 12 * V["saat"][g], 4 * V["saat"][g]
        dB = dagilimlar(B, pu)
        puanB = np.array([aday_puani(d, tur) for d in dB])
        esik = _esik(puanB, sB)
        _, kC, puanC = kovala(C, pu, esik, tur)
        _, kI, puanI = kovala(I, pu, esik, tur)
        kabul = puanI >= esik
        snrB = np.array([float(r["snr"]) for r in B])
        esik_snr = _esik(snrB, sB)
        kabul_snr = np.array([float(r["snr"]) >= esik_snr for r in I])
        bo, bk = _bulunan(I, kabul, kat), _bulunan(I, kabul_snr, kat)
        bul_o |= bo
        bul_k |= bk
        et = np.array([r["etiket"] for r in I])
        eslesen_top += int(et.sum())
        P_all.append(np.vstack([p_ikili(paket, _X([r for r in I if r["etiket"] == 1])), p_ikili(paket, _X(C))]))
        y_all.append(np.r_[np.ones(int(et.sum()), int), np.zeros(len(C), int)])
        uC += sum(x == "BILINMIYOR" for x in kC)
        nC_top += len(C)
        b_ust, c_ust = int(np.sum(puanB >= esik)), int(np.sum(puanC >= esik))
        nB_ust, nC_ust, tB, tC = nB_ust + b_ust, nC_ust + c_ust, tB + sB, tC + sC
        for x in kI:
            kova_say[x] += 1
        for r, x, kb, pp in zip(I, kI, kabul, puanI):
            hedef = u_kat if r["etiket"] == 1 else u_disi
            hedef[0] += x == "BILINMIYOR"
            hedef[1] += 1
            if kb and r["etiket"] == 0:
                disi_kabul.append({"gun": g, "t_s": float(r["t_s"]), "dm": float(r["dm"]), "w_ms": float(r["w_s"]) * 1e3,
                                   "snr": float(r["snr"]), "puan": float(pp),
                                   "kova": x})
        out["katlar"][g] = {"egitim_gunu": h, "model": paket["bilgi"]["secilen"], "sicaklik": paket["sicaklik"],
                            "n_olumlu": len(pos), "esik": esik, "esik_snr": esik_snr, "n_B": len(B), "n_C": len(C),
                            "n_ileri": len(I), "eslesen_aday": int(et.sum()),
                            "bulunan_ogrenen": len(bo), "bulunan_kural": len(bk),
                            "B_ustu": b_ust, "C_ustu": c_ust, "C_bilinmiyor": int(sum(x == "BILINMIYOR" for x in kC)),
                            "kabul_ileri": int(kabul.sum()), "kabul_ileri_kural": int(kabul_snr.sum()),
                            "katalog_disi_kabul": int(np.sum(kabul & (et == 0))),
                            "katalog_disi_kabul_kural": int(np.sum(kabul_snr & (et == 0))),
                            "kova": {k: int(sum(x == k for x in kI)) for k in ("aday", "bilinen", "BILINMIYOR")}}
    kim = [d.kimlik for d in kat]
    v = lambda s: np.array([k in s for k in kim])
    p1 = mcnemar_tek_yonlu(v(bul_k), v(bul_o))
    oran = len(bul_o) / max(eslesen_top, 1)
    P, y = np.vstack(P_all), np.concatenate(y_all)
    e = ece(P, y)
    u_oran = uC / max(nC_top, 1)
    p4 = binom_cift_yonlu(nC_ust, nB_ust + nC_ust, tC / (tB + tC)) if tB + tC else 1.0
    out["K1"] = {"ogrenen": len(bul_o), "kural": len(bul_k), "n_katalog": len(kim), "eslesen_aday": eslesen_top,
                 "oran": oran, "R_min": esikler["R_min"], "yalniz_ogrenen": len(bul_o - bul_k),
                 "yalniz_kural": len(bul_k - bul_o), "p": p1,
                 "karar": "TUTTU" if (p1 < 0.05 and oran >= esikler["R_min"]) else "TUTMADI"}
    out["K2"] = {"ece": e, "E_max": esikler["E_max"], "n": int(len(y)), "n_olumlu": int(y.sum()),
                 "karar": "TUTTU" if e <= esikler["E_max"] else "TUTMADI"}
    out["K3"] = {"C_bilinmiyor": int(uC), "n_C": nC_top, "oran": u_oran, "U_max": esikler["U_max"],
                 "karar": "TUTTU" if u_oran <= esikler["U_max"] else "TUTMADI"}
    out["K4"] = {"B_ustu": nB_ust, "C_ustu": nC_ust, "B_saat": tB, "C_saat": tC, "B_hiz": nB_ust / tB,
                 "C_hiz": nC_ust / tC, "p": p4, "karar": "TUTTU" if p4 >= 0.01 else "TUTMADI"}
    disi_kabul.sort(key=lambda a: -a["puan"])
    out["rapor"] = {"kova_ileri": kova_say, "bilinmiyor_katalog": u_kat, "bilinmiyor_katalog_disi": u_disi,
                    "katalog_disi_kabul": len(disi_kabul),
                    "katalog_disi_dm_pencere": int(sum(DM_PENCERE[0] <= a["dm"] <= DM_PENCERE[1] for a in disi_kabul)),
                    "katalog_disi": disi_kabul}
    return out


# ---------------------------------------------------------------- 26. dal: asimetrik yabancılık (ön kayıt Ek 1)


def dondurulmus_paketler(asimetrik: bool, kok: str = CIKTI) -> dict:
    from cekirdek.ogrenme import model_yukle
    out = {}
    for g in ("57644", "57645"):
        p = model_yukle(os.path.join(kok, f"model_sina_{g}.json"))
        out[g] = asimetrik_yap(p) if asimetrik else p
    return out


def asim_on_olcum(V: dict) -> dict:
    """YALNIZ eğitim verisi: her katın modeli, kendi EĞİTİM gününün A dünyaları (d1–d8) ve eğitim olumluları üzerinde
    asimetrik kuralla ve kuralsız puanlanır; kova değişimleri sayılır. Eşik: o katın dondurulmuş eşiği (sonuc.json)."""
    with open(os.path.join(CIKTI, "sonuc.json"), encoding="utf-8") as f:
        s = json.load(f)
    tur = s["secim"]["puan"]
    p0, p1 = dondurulmus_paketler(False), dondurulmus_paketler(True)
    out = {}
    for g in ("57644", "57645"):
        h, esik = s["katlar"][g]["egitim_gunu"], s["katlar"][g]["esik"]
        A = _sec(V["dunya"], h, A_YON)
        pos = [r for r in V["ileri"] if r["gun"] == h and r["etiket"] == 1]
        satir = {}
        for ad, rows in (("A", A), ("olumlu", pos)):
            _, k0, _ = kovala(rows, birlesik(p0[g]), esik, tur)
            _, k1, _ = kovala(rows, birlesik(p1[g]), esik, tur)
            asim = p1[g]["acik_kume"].sinir_asimi(p1[g]["olcek"].donustur(_X(rows))) if rows else np.zeros(0, bool)
            satir[ad] = {"n": len(rows), "degisen": int(sum(a != b for a, b in zip(k0, k1))),
                         "aday_olan": int(sum(a != "aday" and b == "aday" for a, b in zip(k0, k1))),
                         "bilinmiyor_once": int(sum(a == "BILINMIYOR" for a in k0)),
                         "bilinmiyor_sonra": int(sum(b == "BILINMIYOR" for b in k1)), "sinir_asimi": int(asim.sum())}
        out[g] = {"egitim_gunu": h, **satir}
    nA = sum(o["A"]["n"] for o in out.values())
    kA = sum(o["A"]["aday_olan"] for o in out.values())
    out["A_aday_olan_toplam"] = [kA, nA]
    out["A_aday_olan_wilson_ust"] = wilson(kA, nA)[1]
    return out


def asim_sinama(V: dict) -> dict:
    """Ek 1'in asıl sınaması: dondurulmuş kat modelleri kuralsız ve kurallı; E1–E4."""
    import math
    with open(os.path.join(CIKTI, "sonuc.json"), encoding="utf-8") as f:
        s23 = json.load(f)
    secim, esikler = s23["secim"], s23["esikler"]
    on = json.load(open(os.path.join(CIKTI, "asim_on_olcum.json"), encoding="utf-8"))
    p0, p1 = dondurulmus_paketler(False), dondurulmus_paketler(True)
    r0 = asil_sinama(V, secim, esikler, kaydet=False, paketler=p0)
    r1 = asil_sinama(V, secim, esikler, kaydet=False, paketler=p1)
    degisen, c_aday, n_C, bayrak = [], 0, 0, {"katalog": 0, "katalog_disi": 0, "C": 0}
    parlak = []
    for g in ("57644", "57645"):
        e0, e1 = r0["katlar"][g]["esik"], r1["katlar"][g]["esik"]
        pk1 = {"pu": birlesik(p1[g]), "paket": p1[g], "esik": e1, "puan_turu": secim["puan"]}
        pk0 = {"pu": birlesik(p0[g]), "paket": p0[g], "esik": e0, "puan_turu": secim["puan"]}
        C, I = _sec(V["dunya"], g, C_YON), [r for r in V["ileri"] if r["gun"] == g]
        n_C += len(C)
        for kume, rows in (("C", C), ("ileri", I)):
            for r in rows:
                a0, a1 = aday_degerlendir(pk0, r), aday_degerlendir(pk1, r)
                if a1["sinir_asimi"]:
                    bayrak["C" if kume == "C" else ("katalog" if r["etiket"] == 1 else "katalog_disi")] += 1
                if kume == "C" and a0["kova"] != "aday" and a1["kova"] == "aday":
                    c_aday += 1
                if kume == "ileri" and r["etiket"] == 1 and float(r["snr"]) >= 40:
                    parlak.append({"gun": g, "t_s": float(r["t_s"]), "snr": float(r["snr"]), "once": a0["kova"],
                                   "sonra": a1["kova"], "bilinmiyor_ham": a1["bilinmiyor_ham"], "bilinmiyor": a1["bilinmiyor"]})
                if a0["kova"] != a1["kova"]:
                    degisen.append({"gun": g, "kume": kume, "etiket": r.get("etiket"), "t_s": float(r["t_s"]),
                                    "dm": float(r["dm"]), "snr": float(r["snr"]), "once": a0["kova"], "sonra": a1["kova"],
                                    "sinir_asimi": a1["sinir_asimi"]})
    sinir = max(math.ceil(on["A_aday_olan_wilson_ust"] * n_C) - 1, 0)
    out = {"esikler_kat": {g: [r0["katlar"][g]["esik"], r1["katlar"][g]["esik"]] for g in r0["katlar"]},
           "K_kuralsiz": {k: r0[k] for k in ("K1", "K2", "K3", "K4")},
           "K_kurali": {k: r1[k] for k in ("K1", "K2", "K3", "K4")},
           "E1": {"C_aday_olan": c_aday, "n_C": n_C, "sinir": sinir, "karar": "TUTTU" if c_aday <= sinir else "TUTMADI"},
           "E2": {"bulunan": r1["K1"]["ogrenen"], "en_az": 91, "karar": "TUTTU" if r1["K1"]["ogrenen"] >= 91 else "TUTMADI"},
           "E3": {"K3": r1["K3"]["karar"], "K4": r1["K4"]["karar"],
                  "karar": "TUTTU" if r1["K3"]["karar"] == r1["K4"]["karar"] == "TUTTU" else "TUTMADI"},
           "E4": {"parlak": parlak, "bilinmiyor_sonra": sum(p["sonra"] == "BILINMIYOR" for p in parlak)},
           "rapor": {"bayrak": bayrak, "degisen": degisen}}
    out["benimsendi"] = all(out[k]["karar"] == "TUTTU" for k in ("E1", "E2", "E3"))
    return out


def tum_model(V: dict, secim: dict) -> str:
    """İşletim modeli: iki günün tüm A dünyaları ve katalog olumlularıyla. SINANMADI (çapraz sınamanın dışında)."""
    pos = [r for r in V["ileri"] if r["etiket"] == 1]
    neg = [r for r in V["dunya"] if r["yon"] in A_YON]
    if secim["olumlu"] == "katalog+ekleme":
        pos = pos + [r for r in V["ekleme"] if r["yon"] in A_YON]
    paket = paket_egit(_X(pos), _X(neg))
    yol = os.path.join(CIKTI, "model_tum.json")
    model_kaydet(yol, {**paket, "bilgi": {**paket["bilgi"], "secim": secim, "not": "çapraz sınama dışında; sınanmadı",
                                          "imzalar": [s.name for s in IMZALAR]}})
    return yol


# ---------------------------------------------------------------- rapor


def rapor_yaz(on: dict, s: dict) -> str:
    k1, k2, k3, k4, r = s["K1"], s["K2"], s["K3"], s["K4"], s["rapor"]
    onceki = None
    yol15 = os.path.join(KOK, "data", "gercek", "dunya", "sonuc.json")
    if os.path.isfile(yol15):
        with open(yol15, encoding="utf-8") as f:
            onceki = json.load(f).get("H7", {}).get("yeni")
    md = ["# Öğrenen puanlayıcı gerçek veride (23. dal, yol haritası 6a)", "",
          "Ön kayıt: `docs/superpowers/specs/2026-11-12-ogrenen-puanlayici-design.md` (yöntem → ön ölçüm → eşikler → asıl "
          "sınama). Kod: `gercek/ogrenen_puanlayici.py`, `cekirdek/puanlayici.py` (`BirlesikPuanlayici`). Veri: FRB 121102, "
          "iki gün; etiket: katalogla eşleşen ileri aday = gerçek, sıfır dünya adayı = yanlış. Modeller: `data/gercek/ogrenen/`.", "",
          "## Ön ölçüm (57644, yalnız d1–d8; asıl sınamadan önce)", "",
          "| Olumlu | Aday puanı | Model | Eşik | Bulunan / değerlendirme | ECE (üst %95) | d7–d8 BİLİNMİYOR |",
          "|---|---|---|---|---|---|---|"]
    for c in on["yapilandirmalar"]:
        md.append(f"| {c['olumlu']} | {c['puan']} | {c['model']} | {c['esik']:.4f} | {c['bulunan']} / {c['n']} | "
                  f"{c['ece']:.3f} ({c['ece_ust']:.3f}) | {c['C_bilinmiyor']} / {c['n_C']} |")
    e = on["esikler"]
    md += ["", f"S/N kuralı aynı kümede: {on['snr_kural']['bulunan']} / {on['n_olumlu_deger']} (eşik "
           f"{on['snr_kural']['esik']:.2f}). Seçilen: **{on['secilen']['olumlu']}, {on['secilen']['puan']}**. "
           f"Türetilen eşikler: R_min = {e['R_min']:.3f}, E_max = {e['E_max']:.3f}, U_max = {e['U_max']:.3f}.", "",
           "## Asıl sınama (gün bazlı çapraz)", "",
           "| Sınanan gün | Eğitim günü | Model | Eşik (puan) | Eşik (S/N) | Eşleşen aday | Öğrenen bulur | Kural bulur | "
           "Katalog dışı kabul (öğrenen / kural) | Kova: aday / bilinen / BİLİNMİYOR |", "|---|---|---|---|---|---|---|---|---|---|"]
    for g, o in s["katlar"].items():
        kv = o["kova"]
        md.append(f"| {g} | {o['egitim_gunu']} | {o['model']} | {o['esik']:.4f} | {o['esik_snr']:.2f} | {o['eslesen_aday']} | "
                  f"{o['bulunan_ogrenen']} | {o['bulunan_kural']} | {o['katalog_disi_kabul']} / {o['katalog_disi_kabul_kural']} | "
                  f"{kv['aday']} / {kv['bilinen']} / {kv['BILINMIYOR']} |")
    md += ["", "Not: 57644 katı, ön ölçümde 57644 kataloğunun görülmüş olması nedeniyle tam temiz değildir; temiz kat 57645.", "",
           f"- **K1 — geri kazanım (saatte ≤ 1 yanlış alarm, B dünya eşiği):** öğrenen {k1['ogrenen']} / {k1['n_katalog']}, "
           f"kural (S/N) {k1['kural']} / {k1['n_katalog']}; yalnız öğrenen {k1['yalniz_ogrenen']}, yalnız kural "
           f"{k1['yalniz_kural']}, McNemar tek yönlü p = {k1['p']:.2e}; öğrenenin oranı {k1['oran']:.3f} "
           f"(payda {k1['eslesen_aday']} eşleşen aday; R_min {k1['R_min']:.3f}) → **{k1['karar']}**.",
           f"- **K2 — kalibrasyon:** ECE = {k2['ece']:.3f} (n = {k2['n']}, olumlu {k2['n_olumlu']}; E_max {k2['E_max']:.3f}) "
           f"→ **{k2['karar']}**.",
           f"- **K3 — BİLİNMİYOR, C dünyalarında:** {k3['C_bilinmiyor']} / {k3['n_C']} = {k3['oran']:.3f} (U_max "
           f"{k3['U_max']:.3f}) → **{k3['karar']}**.",
           f"- **K4 — yanlış alarm hızı kontrolde:** B {k4['B_ustu']} ({k4['B_hiz']:.2f}/saat), C {k4['C_ustu']} "
           f"({k4['C_hiz']:.2f}/saat), koşullu binom p = {k4['p']:.3f} → **{k4['karar']}**.", "",
           "## Yalnız rapor (karar yok, keşif)", "",
           f"- İleri adayların kovaları (iki gün): aday {r['kova_ileri']['aday']}, bilinen {r['kova_ileri']['bilinen']}, "
           f"BİLİNMİYOR {r['kova_ileri']['BILINMIYOR']}. Hiçbir aday silinmedi (her biri kova deposunda, geçmişiyle).",
           f"- BİLİNMİYOR oranı: katalogla eşleşen ileri adaylarda {r['bilinmiyor_katalog'][0]} / {r['bilinmiyor_katalog'][1]}, "
           f"katalog dışı ileri adaylarda {r['bilinmiyor_katalog_disi'][0]} / {r['bilinmiyor_katalog_disi'][1]}.",
           f"- Katalog dışı kabul edilen ileri aday: {r['katalog_disi_kabul']}; {r['katalog_disi_dm_pencere']} tanesi DM "
           f"{DM_PENCERE[0]:g}–{DM_PENCERE[1]:g}'te. **Hipotez — doğrulanmadı.**"]
    if onceki is not None:
        md.append(f"- Yan yana (keşif, aynı dünya eşiği düzeni): 15. dalın eklemelerle eğitilen sınıflandırıcısı {onceki} / 133.")
    md += ["", "| Gün | t (s) | DM | W (ms) | S/N | Puan | Kova |", "|---|---|---|---|---|---|---|"]
    md += [f"| {a['gun']} | {a['t_s']:.2f} | {a['dm']:.1f} | {a['w_ms']:.1f} | {a['snr']:.1f} | {a['puan']:.3f} | {a['kova']} |"
           for a in r["katalog_disi"][:40]]
    md += ["", "Yorum: aşağıdaki \"Değerlendirme\" bölümü sonuçlar görüldükten sonra yazıldı.", ""]
    yol = os.path.join(KOK, "docs", "sonuclar", "ogrenen_puanlayici.md")
    with open(yol, "w", encoding="utf-8") as f:
        f.write("\n".join(md))
    return yol



# ---------------------------------------------------------------- canlı puanlama (25. dal; arayüz)


def asimetrik_yap(paket: dict, ozellikler=TEK_YONLU) -> dict:
    """Açık kümeye tavan koyar: seçili özelliklerde tavan = sınıf merkezlerinin en büyüğü (standart birimde), öbürlerinde
    sınırsız. Yerinde değiştirir ve paketi döndürür. Uzaklık yalnız azalabilir, dolayısıyla BİLİNMİYOR payı yalnız azalabilir."""
    a = paket["acik_kume"]
    tavan = np.full(a.merkez.shape[1], np.inf)
    for k in ozellikler:
        j = OZELLIKLER.index(k)
        tavan[j] = float(a.merkez[:, j].max())
    a.tavan = tavan
    return paket


def canli_puanlayici(gun: str, kok: str = CIKTI, asimetrik: bool = True) -> dict | None:
    """asimetrik: 26. dalda ön kayıtlı E1–E3 tuttuğu için varsayılan (data/gercek/ogrenen/asim_sonuc.json)."""
    """Canlı taramada `gun` için puanlayıcı: o günü SINAYAN katın modeli (öbür günde eğitildi; sızıntı yok) ve o katın
    23. dalda dondurulmuş eşiği (sonuc.json). Model ya da sonuç yoksa None (arayüz puansız çalışır)."""
    from cekirdek.ogrenme import model_yukle
    yol, sy = os.path.join(kok, f"model_sina_{gun}.json"), os.path.join(kok, "sonuc.json")
    if not (os.path.isfile(yol) and os.path.isfile(sy)):
        return None
    with open(sy, encoding="utf-8") as f:
        s = json.load(f)
    kat = s.get("katlar", {}).get(gun)
    if kat is None:
        return None
    paket = model_yukle(yol)
    if asimetrik:
        asimetrik_yap(paket)
    return {"pu": birlesik(paket), "paket": paket, "esik": float(kat["esik"]), "puan_turu": s["secim"]["puan"],
            "egitim_gunu": kat.get("egitim_gunu"), "model": paket["model"].tur, "asimetrik": asimetrik}


def aday_degerlendir(pk: dict, satir: dict) -> dict:
    """Tek adayın (satır: t_s, dm, w_s, snr, gun + OZELLIKLER) birleşik dağılımı, puanı ve kova kararı."""
    d = pk["pu"].score(aday_bileseni(satir), IMZALAR)
    p = aday_puani(d, pk["puan_turu"])
    # "eğitim sınırı aşımı" (Ek 1): asimetrik kural kararı gerçekten değiştirdi mi? = kuralsız BİLİNMİYOR payı > kurallı pay
    asim, u_ham = False, None
    if pk.get("paket") is not None and pk["paket"]["acik_kume"].tavan is not None:
        x = ozellik(satir).reshape(1, -1)
        if np.all(np.isfinite(x)):
            a = pk["paket"]["acik_kume"]
            z = pk["paket"]["olcek"].donustur(x)
            u_asim = float(a.bilinmiyor(z)[0])
            tavan, a.tavan = a.tavan, None
            try:
                u_ham = float(a.bilinmiyor(z)[0])
            finally:
                a.tavan = tavan
            asim = u_ham > u_asim + 1e-9
    return {"puan": round(p, 4), "p_gercek": round(float(d.get("frb_tek_darbe", 0.0)), 4),
            "bilinmiyor": round(float(d.get(UNKNOWN, 0.0)), 4), "kova": kova_karari(d, p, pk["esik"]),
            "sinir_asimi": asim, "bilinmiyor_ham": None if u_ham is None else round(u_ham, 4)}


def _json(o):
    if isinstance(o, (np.integer,)):
        return int(o)
    if isinstance(o, (np.floating,)):
        return float(o)
    if isinstance(o, np.bool_):
        return bool(o)
    raise TypeError(type(o))


if __name__ == "__main__":
    adim = sys.argv[1] if len(sys.argv) > 1 else "on_olcum"
    V = veri_yukle()
    os.makedirs(CIKTI, exist_ok=True)
    on_yol = os.path.join(CIKTI, "on_olcum.json")
    if adim == "on_olcum":
        on = on_olcum(V)
        with open(on_yol, "w", encoding="utf-8") as f:
            json.dump(on, f, ensure_ascii=False, indent=1, default=_json)
        print(json.dumps(on, ensure_ascii=False, indent=1, default=_json))
    elif adim == "sina":
        with open(on_yol, encoding="utf-8") as f:
            on = json.load(f)
        s = asil_sinama(V, on["secilen"], on["esikler"])
        with open(os.path.join(CIKTI, "sonuc.json"), "w", encoding="utf-8") as f:
            json.dump(s, f, ensure_ascii=False, indent=1, default=_json)
        print(json.dumps({k: s[k] for k in ("K1", "K2", "K3", "K4")}, ensure_ascii=False, indent=1, default=_json))
        print(json.dumps({g: o for g, o in s["katlar"].items()}, ensure_ascii=False, indent=1, default=_json))
        print(tum_model(V, on["secilen"]))
        print(rapor_yaz(on, s))
