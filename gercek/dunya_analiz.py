"""Sıfır dünyalar deneyi — analiz (15. dal, ön kayıt: docs/superpowers/specs/2026-11-10-sifir-dunyalar-design.md):
S2a/S2b (karıştırma tarafsız mı, zaman oku), H9 (önceki sınıflandırıcının dünyalardaki yanlış alarm hızı), yeni
sınıflandırıcı (A dünyalarıyla eğitim, B ile eşik), S3 (C'de kalibrasyon), H7/H7b (katalog geri kazanımı), H8 (aday başına
yanlış alarm hızı ve q değeri), S4 (q denetimi) ve rapor. Bağlı: gercek.siniflandirici, gercek.kiyas, gercek.dunya_deney.
"""
from __future__ import annotations

import csv
import json
import os
import sys
from math import comb

if __package__ in (None, ""):
    sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import numpy as np

from gercek.dunya_deney import A_DUNYA, B_DUNYA, C_DUNYA, CIKTI, KOK, TARAMA, TD_DUNYA, YONTEM
from gercek.geri_bulma import mcnemar_tek_yonlu
from gercek.kiyas import Aday, eslestir
from gercek.siniflandirici import egit, puan_esigi, puanla

MASKE_SNR, MASKE_YARI_S = 15.0, 2.0
DM_PENCERE = (560.0, 575.0)
A_YON = [f"d{k}" for k in A_DUNYA]
B_YON = [f"d{k}" for k in B_DUNYA]
C_YON = [f"d{k}" for k in C_DUNYA]
TD_YON = [f"td{k}" for k in TD_DUNYA]
TN_YON = [f"tn{k}" for k in TD_DUNYA]  # ön kayıt Ek 1: düzeltilmiş denetim (ters zaman, blok içi çevirme yok)


# ---------------------------------------------------------------- saf yardımcılar


def araliklar(zamanlar, sure_s: float, yari_s: float = MASKE_YARI_S) -> list[tuple[float, float]]:
    """Parlak adayların ±yari_s çevresi; birleştirilmiş, [0, sure] içine kırpılmış."""
    out: list[list[float]] = []
    for t in sorted(zamanlar):
        a, b = max(t - yari_s, 0.0), min(t + yari_s, sure_s)
        if out and a <= out[-1][1]:
            out[-1][1] = max(out[-1][1], b)
        else:
            out.append([a, b])
    return [(a, b) for a, b in out]


def icinde(t: float, ar) -> bool:
    return any(a <= t <= b for a, b in ar)


def maskeli_sure(sure_s: float, ar) -> float:
    return sure_s - sum(b - a for a, b in ar)


def binom_cift_yonlu(k: int, n: int, p: float) -> float:
    """Kesin iki yönlü binom p değeri (olasılığı gözlenenden büyük olmayan sonuçların toplamı)."""
    if n == 0:
        return 1.0
    pm = [comb(n, i) * p ** i * (1 - p) ** (n - i) for i in range(n + 1)]
    return float(min(1.0, sum(x for x in pm if x <= pm[k] * (1 + 1e-9))))


def far_q(adaylar: list[tuple[str, float]], arka: dict, t_arka_saat: dict, t_gozlem_saat: float):
    """adaylar: (gün, puan). FAR = (k + 1) / T_arka (k: o günün arka planında puanı ≥ aday olanlar).
    q = daha düşük sıralılar üzerinden min [FAR · T_gözlem / n(FAR)]."""
    if not adaylar:
        return np.array([]), np.array([])
    far = np.array([(np.sum(np.asarray(arka[g]) >= p) + 1) / t_arka_saat[g] for g, p in adaylar])
    n = np.array([np.sum(far <= f * (1 + 1e-12)) for f in far])
    fdr = far * t_gozlem_saat / n
    q = np.empty(far.size)
    m = np.inf
    for i in np.argsort(far, kind="mergesort")[::-1]:
        m = min(m, fdr[i])
        q[i] = min(m, 1.0)
    return far, q


