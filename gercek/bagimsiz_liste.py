"""Bağımsız bir ekibin darbe listesiyle karşılaştırma (16. dal, ön kayıt: docs/superpowers/specs/2026-11-11-bagimsiz-liste-design.md).
Hewitt ve ark. 2022'nin varış zamanları (Zenodo 10.5281/zenodo.7181266, Burst_IDS_dataframe.pkl; TDB, güneş sistemi
merkezi, sonsuz frekans) Aggarwal kataloğunun zaman eksenine yalnız ORTAK darbelerle hizalanır; sonra Hewitt'te olup
katalogda olmayan darbelerin (H_yeni) bizim katalog dışı adaylarımızla çakışması sayılır.
GÜVENLİK: .pkl dosyası güvenilmez veridir ve ASLA pickle.load ile açılmaz (açmak kod çalıştırır); yalnız işlem kodları
okunup içindeki 8 baytlık sayılar alınır (pickletools.genops çalıştırmaz). Bağlı: gercek.kiyas (tolerans), numpy.
"""
from __future__ import annotations

import io
import json
import os
import pickletools
import struct
import sys

if __package__ in (None, ""):
    sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import numpy as np

from gercek.kiyas import ESLESME_TOLERANS_S

KOK = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PKL = os.path.join(KOK, "data", "gercek", "katalog", "hewitt", "Burst_IDS_dataframe.pkl")
EN_AZ_CIFT, EN_COK_MAD_S = 10, 0.010
EN_AZ_H_YENI, EN_AZ_N, EN_COK_MU0 = 5, 3, 0.3
KAYDIRMA_S, KAYDIRMA_KAT = 7.0, 20


def toa_mjd_oku(yol: str) -> list[float]:
    """Varış zamanları (MJD). Dosya çalıştırılmaz: 8 baytlık bytearray'ler sırayla (jd1, jd2) çiftleridir;
    MJD = (jd1 − 2400000.5) + jd2. Varsa önbellekteki mjd değerleriyle (8 baytlık bytes) çapraz denetlenir."""
    with open(yol, "rb") as f:
        ham = f.read()
    cift, onbellek = [], []
    for op, arg, _ in pickletools.genops(io.BytesIO(ham)):
        if op.name == "BYTEARRAY8" and len(arg) == 8:
            cift.append(struct.unpack("<d", bytes(arg))[0])
        elif op.name in ("SHORT_BINBYTES", "BINBYTES") and len(arg) == 8:
            onbellek.append(struct.unpack("<d", arg)[0])
    if not cift or len(cift) % 2:
        raise ValueError(f"beklenen (jd1, jd2) çiftleri bulunamadı: {len(cift)} sayı")
    mjd = [(cift[i] - 2400000.5) + cift[i + 1] for i in range(0, len(cift), 2)]
    if not all(40000.0 < m < 70000.0 for m in mjd):
        raise ValueError("MJD değerleri akla yatkın aralıkta değil")
    if len(onbellek) == len(mjd) and not np.allclose(onbellek, mjd, atol=1e-8):
        raise ValueError("jd çiftleri önbellekteki mjd değerleriyle uyuşmuyor")
    return mjd


def kaba_kayma(tA: np.ndarray, tH: np.ndarray, kutu_s: float = 2.0) -> float:
    """t_A − t_H farklarının en sık görüldüğü değer (kutu merkezleri yarım kutu kaydırılarak iki kez sayılır)."""
    f = (np.asarray(tA)[:, None] - np.asarray(tH)[None, :]).ravel()
    en, deger = -1, 0.0
    for kay in (0.0, kutu_s / 2):
        k = np.floor((f - kay) / kutu_s).astype(np.int64)
        u, s = np.unique(k, return_counts=True)
        i = int(s.argmax())
        if s[i] > en:
            en, deger = int(s[i]), float(np.median(f[k == u[i]]))
    return deger


def _ciftler(tA, tH2, tol):
    """Karşılıklı en yakın ve |fark| ≤ tol olan (i_A, i_H) çiftleri."""
    tA, tH2 = np.asarray(tA), np.asarray(tH2)
    if tA.size == 0 or tH2.size == 0:
        return np.zeros((0, 2), dtype=int)
    d = np.abs(tA[:, None] - tH2[None, :])
    ia, ih = d.argmin(0), d.argmin(1)           # her H için en yakın A; her A için en yakın H
    out = [(int(ia[j]), j) for j in range(tH2.size) if ih[ia[j]] == j and d[ia[j], j] <= tol]
    return np.array(out, dtype=int).reshape(-1, 2)


def _saglam_dogru(x, y):
    """Theil–Sen: eğim = ikili eğimlerin medyanı, sabit = artıkların medyanı."""
    i, j = np.triu_indices(x.size, 1)
    dx = x[j] - x[i]
    ok = np.abs(dx) > 1.0
    b = float(np.median((y[j] - y[i])[ok] / dx[ok])) if ok.sum() >= 3 else 1.0
    return float(np.median(y - b * x)), b


def hizala(tA, tH) -> dict:
    """t_A = a + b·t_H; kaba kayma → ±0.5 s çiftlerle sağlam doğru (iki tur) → ±50 ms çiftlerle son uydurma."""
    tA, tH = np.sort(np.asarray(tA, float)), np.sort(np.asarray(tH, float))
    a, b = kaba_kayma(tA, tH), 1.0
    for tol in (0.5, 0.5, ESLESME_TOLERANS_S, ESLESME_TOLERANS_S):
        c = _ciftler(tA, a + b * tH, tol)
        if len(c) < 3:
            return {"a": a, "b": b, "n_cift": int(len(c)), "mad_s": float("nan"), "gecerli": False}
        a, b = _saglam_dogru(tH[c[:, 1]], tA[c[:, 0]])
    c = _ciftler(tA, a + b * tH, ESLESME_TOLERANS_S)
    art = tA[c[:, 0]] - (a + b * tH[c[:, 1]])
    mad = float(np.median(np.abs(art - np.median(art)))) if len(c) else float("nan")
    return {"a": a, "b": b, "n_cift": int(len(c)), "mad_s": mad,
            "gecerli": bool(len(c) >= EN_AZ_CIFT and mad <= EN_COK_MAD_S)}


def eslesme_say(aday, hedef, tol: float = ESLESME_TOLERANS_S) -> int:
    """Bire bir eşleşen çift sayısı (karşılıklı en yakın, ±tol)."""
    return int(len(_ciftler(np.asarray(aday, float), np.asarray(hedef, float), tol)))


def kaydirma_kontrolu(aday, hedef, sure_s: float) -> dict:
    """Hedef zamanları ±7 s'nin 1–20 katı kaydırılır (süreye göre sarılır); her kaydırmada eşleşme sayısı."""
    aday, hedef = np.asarray(aday, float), np.asarray(hedef, float)
    say = [eslesme_say(aday, (hedef + isaret * k * KAYDIRMA_S) % sure_s)
           for k in range(1, KAYDIRMA_KAT + 1) for isaret in (1, -1)]
    return {"ortalama": float(np.mean(say)), "en_cok": int(np.max(say)), "n": len(say)}


def karsilastir(tA, tH, aday, sure_s: float, aday_q=None) -> dict:
    """Bir gün: hizala → H_yeni (A'da olmayan H) → adaylarla eşleşme N → kaydırma kontrolü → karar."""
    tA, tH, aday = np.sort(np.asarray(tA, float)), np.sort(np.asarray(tH, float)), np.asarray(aday, float)
    h = hizala(tA, tH)
    out = {"hizalama": h, "n_A": int(tA.size), "n_H": int(tH.size)}
    if not h["gecerli"]:
        out["karar"] = "HİZALANAMADI"
        return out
    tH2 = h["a"] + h["b"] * tH
    ortak = _ciftler(tA, tH2, ESLESME_TOLERANS_S)
    yeni = np.delete(tH2, ortak[:, 1]) if len(ortak) else tH2
    c = _ciftler(aday, yeni, ESLESME_TOLERANS_S)
    mu0 = kaydirma_kontrolu(aday, yeni, sure_s)
    out.update(n_ortak=int(len(ortak)), n_H_yeni=int(yeni.size), H_yeni_s=[float(v) for v in yeni], N=int(len(c)),
               eslesen_aday_s=[float(aday[i]) for i in c[:, 0]], mu0=mu0["ortalama"], kaydirma=mu0)
    if aday_q is not None and len(c):
        q = np.asarray(aday_q, float)[c[:, 0]]
        out["N_q005"] = int(np.sum(q <= 0.05))
    out["karar"] = karar(out["n_H_yeni"], out["N"], out["mu0"])
    return out


def karar(n_h_yeni: int, n: int, mu0: float) -> str:
    if n_h_yeni < EN_AZ_H_YENI:
        return "SONUÇSUZ"
    return "TEYİT" if (n >= EN_AZ_N and mu0 < EN_COK_MU0) else "TEYİT YOK"


KESIF_TOL_S = 0.5   # ön kayıt DIŞI: hizalama ölçütü tutmayınca (zaman tanımları ±0.25 s saçılıyor) keşif için geniş tolerans