# ---------------------------------------------------------------- veri


def _oku(yol: str) -> list[dict]:
    with open(yol, encoding="utf-8") as f:
        return [r for r in csv.DictReader(f) if r["t_s"]]


def _aday(r: dict) -> Aday:
    return Aday(float(r["t_s"]), float(r["dm"]), float(r["w_s"]), float(r["snr"]))


def s2_sayim(sureler: dict, maske: dict, esikler=(6.0, 7.0, 8.0)) -> dict:
    """Tarama dosyalarından (birleştirme + kurallar + maske) yön başına aday sayıları, iki gün toplamı."""
    from gercek.egitim_kumesi import adaylar
    from gercek.tarama import SEYRELTME
    out = {}
    for yon in ["ters"] + TD_YON + TN_YON + A_YON:
        if not all(os.path.isfile(os.path.join(TARAMA, f"{g}_{YONTEM}_{yon}.csv")) for g in sureler):
            continue  # tn dünyaları Ek 1'le geldi; yoksa atlanır
        say = {e: 0 for e in esikler}
        for g, s in sureler.items():
            c = os.path.join(TARAMA, f"{g}_{YONTEM}_{yon}.csv")
            for a in adaylar(c, s, 8.192e-05 * SEYRELTME):
                if not icinde(a.t_s, maske[g]):
                    for e in esikler:
                        say[e] += a.snr >= e
        out[yon] = {str(e): int(v) for e, v in say.items()}
    return out


def s2_karar(sayim: dict, yonler: list[str]) -> dict:
    """Ters zaman taraması ile verilen denetim dünyaları: S/N ≥ 6 oranı [0.85, 1.18] ve S/N ≥ 8 kuyruğunda koşullu binom
    p ≥ 0.01 (S2a ve Ek 1'deki S2a′ aynı ölçüt)."""
    d6 = float(np.mean([sayim[y]["6.0"] for y in yonler]))
    d8 = int(sum(sayim[y]["8.0"] for y in yonler))
    t6, t8 = sayim["ters"]["6.0"], sayim["ters"]["8.0"]
    oran = d6 / max(t6, 1)
    p8 = binom_cift_yonlu(t8, t8 + d8, 1 / (1 + len(yonler)))
    return {"ters_6": t6, "td_6_ort": d6, "oran": float(oran), "ters_8": t8, "td_8_top": d8, "p_8": p8,
            "karar": "TUTTU" if (0.85 <= oran <= 1.18 and p8 >= 0.01) else "TUTMADI"}


# ---------------------------------------------------------------- değerlendirme


def _esle(rows, p, esik, kat):
    ust = [(r, float(q)) for r, q in zip(rows, p) if q >= esik]
    ad = [_aday(r) for r, _ in ust]
    es = eslestir(kat, ad)
    es_id = {id(v) for v in es.values()}
    disi = [(r, q) for (r, q), a in zip(ust, ad) if id(a) not in es_id]
    return set(es), disi


def degerlendir(dunya: list[dict], eski: list[dict], katalog, sureler: dict, sayim: dict | None = None,
                ek1: dict | None = None) -> dict:
    """ek1: {"T1": bool, "S1p": bool} — ön kayıt Ek 1'in sızıntı sınamaları (yoksa Ek 1 iddiası değerlendirilmez)."""
    gunler = sorted(sureler)
    maske = {g: araliklar([float(r["t_s"]) for r in eski if r["gun"] == g and r["kaynak"] == "ileri_aday"
                           and float(r["snr"]) >= MASKE_SNR], sureler[g]) for g in gunler}
    saat = {g: maskeli_sure(sureler[g], maske[g]) / 3600 for g in gunler}
    dz = [r for r in dunya if r["kaynak"] == "dunya_aday" and not icinde(float(r["t_s"]), maske[r["gun"]])]
    sec = lambda g, yonler: [r for r in dz if r["gun"] == g and r["yon"] in yonler]
    out: dict = {"maske": {g: {"aralik": len(maske[g]), "saat": saat[g]} for g in gunler}, "gunler": {}}

    # S2a / S2b
    if sayim is not None:
        out["S2a"] = s2_karar(sayim, TD_YON)
        if all(y in sayim for y in TN_YON):
            out["S2a_duz"] = s2_karar(sayim, TN_YON)
        out["S2b"] = {e: {"d_ort": float(np.mean([sayim[y][e] for y in A_YON])),
                          "td_ort": float(np.mean([sayim[y][e] for y in TD_YON])), "ters": sayim["ters"][e]}
                      for e in ("6.0", "7.0", "8.0")}

    # modeller
    eski_model, yeni_model = {}, {}
    for g in gunler:
        x = [h for h in gunler if h != g]
        eski_model[g] = egit([r for r in eski if r["gun"] in x])
        egitim = [r for r in dunya if r["gun"] in x and r["kaynak"] == "ekleme"] + \
                 [r for r in dz if r["gun"] in x and r["yon"] in A_YON]
        yeni_model[g] = egit(egitim)
    ortak = egit([r for r in dunya if r["kaynak"] == "ekleme"] + [r for r in dz if r["yon"] in A_YON])

    # H9: önceki sınıflandırıcı, kendi ters eşiğinde, dünyalarda
    eski_esik = {}
    for g in gunler:
        ters = [r for r in eski if r["gun"] == g and r["kaynak"] == "ters_aday"]
        eski_esik[g] = puan_esigi(puanla(eski_model[g][:3], ters), sureler[g] / 3600)

    def hiz(yonler):
        h = []
        for y in yonler:
            n = sum(int(np.sum(puanla(eski_model[g][:3], sec(g, [y])) >= eski_esik[g])) for g in gunler)
            h.append(n / sum(saat.values()))
        return h

    h_d, h_td = hiz(A_YON + B_YON + C_YON), hiz(TD_YON)
    out["H9"] = {"ileri_dunya_ort": float(np.mean(h_d)), "ileri_dunya_std": float(np.std(h_d)),
                 "en_az": float(np.min(h_d)), "en_cok": float(np.max(h_d)),
                 "td_ort": float(np.mean(h_td)) if h_td else float("nan"),
                 "karar": "KABUL" if np.mean(h_d) >= 2.5 else "RED"}

    # eşikler (B), S3 (C), geri kazanım, H8
    kim = [d.kimlik for d in katalog]
    bul = {"yeni": set(), "eski_dunya": set(), "eski_ters": set(), "ortak": set()}
    nB = nC = 0
    tB = tC = 0.0
    kabul_disi, arka, t_arka, s4 = [], {}, {}, 0
    for g in gunler:
        kat = [d for d in katalog if d.gun == g]
        B, C = sec(g, B_YON), sec(g, C_YON)
        ileri = [r for r in eski if r["gun"] == g and r["kaynak"] == "ileri_aday"]
        gun_out = {"n_B": len(B), "n_C": len(C), "n_ileri": len(ileri), "n_katalog": len(kat)}
        for ad, model in (("yeni", yeni_model[g]), ("eski_dunya", eski_model[g]), ("ortak", ortak)):
            m3 = model[:3]
            pB = puanla(m3, B)
            esik = puan_esigi(pB, len(B_YON) * saat[g])
            es, disi = _esle(ileri, puanla(m3, ileri), esik, kat)
            bul[ad] |= es
            gun_out[ad] = {"esik": esik, "bulunan": len(es), "katalog_disi": len(disi), "model": model[3]["secilen"],
                           "egitim_n": model[3]["n"], "egitim_olumlu": model[3]["n_olumlu"]}
            if ad == "yeni":
                pC = puanla(m3, C)
                b, c = int(np.sum(pB >= esik)), int(np.sum(pC >= esik))
                nB, nC, tB, tC = nB + b, nC + c, tB + len(B_YON) * saat[g], tC + len(C_YON) * saat[g]
                gun_out["yeni"].update(B_ustu=b, C_ustu=c)
                arka[g] = np.concatenate([pB, pC])
                t_arka[g] = (len(B_YON) + len(C_YON)) * saat[g]
                kabul_disi += [(g, r, q) for r, q in disi]
                gun_out["_s4"] = (m3, esik, pB)
        es, _ = _esle(ileri, puanla(eski_model[g][:3], ileri), eski_esik[g], kat)
        bul["eski_ters"] |= es
        gun_out["eski_ters"] = {"esik": eski_esik[g], "bulunan": len(es)}
        out["gunler"][g] = gun_out

    out["S3"] = {"B_ustu": nB, "C_ustu": nC, "B_saat": tB, "C_saat": tC,
                 "B_hiz": nB / tB if tB else float("nan"), "C_hiz": nC / tC if tC else float("nan"),
                 "p": binom_cift_yonlu(nC, nB + nC, tC / (tB + tC)) if tB + tC else 1.0}
    out["S3"]["karar"] = "TUTTU" if out["S3"]["p"] >= 0.01 else "TUTMADI"

    # S4: her C dünyası sahte gözlem; FAR yalnız B'ye karşı
    t_tum = sum(saat.values())
    for y in C_YON:
        sahte = []
        for g in gunler:
            m3, esik, _ = out["gunler"][g]["_s4"]
            sahte += [(g, float(p)) for p in puanla(m3, sec(g, [y])) if p >= esik]
        _, q = far_q(sahte, {g: out["gunler"][g]["_s4"][2] for g in gunler},
                     {g: len(B_YON) * saat[g] for g in gunler}, t_tum)
        s4 += int(np.sum(q <= 0.05))
    out["S4"] = {"q005_toplam": s4, "karar": "TUTTU" if s4 <= 1 else "TUTMADI"}
    for g in gunler:
        del out["gunler"][g]["_s4"]

    v = lambda s: np.array([k in s for k in kim])
    out["H7"] = {"yeni": len(bul["yeni"]), "eski_dunya_esigi": len(bul["eski_dunya"]), "eski_ters_esigi": len(bul["eski_ters"]),
                 "n": len(kim), "p": mcnemar_tek_yonlu(v(bul["eski_dunya"]), v(bul["yeni"])),
                 "yalniz_yeni": len(bul["yeni"] - bul["eski_dunya"]), "yalniz_eski": len(bul["eski_dunya"] - bul["yeni"])}
    out["H7"]["karar"] = "KABUL" if out["H7"]["p"] < 0.05 else "RED"
    out["H7b"] = {"ortak": len(bul["ortak"]), "p": mcnemar_tek_yonlu(v(bul["yeni"]), v(bul["ortak"])),
                  "yalniz_ortak": len(bul["ortak"] - bul["yeni"]), "yalniz_yeni": len(bul["yeni"] - bul["ortak"])}

    # H8
    far, q = far_q([(g, p) for g, _, p in kabul_disi], arka, t_arka, sum(sureler.values()) / 3600)
    adaylar = [{"gun": g, "t_s": float(r["t_s"]), "dm": float(r["dm"]), "w_ms": float(r["w_s"]) * 1e3,
                "snr": float(r["snr"]), "puan": p, "far_saatte": float(f), "q": float(qq)}
               for (g, r, p), f, qq in zip(kabul_disi, far, q)]
    adaylar.sort(key=lambda a: (a["q"], a["far_saatte"]))
    out["H8"] = {"n_katalog_disi": len(adaylar), "q005": int(sum(a["q"] <= 0.05 for a in adaylar)),
                 "dm_pencere": int(sum(DM_PENCERE[0] <= a["dm"] <= DM_PENCERE[1] for a in adaylar)),
                 "en_kucuk_far": min((a["far_saatte"] for a in adaylar), default=float("nan")),
                 "iddia": out["S3"]["karar"] == "TUTTU" and out["S4"]["karar"] == "TUTTU"
                          and (sayim is None or out["S2a"]["karar"] == "TUTTU"),
                 "adaylar": adaylar}
    # Ek 1: özgün S2a tutmadıysa, düzeltilmiş denetim (T1 öngörüsü + S1′ + S2a′) ile "protokol sapmasıyla desteklendi"
    if ek1 is not None and "S2a_duz" in out:
        out["Ek1"] = {**ek1, "S2a_duz": out["S2a_duz"]["karar"],
                      "destek": bool(ek1.get("T1") and ek1.get("S1p") and out["S2a_duz"]["karar"] == "TUTTU"
                                     and out["S3"]["karar"] == "TUTTU" and out["S4"]["karar"] == "TUTTU")}
    return out