def kesif(tA, tH, aday, sure_s: float, tol: float = KESIF_TOL_S, aday_q=None, ek_hedef=None) -> dict:
    """ÖN KAYIT DIŞI (keşif): geniş toleransla hizalama ve eşleştirme. Kaba kayma 5 s'lik kutuyla, doğru ±1.0 → ±0.7 →
    ±tol çiftleriyle; H_yeni = ±tol içinde A karşılığı olmayan H; N = adayların H_yeni ile ±tol eşleşmesi; rastlantı
    aynı kaydırma kontrolüyle ölçülür. ek_hedef: yalnız rapor için başka bir zaman listesi (ör. tüm ileri adaylar)."""
    tA, tH, aday = np.sort(np.asarray(tA, float)), np.sort(np.asarray(tH, float)), np.asarray(aday, float)
    a, b = kaba_kayma(tA, tH, kutu_s=5.0), 1.0
    for t in (1.0, 0.7, tol, tol):
        c = _ciftler(tA, a + b * tH, t)
        if len(c) < 3:
            return {"gecerli": False}
        a, b = _saglam_dogru(tH[c[:, 1]], tA[c[:, 0]])
    tH2 = a + b * tH
    c = _ciftler(tA, tH2, tol)
    art = tA[c[:, 0]] - tH2[c[:, 1]]
    yeni = np.delete(tH2, c[:, 1])
    ck = _ciftler(aday, yeni, tol)
    say = [len(_ciftler(aday, (yeni + s * k * KAYDIRMA_S) % sure_s, tol)) for k in range(1, KAYDIRMA_KAT + 1) for s in (1, -1)]
    out = {"gecerli": True, "a": a, "b": b, "tol_s": tol, "n_ortak": int(len(c)), "n_H": int(tH.size), "n_A": int(tA.size),
           "artik_mad_ms": float(np.median(np.abs(art - np.median(art))) * 1e3),
           "artik_p5_p95_ms": [float(v) for v in np.percentile(art * 1e3, [5, 95])],
           "n_H_yeni": int(yeni.size), "N": int(len(ck)), "mu0": float(np.mean(say)), "kaydirma_en_cok": int(np.max(say)),
           "eslesen": [(int(i), float((aday[i] - yeni[j]) * 1e3)) for i, j in ck], "A_yalniz_idx": np.delete(np.arange(tA.size), c[:, 0]).tolist()}
    if aday_q is not None:
        out["N_q005"] = int(sum(np.asarray(aday_q, float)[i] <= 0.05 for i, _ in ck))
    if ek_hedef is not None:
        out["H_yeni_ek_hedefte"] = int(len(_ciftler(np.asarray(ek_hedef, float), yeni, tol)))
    return out


# ---------------------------------------------------------------- gerçek veri