# ---------------------------------------------------------------- rapor

ONCEKI_29 = os.path.join(KOK, "data", "gercek", "dava", "sonuc_v2.json")


def ek1_sizinti(s1td: dict, s1tn: dict) -> dict:
    """Ek 1: T1 (td'de S/N 15 sızıntısı ≥ %50 öngörüsü) ve S1′ (tn'de S/N 8 + 15 sızıntısı ≤ 4)."""
    t1 = s1td.get(15, {"n": 0, "sizinti": 0})
    n_tn = sum(s1tn[d]["sizinti"] for d in (8, 15) if d in s1tn)
    return {"T1": bool(t1["n"] and t1["sizinti"] >= 0.5 * t1["n"]), "T1_sayi": [t1["sizinti"], t1["n"]],
            "S1p": bool(n_tn <= 4), "S1p_sayi": n_tn}


def _ek1_bolumu(s: dict, s1td: dict, s1tn: dict) -> list[str]:
    e, a = s["Ek1"], s["S2a_duz"]
    md = ["## Ek 1 — S2a neden tutmadı ve düzeltilmiş denetim", "",
          "Ön kayıt Ek 1 (ilk sonuçlar görüldükten sonra, aşağıdaki ölçümlerden önce commit edildi). **Teşhis:** td dünyaları "
          "geçerli bir darbesiz kontrol değil. Zamanı ters çevirmek süpürme yönünü çevirir, blok içinde kanal sırasını ters "
          "çevirmek onu bir kez daha çevirir; darbe blok blok yeniden toplanır. Tasarım hatasıdır; ileri dünyaları (d) etkilemez.", "",
          "| Eklenen S/N | td sızıntısı (zaman ters + blok içi ters) | tn sızıntısı (zaman ters, blok içi çevirme yok) |", "|---|---|---|"]
    for d in sorted(set(s1td) | set(s1tn)):
        x, y = s1td.get(d), s1tn.get(d)
        md.append(f"| {d} | " + (f"{x['sizinti']} / {x['n']} (en yüksek {x['en_buyuk']:.1f})" if x else "–") + " | "
                  + (f"{y['sizinti']} / {y['n']} (en yüksek {y['en_buyuk']:.1f})" if y else "–") + " |")
    md += ["", f"- **T1** (öngörü: td'de S/N 15 sızıntısı ≥ %50): {e['T1_sayi'][0]} / {e['T1_sayi'][1]} → "
           f"**{'TUTTU' if e['T1'] else 'TUTMADI'}**.",
           f"- **S1′** (tn'de S/N 8 ve 15 toplam sızıntı ≤ 4 / 80): {e['S1p_sayi']} → **{'TUTTU' if e['S1p'] else 'TUTMADI'}**.",
           f"- **S2a′** (ters zaman ile tn1–tn3; ölçütler S2a ile aynı): S/N ≥ 6 aday {a['ters_6']}'e karşı ortalama "
           f"{a['td_6_ort']:.1f}, oran {a['oran']:.2f}; S/N ≥ 8: {a['ters_8']}'e karşı toplam {a['td_8_top']}, p = {a['p_8']:.3f} → "
           f"**{a['karar']}**.", "",
           ("**Sonuç: H7 ve H8 protokol sapmasıyla desteklendi.** Sapma: özgün S2a tutmadı; düzeltilmiş denetim, H7/H8 "
            "sayıları görüldükten sonra tasarlandı. Bu, sonuçların makalede açıkça belirtilmesi gereken bir kusurudur."
            if e["destek"] else
            "**Sonuç: Ek 1'in koşullarından en az biri tutmadı ("
            + ", ".join(ad for ad, ok in (("T1", e["T1"]), ("S1′", e["S1p"]), ("S2a′", a["karar"] == "TUTTU"),
                                          ("S3", s["S3"]["karar"] == "TUTTU"), ("S4", s["S4"]["karar"] == "TUTTU")) if not ok)
            + "); Ek 1'in karar kuralı gereği H7 ve H8 iddia edilmez.** Sayılar keşif niteliğinde raporlanır."), ""]
    return md