def calistir() -> dict:
    from gercek.egitim_kumesi import adaylar
    from gercek.katalog import katalog_oku
    from gercek.zemin_yarisi import _sureler_yollar
    sureler, _ = _sureler_yollar()
    kat = katalog_oku()
    mjd = np.array(toa_mjd_oku(PKL))
    with open(os.path.join(KOK, "data", "gercek", "dunya", "sonuc.json"), encoding="utf-8") as f:
        K = json.load(f)["H8"]["adaylar"]
    out = {"n_hewitt_toplam": int(mjd.size), "gunler": {}}
    top = {"n_H_yeni": 0, "N": 0, "N_q005": 0, "mu0": 0.0, "n_K": len(K), "n_K_q005": int(sum(a["q"] <= 0.05 for a in K)),
           "ileri_aday_icinde": 0, "n_H": 0, "n_ortak": 0}
    for g in sorted(sureler):
        A = [d for d in kat if d.gun == g]
        t0 = A[0].tstart_mjd
        tH = (mjd - t0) * 86400.0
        tH = tH[(tH > -900.0) & (tH < sureler[g] + 900.0)]      # güneş sistemi merkezi düzeltmesi en çok ~±500 s
        k = [a for a in K if a["gun"] == g]
        s = karsilastir([d.t_s for d in A], tH, [a["t_s"] for a in k], sureler[g], [a["q"] for a in k])
        if "H_yeni_s" in s:
            # yalnız rapor: H_yeni'nin kaçı S/N ≥ 6 ileri adaylarımız arasında (kabul edilmemiş olsa bile)
            ileri = [x.t_s for x in adaylar(os.path.join(KOK, "data", "gercek", "tarama", f"{g}_svd_prizma_ileri.csv"),
                                            sureler[g], 8.192e-05 * 8)]
            s["H_yeni_ileri_aday"] = eslesme_say(np.array(ileri), np.array(s["H_yeni_s"]))
            s["eslesen_adaylar"] = [a for a in k if any(abs(a["t_s"] - t) < 1e-6 for t in s["eslesen_aday_s"])]
            for key in ("n_H_yeni", "N", "mu0", "n_H", "n_ortak"):
                top[key] += s[key]
            top["N_q005"] += s.get("N_q005", 0)
            top["ileri_aday_icinde"] += s["H_yeni_ileri_aday"]
        # ön kayıt dışı keşif (geniş tolerans)
        ileri_t = [x.t_s for x in adaylar(os.path.join(KOK, "data", "gercek", "tarama", f"{g}_svd_prizma_ileri.csv"),
                                         sureler[g], 8.192e-05 * 8)]
        A_s = sorted(A, key=lambda d: d.t_s)
        ks = kesif([d.t_s for d in A_s], tH, [a["t_s"] for a in k], sureler[g], aday_q=[a["q"] for a in k], ek_hedef=ileri_t)
        if ks["gecerli"]:
            ks["eslesen_adaylar"] = [dict(k[i], hewitt_fark_ms=f) for i, f in ks["eslesen"]]
            snr = np.array([d.snr for d in A_s])
            yal = np.array(ks.pop("A_yalniz_idx"), dtype=int)
            ks["A_yalniz"] = int(yal.size)
            ks["A_yalniz_snr_medyan"] = float(np.median(snr[yal])) if yal.size else float("nan")
            ks["ortak_snr_medyan"] = float(np.median(np.delete(snr, yal))) if yal.size < snr.size else float("nan")
        s["kesif"] = ks
        out["gunler"][g] = s
    top["karar"] = ("HİZALANAMADI" if any(s["karar"] == "HİZALANAMADI" for s in out["gunler"].values())
                    else karar(top["n_H_yeni"], top["N"], top["mu0"]))
    out["toplam"] = top
    ks = [s["kesif"] for s in out["gunler"].values() if s["kesif"]["gecerli"]]
    out["kesif_toplam"] = {k: (float if k == "mu0" else int)(sum(x[k] for x in ks))
                           for k in ("n_H", "n_ortak", "n_H_yeni", "N", "N_q005", "mu0", "H_yeni_ek_hedefte", "A_yalniz")}
    return out