def rapor_yaz(s: dict, s1: dict, s1td: dict | None = None, s1tn: dict | None = None) -> str:
    md = ["# Sıfır dünyalar — darbenin var olamadığı kontrol kopyaları (15. dal)", "",
          "Ön kayıt (hiçbir dünya taranmadan commit edildi): `docs/superpowers/specs/2026-11-10-sifir-dunyalar-design.md`. "
          "Kod: `gercek/dunya.py`, `gercek/dunya_deney.py`, `gercek/dunya_analiz.py`. Veri: FRB 121102 (Arecibo, 2 gün). "
          "Dünya = aktif 53 kanal 5 bloğa bölünür, her blok kendi içinde ters çevrilir, bloklar hiçbiri yerinde kalmayacak "
          "sırayla dizilir; zaman değişmez. Roller: d1–d8 eğitim (A), d9–d20 eşik (B), d21–d24 denetim (C), td1–td3 ters "
          "zaman + karıştırma.", "",
          "Parlak darbe maskesi (ileri taramada S/N ≥ 15 adayların ±2 s çevresi): "
          + "; ".join(f"{g}: {o['aralik']} aralık, kalan {o['saat']:.3f} saat" for g, o in s["maske"].items()) + ".", "",
          "## S1 — Sızıntı (darbe ekle, sonra karıştır)", "",
          "| Eklenen S/N | n | Sızıntı (yeni aday S/N ≥ 6) | En yüksek sızan S/N |", "|---|---|---|---|"]
    for d in sorted(s1):
        o = s1[d]
        md.append(f"| {d} | {o['n']} | {o['sizinti']} | {o['en_buyuk']:.1f} |")
    n_dus = sum(s1[d]["sizinti"] for d in (8, 15) if d in s1)
    md += ["", f"**S1** (S/N 8 ve 15'te toplam sızıntı ≤ 4 / 80): {n_dus} → **{'TUTTU' if n_dus <= 4 else 'TUTMADI'}**. "
           "Daha parlak darbeler kırıntı bırakıyor; maske (S/N ≥ 15) bunun için.", ""]
    if "S2a" in s:
        a = s["S2a"]
        md += ["## S2 — Karıştırma tarafsız mı, zaman oku", "",
               f"**S2a:** ters zaman kontrolünde S/N ≥ 6 aday {a['ters_6']}; td1–td3 ortalaması {a['td_6_ort']:.1f}; oran "
               f"{a['oran']:.2f} (ölçüt 0.85–1.18). S/N ≥ 8: ters {a['ters_8']}, td toplamı {a['td_8_top']}, koşullu binom "
               f"p = {a['p_8']:.3f} (ölçüt ≥ 0.01) → **{a['karar']}**.", "",
               "S2b (yalnız rapor) — dünya başına ortalama aday sayısı, iki gün toplamı:", "",
               "| S/N eşiği | İleri dünyalar (d1–d8) | Ters dünyalar (td1–td3) | Ters zaman (karıştırmasız) |", "|---|---|---|---|"]
        md += [f"| ≥ {float(e):g} | {o['d_ort']:.1f} | {o['td_ort']:.1f} | {o['ters']} |" for e, o in s["S2b"].items()]
        md.append("")
        if "Ek1" in s and s1td is not None and s1tn is not None:
            md += _ek1_bolumu(s, s1td, s1tn)
    h = s["H9"]
    md += ["## H9 — Önceki sınıflandırıcının kör noktası", "",
           f"12. dalın sınıflandırıcısı, kendi ters zaman eşiğinde, ileri dünyalarda (d1–d24) ortalama **{h['ileri_dunya_ort']:.2f} "
           f"yanlış alarm / saat** veriyor (dünyalar arası std {h['ileri_dunya_std']:.2f}; en az {h['en_az']:.2f}, en çok "
           f"{h['en_cok']:.2f}). Denetim: ters dünyalarda (td1–td3) {h['td_ort']:.2f} / saat. Ölçüt ≥ 2.5 / saat → "
           f"**H9 {h['karar']}**.", "",
           "## Yeni sınıflandırıcı — eşik (B), kalibrasyon (C), geri kazanım", "",
           "| Sınanan gün | Sürüm | Eğitim (olumlu / toplam) | Model | Eşik | Bulunan / katalog | Katalog dışı |", "|---|---|---|---|---|---|---|"]
    ad = {"yeni": "yeni (öbür günün A dünyaları)", "eski_dunya": "önceki, dünya eşiğiyle", "ortak": "ortak (iki günün A dünyaları)"}
    for g, o in s["gunler"].items():
        for k in ("yeni", "eski_dunya", "ortak"):
            v = o[k]
            md.append(f"| {g} | {ad[k]} | {v['egitim_olumlu']} / {v['egitim_n']} | {v['model']} | {v['esik']:.4f} | "
                      f"{v['bulunan']} / {o['n_katalog']} | {v['katalog_disi']} |")
        md.append(f"| {g} | önceki, kendi ters eşiğiyle | – | – | {o['eski_ters']['esik']:.4f} | {o['eski_ters']['bulunan']} / {o['n_katalog']} | – |")
    s3, s4, h7, h7b, h8 = s["S3"], s["S4"], s["H7"], s["H7b"], s["H8"]
    md += ["", f"**S3 — kalibrasyon:** eşiği aşan aday B dünyalarında {s3['B_ustu']} ({s3['B_saat']:.1f} saat, "
           f"{s3['B_hiz']:.2f}/saat), hiç kullanılmamış C dünyalarında {s3['C_ustu']} ({s3['C_saat']:.1f} saat, "
           f"{s3['C_hiz']:.2f}/saat); koşullu binom p = {s3['p']:.3f} (ölçüt ≥ 0.01) → **{s3['karar']}**.", "",
           f"**S4 — q denetimi:** dört C dünyası sahte gözlem sayıldığında q ≤ 0.05 çıkan aday toplamı {s4['q005_toplam']} "
           f"(ölçüt ≤ 1) → **{s4['karar']}**.", "",
           "## H7 — Aynı (dünya) eşiğinde geri kazanım", "",
           "| Sistem | Bulunan / 133 |", "|---|---|",
           f"| önceki sınıflandırıcı, kendi ters eşiğiyle (12. dal) | {h7['eski_ters_esigi']} |",
           f"| önceki sınıflandırıcı, dünya eşiğiyle (saatte ≤ 1) | {h7['eski_dunya_esigi']} |",
           f"| **yeni sınıflandırıcı, dünya eşiğiyle** | **{h7['yeni']}** |",
           f"| ortak eğitim (H7b, ikincil) | {h7b['ortak']} |", "",
           f"**H7** (yeni > önceki, aynı dünya eşiğinde; McNemar tek yönlü p < 0.05): yalnız yeni {h7['yalniz_yeni']}, yalnız "
           f"önceki {h7['yalniz_eski']}; p = {h7['p']:.2e} → **{h7['karar']}**.",
           f"**H7b** (ortak eğitim > yeni): yalnız ortak {h7b['yalniz_ortak']}, yalnız yeni {h7b['yalniz_yeni']}; "
           f"p = {h7b['p']:.2e}.", "",
           "## H8 — Katalog dışı adaylara tek tek yanlış alarm hızı", "",
           f"Yeni sınıflandırıcının kabul ettiği katalog dışı aday: {h8['n_katalog_disi']} ({h8['dm_pencere']} tanesi DM "
           f"{DM_PENCERE[0]:g}–{DM_PENCERE[1]:g}'te). **q ≤ 0.05 olan: {h8['q005']}**"
           + ("." if h8["iddia"] else
              (" — özgün ön kayda göre iddia edilmez (S2a tutmadı); **Ek 1'e göre protokol sapmasıyla desteklendi**."
               if s.get("Ek1", {}).get("destek") else
               " — S2a/S3/S4'ten en az biri tutmadığı için **iddia edilmez**, yalnız keşif niteliğinde.")),
           "FAR = (k + 1) / T; k = adayın gününün B ∪ C dünyalarında puanı ≥ adayınki olan aday sayısı. "
           "q: bu aday ve daha güçlüleri arasında beklenen yanlış oranı. **Hipotez düzeyinde sonuçtur; bağımsız veriyle "
           "doğrulanmadı.**", "",
           "| Gün | t (s) | DM | W (ms) | S/N | FAR (1/saat) | q | Önceki 29'da | Dava v2 |", "|---|---|---|---|---|---|---|---|---|"]
    onceki = {}
    if os.path.isfile(ONCEKI_29):
        with open(ONCEKI_29, encoding="utf-8") as f:
            onceki = {(a["gun"], round(a["t_s"], 1)): a["karar"] for a in json.load(f)["adaylar"]}
    for a in h8["adaylar"]:
        k = onceki.get((a["gun"], round(a["t_s"], 1)))
        md.append(f"| {a['gun']} | {a['t_s']:.2f} | {a['dm']:.1f} | {a['w_ms']:.1f} | {a['snr']:.1f} | {a['far_saatte']:.3f} | "
                  f"{a['q']:.3f} | {'evet' if k else 'hayır'} | {k or '–'} |")
    md += ["", "Yorum (sonuçlar görüldükten sonra): `docs/sonuclar/sifir_dunyalar_yorum.md`.", ""]
    yol = os.path.join(KOK, "docs", "sonuclar", "sifir_dunyalar.md")
    with open(yol, "w", encoding="utf-8") as f:
        f.write("\n".join(md))
    return yol