def rapor_yaz(s: dict) -> str:
    t = s["toplam"]
    md = ["# Bağımsız bir ekibin darbe listesiyle karşılaştırma (16. dal)", "",
          "Ön kayıt (tablo açılmadan commit edildi): `docs/superpowers/specs/2026-11-11-bagimsiz-liste-design.md`. "
          "Kod: `gercek/bagimsiz_liste.py`. Bağımsız liste: Hewitt ve ark. 2022 (MNRAS 515, 3577), Zenodo "
          f"10.5281/zenodo.7181266; {s['n_hewitt_toplam']} darbenin varış zamanı. Karşılaştırılan: 15. dalın yeni "
          f"sınıflandırıcısının kabul ettiği {t['n_K']} katalog dışı aday ({t['n_K_q005']} tanesi q ≤ 0.05).", "",
          "Hizalama yalnız iki listenin ortak darbeleriyle yapıldı (katalog dışı adaylara bakılmadan): t_A = a + b · t_H.", "",
          "| Gün | Aggarwal (A) | Hewitt (H) | Ortak | Hizalama çifti | Artık (MAD) | b − 1 | H_yeni | Eşleşen aday (N) | Rastlantı beklentisi | Karar |",
          "|---|---|---|---|---|---|---|---|---|---|---|"]
    for g, o in s["gunler"].items():
        h = o["hizalama"]
        if o["karar"] == "HİZALANAMADI":
            md.append(f"| {g} | {o['n_A']} | {o['n_H']} | – | {h['n_cift']} | – | – | – | – | – | HİZALANAMADI |")
            continue
        md.append(f"| {g} | {o['n_A']} | {o['n_H']} | {o['n_ortak']} | {h['n_cift']} | {h['mad_s'] * 1e3:.1f} ms | "
                  f"{h['b'] - 1:+.1e} | {o['n_H_yeni']} | {o['N']} | {o['mu0']:.2f} | {o['karar']} |")
    md += ["", f"**Toplam:** H_yeni = {t['n_H_yeni']}, eşleşen aday N = {t['N']} (bunların {t['N_q005']} tanesi q ≤ 0.05), "
           f"rastlantı beklentisi {t['mu0']:.2f} → **B1: {t['karar']}**.",
           f"Yalnız rapor: H_yeni'nin {t['ileri_aday_icinde']} tanesi S/N ≥ 6 ileri adaylarımız arasında (sınıflandırıcı kabul "
           "etmese bile).", "",
           "| Gün | t (s) | DM | S/N | q | Hewitt listesinde |", "|---|---|---|---|---|---|"]
    for g, o in s["gunler"].items():
        for a in o.get("eslesen_adaylar", []):
            md.append(f"| {g} | {a['t_s']:.2f} | {a['dm']:.1f} | {a['snr']:.1f} | {a['q']:.3f} | evet |")
    kt = s.get("kesif_toplam")
    if kt:
        md += ["", "## Keşif niteliğinde (ön kayıt DIŞI): geniş toleransla karşılaştırma", "",
               f"Ön kayıtlı hizalama ölçütü (artık MAD ≤ 10 ms) tutmadı: iki listenin zaman tanımları darbeden darbeye "
               f"±0.25 s kadar saçılıyor. Bu yüzden aşağıdaki analiz ön kayıt dışıdır. Tolerans ±{KESIF_TOL_S:g} s; aday "
               "eşleşmeleri sayılmadan önce sabitlendi; rastlantı beklentisi aynı kaydırma kontrolüyle ölçüldü.", "",
               "| Gün | Hewitt (H) | Aggarwal (A) | Ortak | Yalnız H (H_yeni) | Yalnız A | Artık MAD | Eşleşen adayımız | Rastlantı beklentisi (en çok) | H_yeni'den S/N ≥ 6 adayımız olan |",
               "|---|---|---|---|---|---|---|---|---|---|"]
        for g, o in s["gunler"].items():
            k = o["kesif"]
            if k["gecerli"]:
                md.append(f"| {g} | {k['n_H']} | {k['n_A']} | {k['n_ortak']} | {k['n_H_yeni']} | {k['A_yalniz']} | "
                          f"{k['artik_mad_ms']:.0f} ms | {k['N']} | {k['mu0']:.2f} ({k['kaydirma_en_cok']}) | {k['H_yeni_ek_hedefte']} |")
        md += ["", f"**Toplam (keşif):** Hewitt listesinde olup Aggarwal kataloğunda olmayan {kt['n_H_yeni']} darbe var. Katalog dışı "
               f"{t['n_K']} adayımızın **{kt['N']} tanesi** bunlarla çakışıyor ({kt['N_q005']} tanesi q ≤ 0.05); zaman kaydırmalı "
               f"kontrolde beklenen rastlantı {kt['mu0']:.2f}. Ayrıca bu {kt['n_H_yeni']} darbenin {kt['H_yeni_ek_hedefte']} tanesi "
               "S/N ≥ 6 ileri adaylarımız arasında (sınıflandırıcı saatte ≤ 1 yanlış alarm eşiğinde hepsini kabul etmedi).", "",
               "| Gün | t (s) | DM | S/N | q | Hewitt zamanından fark |", "|---|---|---|---|---|---|"]
        for g, o in s["gunler"].items():
            for a in o["kesif"].get("eslesen_adaylar", []):
                md.append(f"| {g} | {a['t_s']:.2f} | {a['dm']:.1f} | {a['snr']:.1f} | {a['q']:.3f} | {a['hewitt_fark_ms']:+.0f} ms |")
    md += ["", "Sınır: iki liste aynı teleskop kaydından üretildi. Çakışma, farklı bir ekibin ve farklı bir hattın aynı olayı "
           "astrofiziksel saydığını gösterir; rastgele gürültüye karşı bağımsız bir kanıt değildir. Adayın Hewitt listesinde "
           "olmaması yanlış olduğunu göstermez.", "",
           "Yorum (sonuçlar görüldükten sonra): `docs/sonuclar/bagimsiz_liste_yorum.md`.", ""]
    yol = os.path.join(KOK, "docs", "sonuclar", "bagimsiz_liste.md")
    with open(yol, "w", encoding="utf-8") as f:
        f.write("\n".join(md))
    return yol


if __name__ == "__main__":
    s = calistir()
    with open(os.path.join(KOK, "data", "gercek", "katalog", "hewitt", "karsilastirma.json"), "w", encoding="utf-8") as f:
        json.dump(s, f, ensure_ascii=False, indent=1)
    print(json.dumps({"toplam": s["toplam"], "gunler": {g: {k: v for k, v in o.items() if k not in
                      ("H_yeni_s", "eslesen_aday_s", "eslesen_adaylar")} for g, o in s["gunler"].items()}}, ensure_ascii=False, indent=1))
    print(rapor_yaz(s))