if __name__ == "__main__":
    from gercek.dunya_deney import s1_ozet
    from gercek.katalog import katalog_oku
    from gercek.zemin_yarisi import _sureler_yollar
    sureler, _ = _sureler_yollar()
    eski = _oku(os.path.join(KOK, "data", "gercek", "siniflandirici_svd_prizma", "kume.csv"))
    dunya = _oku(os.path.join(CIKTI, "kume.csv"))
    maske = {g: araliklar([float(r["t_s"]) for r in eski if r["gun"] == g and r["kaynak"] == "ileri_aday"
                           and float(r["snr"]) >= MASKE_SNR], sureler[g]) for g in sureler}
    td_yol, tn_yol = (os.path.join(CIKTI, f"s1_sizinti_{t}.csv") for t in ("td", "tn"))
    s1td = s1_ozet(td_yol) if os.path.isfile(td_yol) else None
    s1tn = s1_ozet(tn_yol) if os.path.isfile(tn_yol) else None
    ek1 = ek1_sizinti(s1td, s1tn) if (s1td and s1tn) else None
    s = degerlendir(dunya, eski, katalog_oku(), sureler, s2_sayim(sureler, maske), ek1)
    with open(os.path.join(CIKTI, "sonuc.json"), "w", encoding="utf-8") as f:
        json.dump(s, f, ensure_ascii=False, indent=1)
    print(json.dumps({k: {a: b for a, b in v.items() if a != "adaylar"} for k, v in s.items()
                      if k in ("S2a", "S2a_duz", "Ek1", "H9", "S3", "S4", "H7", "H7b", "H8")}, ensure_ascii=False, indent=1))
    print(rapor_yaz(s, s1_ozet(os.path.join(CIKTI, "s1_sizinti.csv")), s1td, s1tn))
