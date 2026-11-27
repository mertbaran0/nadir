"""Dava dosyası (14. dal, ön kayıt: docs/superpowers/specs/2026-11-10-dava-dosyasi-design.md): her kanıtın gücü cevabı
bilinen gruplarda (G: katalogla eşleşen gerçek darbeler, Y: ters zaman kesin yanlışları; tarama S/N ≤ 12) olabilirlik oranı
olarak ölçülür; birbirinin kopyası kanıtlar (Spearman |ρ| > 0.5) tek sayılır; log LR'ler toplanır (önsel 0.5) ve
gerçek / yanlış / bilinmiyor kararı verilir. Dosyanın kendisi G ∪ Y'de birini dışarıda bırakarak sınanır (H5).
Bağlı: gercek.kanit, gercek.dogrulama, numpy.
"""
from __future__ import annotations

import glob
import json
import os
import sys

if __package__ in (None, ""):
    sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import numpy as np

LOG_KIRP = float(np.log(20.0))
RHO_SINIR = 0.5
KNN_K = 7
GERCEK_ESIK, YANLIS_ESIK = 0.95, 0.05
KALIBRASYON_SNR = 12.0
KOK = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CIKTI = os.path.join(KOK, "data", "gercek", "dava")


def _silverman(v: np.ndarray) -> float:
    s = float(np.std(v))
    iqr = float(np.subtract(*np.percentile(v, [75, 25]))) / 1.34
    h = 0.9 * min(s, iqr if iqr > 0 else s) * v.size ** -0.2
    return max(h, 1e-6)


def _kde(x: float, v: np.ndarray) -> float:
    h = _silverman(v)
    return float(np.mean(np.exp(-0.5 * ((x - v) / h) ** 2)) / (h * np.sqrt(2 * np.pi)))


def kde_log_lr(x: float, g: np.ndarray, y: np.ndarray) -> float:
    """log p(x|G)/p(x|Y), Silverman bant genişliği, ±log 20 kırpma; eksik (nan) kanıt nötr (0)."""
    g, y = np.asarray(g, float), np.asarray(y, float)
    g, y = g[np.isfinite(g)], y[np.isfinite(y)]
    if not np.isfinite(x) or g.size < 3 or y.size < 3:
        return 0.0
    pg, py = _kde(x, g), _kde(x, y)
    return float(np.clip(np.log(max(pg, 1e-300)) - np.log(max(py, 1e-300)), -LOG_KIRP, LOG_KIRP))


def knn_log_lr(v: np.ndarray, G: np.ndarray, Y: np.ndarray, k: int = KNN_K) -> float:
    """K4: kosinüs uzaklığında k en yakın komşu; LR = [(k_G + 1)/(k_Y + 1)]·[(N_Y + 1)/(N_G + 1)]."""
    X = np.vstack([G, Y])
    lab = np.r_[np.ones(len(G)), np.zeros(len(Y))]
    nx = np.linalg.norm(X, axis=1) * (np.linalg.norm(v) or 1.0)
    d = 1.0 - (X @ v) / np.where(nx > 0, nx, 1.0)
    kg = float(lab[np.argsort(d)[:k]].sum())
    return float(np.log((kg + 1) / (k - kg + 1)) + np.log((len(Y) + 1) / (len(G) + 1)))


def _sira(a: np.ndarray) -> np.ndarray:
    o = np.argsort(a, kind="mergesort")
    r = np.empty(a.size)
    r[o] = np.arange(a.size)
    # eşitlere ortalama sıra
    for v in np.unique(a):
        i = a == v
        if i.sum() > 1:
            r[i] = r[i].mean()
    return r


def spearman(a, b) -> float:
    a, b = np.asarray(a, float), np.asarray(b, float)
    ok = np.isfinite(a) & np.isfinite(b)
    if ok.sum() < 3:
        return 0.0
    ra, rb = _sira(a[ok]), _sira(b[ok])
    if ra.std() == 0 or rb.std() == 0:
        return 0.0
    return float(np.corrcoef(ra, rb)[0, 1])


def auc(puan, etiket) -> float:
    p, e = np.asarray(puan, float), np.asarray(etiket, bool)
    r = _sira(p)
    n1, n0 = e.sum(), (~e).sum()
    return float((r[e].sum() - n1 * (n1 - 1) / 2) / (n1 * n0)) if n1 and n0 else 0.5


def grup_ici_rho(a, b, etiket) -> float:
    e = np.asarray(etiket, bool)
    a, b = np.asarray(a, float), np.asarray(b, float)
    return max(abs(spearman(a[e], b[e])), abs(spearman(a[~e], b[~e])))


def bagimsiz_sec(log_lr: dict, etiket) -> list[str]:
    """AUC'ye göre sıralı; seçilmişlerden biriyle GRUP İÇİ |ρ| > RHO_SINIR olan kanıt eklenmez (birleşik G ∪ Y'de iki
    bağımsız ama bilgili kanıt etiket yüzünden ilişkili görünür; naif birleştirme için gereken koşullu bağımsızlıktır —
    ön kayıt değişiklik notu 1)."""
    e = np.asarray(etiket, bool)
    sira = sorted(log_lr, key=lambda k: -abs(auc(log_lr[k], e) - 0.5))
    sec: list[str] = []
    for k in sira:
        if all(grup_ici_rho(log_lr[k], log_lr[s], e) <= RHO_SINIR for s in sec):
            sec.append(k)
    return sec


def karar(log_oran: float) -> str:
    p = 1.0 / (1.0 + np.exp(-log_oran))
    return "gerçek" if p >= GERCEK_ESIK else "yanlış" if p <= YANLIS_ESIK else "bilinmiyor"


class Kalibrasyon:
    """tablo: {kanıt: dizi (G ∪ Y)}, ses: (n, d) K4 vektörleri, etiket: True = G."""

    def __init__(self, tablo: dict, ses: np.ndarray, etiket):
        self.tablo = {k: np.asarray(v, float) for k, v in tablo.items()}
        self.ses = np.asarray(ses, float)
        self.e = np.asarray(etiket, bool)
        lr = {k: np.array([self._lr1(k, x, haric=i) for i, x in enumerate(v)]) for k, v in self.tablo.items()}
        lr["ses"] = np.array([self._lr_ses(s, haric=i) for i, s in enumerate(self.ses)])
        self.lr_ic = lr
        self.secilen = bagimsiz_sec(lr, self.e)
        self.auc = {k: auc(v, self.e) for k, v in lr.items()}

    def _lr1(self, k, x, haric=None):
        v = self.tablo[k]
        ic = np.ones(v.size, bool)
        if haric is not None:
            ic[haric] = False
        return kde_log_lr(x, v[ic & self.e], v[ic & ~self.e])

    def _lr_ses(self, s, haric=None):
        ic = np.ones(len(self.ses), bool)
        if haric is not None:
            ic[haric] = False
        return knn_log_lr(s, self.ses[ic & self.e], self.ses[ic & ~self.e])

    def puan(self, kanit: dict, ses_v) -> dict:
        lr = {k: self._lr1(k, float(kanit.get(k, np.nan))) for k in self.tablo}
        lr["ses"] = self._lr_ses(np.asarray(ses_v, float))
        top = float(sum(lr[k] for k in self.secilen))
        return {"log_lr": lr, "toplam": top, "sonsal": float(1 / (1 + np.exp(-top))), "karar": karar(top)}


def loo(tablo: dict, ses: np.ndarray, etiket) -> dict:
    """Her öğe dışarıda: kalibrasyon (seçim dahil) kalanlarla yeniden; karar o öğeye."""
    e = np.asarray(etiket, bool)
    kararlar = []
    for i in range(e.size):
        ic = np.ones(e.size, bool)
        ic[i] = False
        k = Kalibrasyon({a: np.asarray(v)[ic] for a, v in tablo.items()}, np.asarray(ses)[ic], e[ic])
        kararlar.append(k.puan({a: float(np.asarray(v)[i]) for a, v in tablo.items()}, np.asarray(ses)[i])["karar"])
    kararlar = np.array(kararlar)
    g = kararlar == "gerçek"
    return {"kararlar": kararlar.tolist(), "kesinlik": float(e[g].mean()) if g.any() else float("nan"),
            "g_gercek_orani": float(g[e].mean()), "y_yanlis_orani": float((kararlar[~e] == "yanlış").mean()),
            "g_yanlis_orani": float((kararlar[e] == "yanlış").mean()), "y_gercek": int((g & ~e).sum()),
            "n_g": int(e.sum()), "n_y": int((~e).sum())}


# ---------------------------------------------------------------- v2 (ön kayıt: 2026-11-10-dava-dosyasi-v2-design.md)

AUC_ESIK_V2 = 0.60
LAMBDA_V2 = 1.0


def lojistik_egit(X: np.ndarray, y, lam: float = LAMBDA_V2, adim: int = 50) -> tuple[np.ndarray, float]:
    """L2 cezalı (sabit hariç), sınıf ağırlıkları dengeli lojistik regresyon; Newton (IRLS)."""
    X, y = np.asarray(X, float), np.asarray(y, bool).astype(float)
    n, d = X.shape
    n1, n0 = y.sum(), n - y.sum()
    sw = np.where(y > 0, n / (2 * max(n1, 1)), n / (2 * max(n0, 1)))
    A = np.hstack([X, np.ones((n, 1))])
    th = np.zeros(d + 1)
    R = np.eye(d + 1) * lam
    R[-1, -1] = 0.0
    for _ in range(adim):
        p = 1 / (1 + np.exp(-(A @ th)))
        g = A.T @ (sw * (p - y)) + R @ th
        H = (A * (sw * p * (1 - p))[:, None]).T @ A + R + 1e-9 * np.eye(d + 1)
        st = np.linalg.solve(H, g)
        th -= st
        if np.abs(st).max() < 1e-10:
            break
    return th[:-1], float(th[-1])


def dengeli_kesinlik(tpr: float, fpr: float) -> float:
    return tpr / (tpr + fpr) if (tpr + fpr) > 0 else float("nan")


class KalibrasyonV2:
    """v1 kalibrasyonunun LOO log LR'leri; AUC < 0.60 kanıtlar elenir, grup içi |ρ| kuralı, lojistik birleştirme."""

    def __init__(self, tablo: dict, ses: np.ndarray, etiket):
        self.v1 = Kalibrasyon(tablo, ses, etiket)
        e = self.v1.e
        aday = {k: v for k, v in self.v1.lr_ic.items() if self.v1.auc[k] >= AUC_ESIK_V2}
        self.secilen = bagimsiz_sec(aday, e) if aday else []
        X = np.column_stack([self.v1.lr_ic[k] for k in self.secilen]) if self.secilen else np.zeros((e.size, 0))
        self.w, self.b = lojistik_egit(X, e)

    def puan(self, kanit: dict, ses_v) -> dict:
        p1 = self.v1.puan(kanit, ses_v)
        x = np.array([p1["log_lr"][k] for k in self.secilen])
        top = float(x @ self.w + self.b)
        return {"log_lr": p1["log_lr"], "toplam": top, "sonsal": float(1 / (1 + np.exp(-top))), "karar": karar(top),
                "v1": p1}


# ---------------------------------------------------------------- gerçek veri


def cevre_referansi(dosya, n: int = 40, yari_s: float = 30.0) -> float:
    from gercek.kesit import ham_kesit
    from gercek.tarama import normallestir
    v = []
    for t in np.linspace(yari_s + 5, dosya.sure_s - yari_s - 5, n):
        x, _ = ham_kesit(dosya, t - yari_s, t + yari_s)
        z, m = normallestir(x)
        v.append(float(z[m].mean(0).std()))
    return float(np.median(v))


def cevre_orani(dosya, t_s: float, ref: float, yari_s: float = 30.0) -> float:
    """K6: ±30 s penceredeki (8× seyreltilmiş) kanal ortalaması std'si / dosya geneli medyanı."""
    from gercek.kesit import ham_kesit
    from gercek.tarama import normallestir
    x, _ = ham_kesit(dosya, max(t_s - yari_s, 0.0), min(t_s + yari_s, dosya.sure_s))
    z, m = normallestir(x)
    return float(z[m].mean(0).std()) / ref


def _is(a):
    from gercek.dogrulama import _kesit, tam_cozunurluk
    from gercek.kanit import kanitlar
    from moduller.rf.okuyucu import FilDosyasi
    yol, oge, ref = a
    d = FilDosyasi(yol)
    yon = "ters" if oge["grup"] == "ters" else "ileri"
    r = tam_cozunurluk(d, oge["t_s"], oge["dm"], yon=yon, yontem="svd_prizma")
    z, m, t_bas, g = _kesit(d, r["t_s"], r["dm"] + 5.0, yon, "ham")
    i0 = int(round((r["t_s"] - t_bas) / g.tsamp_s))
    w = max(int(round(r["w_s"] / g.tsamp_s)), 1)
    k = kanitlar(z, m, g, r["dm"], i0 - w // 2, w)
    ses = k.pop("ses").tolist()
    k = {a: float(v) for a, v in k.items()}
    k["w_ms"] = r["w_s"] * 1e3
    k["cevre_orani"] = cevre_orani(d, oge["t_s"], ref)
    return {**{a: oge[a] for a in ("grup", "gun", "t_s", "dm", "snr")}, "t_tam": r["t_s"], "dm_tam": r["dm"],
            "snr_tam": r["snr"], "kanit": k, "ses": ses}


KANITLAR = ("snr_ham", "bilesen_orani", "alfa_sapma", "dchi2", "w_ms", "f_merkez", "bant_fwhm", "dm0_orani",
            "negatif_dm_snr", "en_parlak_kanal_payi", "cevre_orani")


def hesapla(isci: int) -> list[dict]:
    from moduller.rf.okuyucu import FilDosyasi
    s = json.load(open(os.path.join(KOK, "data", "gercek", "dogrulama_svd_prizma", "sonuc.json"), encoding="utf-8"))
    yollar = {os.path.basename(y).split("_")[1]: y
              for y in glob.glob(os.path.join(KOK, "data", "gercek", "acik", "**", "*.fil"), recursive=True)}
    ref = {g: cevre_referansi(FilDosyasi(y)) for g, y in yollar.items()}
    isler = [(yollar[o["gun"]], o, ref[o["gun"]]) for o in s["sonuc"]]
    from concurrent.futures import ProcessPoolExecutor
    with ProcessPoolExecutor(isci) as ex:
        return list(ex.map(_is, isler, chunksize=2))


def degerlendir(ogeler: list[dict]) -> dict:
    kal = [o for o in ogeler if o["grup"] in ("katalog", "ters") and o["snr"] <= KALIBRASYON_SNR]
    e = np.array([o["grup"] == "katalog" for o in kal])
    tablo = {k: np.array([o["kanit"][k] for o in kal]) for k in KANITLAR}
    ses = np.array([o["ses"] for o in kal])
    L = loo(tablo, ses, e)
    K = Kalibrasyon(tablo, ses, e)
    adaylar = []
    for o in ogeler:
        if o["grup"] == "katalog_disi":
            p = K.puan(o["kanit"], o["ses"])
            adaylar.append({a: o[a] for a in ("gun", "t_s", "dm", "snr", "snr_tam", "dm_tam")} |
                           {"toplam": p["toplam"], "sonsal": p["sonsal"], "karar": p["karar"],
                            "log_lr": {k: round(v, 2) for k, v in p["log_lr"].items()}, "kanit": o["kanit"]})
    # kalibrasyon dışı (S/N > 12) bilinen öğeler: ek sınama
    dis = [o for o in ogeler if o["grup"] in ("katalog", "ters") and o["snr"] > KALIBRASYON_SNR]
    dis_k = [{"grup": o["grup"], "karar": K.puan(o["kanit"], o["ses"])["karar"]} for o in dis]
    h5 = (L["kesinlik"] >= 0.95) and (L["g_gercek_orani"] >= 0.30)
    return {"n_g": L["n_g"], "n_y": L["n_y"], "loo": {k: v for k, v in L.items() if k != "kararlar"},
            "H5": "KABUL" if h5 else "RED", "secilen": K.secilen, "auc": K.auc,
            "rho": {f"{a}|{b}": grup_ici_rho(K.lr_ic[a], K.lr_ic[b], K.e) for i, a in enumerate(K.lr_ic)
                    for b in list(K.lr_ic)[i + 1:]},
            "adaylar": adaylar, "kalibrasyon_disi": dis_k}


def rapor_yaz(s: dict) -> str:
    L = s["loo"]
    md = ["# Dava dosyası — tek tek aday için kalibre kanıt birleştirme (14. dal)", "",
          "Ön kayıt (sonuçlardan önce commit edildi): `docs/superpowers/specs/2026-11-10-dava-dosyasi-design.md`. "
          "Kod: `gercek/kanit.py`, `gercek/dava.py`. Kanıtların gücü yalnız cevabı bilinen gruplarda ölçüldü: G = katalogla "
          f"eşleşen gerçek darbeler, Y = ters zaman kesin yanlışları, ikisi de tarama S/N ≤ {KALIBRASYON_SNR:g} "
          f"(n_G = {s['n_g']}, n_Y = {s['n_y']}). İncelenen 29 aday kalibrasyonda kullanılmadı.", "",
          "## 1. Kanıtların tek tek gücü (G ∪ Y, birini dışarıda bırakarak log LR'nin AUC'si)", "",
          "| Kanıt | AUC | Dosyada |", "|---|---|---|"]
    for k, v in sorted(s["auc"].items(), key=lambda q: -abs(q[1] - 0.5)):
        md.append(f"| {k} | {v:.2f} | {'evet' if k in s['secilen'] else 'hayır (başka bir kanıtla |ρ| > 0.5 ya da sıra)'} |")
    md += ["", "## 2. H5 — dosyanın kendisinin sınaması (LOO)", "",
           f"- \"Gerçek\" kararlarının kesinliği: **{L['kesinlik']:.3f}** (ölçüt ≥ 0.95); Y'den \"gerçek\" denen: {L['y_gercek']}.",
           f"- G'nin \"gerçek\" kararı alan oranı: **{L['g_gercek_orani']:.2f}** (ölçüt ≥ 0.30).",
           f"- Y'nin \"yanlış\" kararı alan oranı: {L['y_yanlis_orani']:.2f}; G'nin yanlışlıkla \"yanlış\" denen oranı: "
           f"{L['g_yanlis_orani']:.2f}.",
           f"- **H5: {s['H5']}**" + ("" if s["H5"] == "KABUL" else " — adaylara verilen kararlar yalnız keşif niteliğinde."), ""]
    dk = s["kalibrasyon_disi"]
    if dk:
        gg = [d for d in dk if d["grup"] == "katalog"]
        yy = [d for d in dk if d["grup"] == "ters"]
        md += [f"Kalibrasyon dışı (S/N > {KALIBRASYON_SNR:g}) bilinen öğeler: G {sum(d['karar'] == 'gerçek' for d in gg)}/{len(gg)} "
               f"\"gerçek\"; Y {sum(d['karar'] == 'gerçek' for d in yy)}/{len(yy)} \"gerçek\".", ""]
    md += ["## 3. 29 katalog dışı aday", "",
           "| Gün | t (s) | DM | S/N | Sonsal | Karar | En büyük katkılar (log LR) |", "|---|---|---|---|---|---|---|"]
    for a in sorted(s["adaylar"], key=lambda q: -q["sonsal"]):
        katki = sorted(((k, v) for k, v in a["log_lr"].items() if k in s["secilen"]), key=lambda q: -abs(q[1]))[:3]
        md.append(f"| {a['gun']} | {a['t_s']:.2f} | {a['dm']:.1f} | {a['snr']:.1f} | {a['sonsal']:.3f} | {a['karar']} | "
                  + ", ".join(f"{k} {v:+.1f}" for k, v in katki) + " |")
    say = {k: sum(a["karar"] == k for a in s["adaylar"]) for k in ("gerçek", "bilinmiyor", "yanlış")}
    md += ["", f"Özet: gerçek {say['gerçek']}, bilinmiyor {say['bilinmiyor']}, yanlış {say['yanlış']}. Önsel 0.5 (bilgisiz).", "",
           "Yorum (sonuçlar görüldükten sonra): `docs/sonuclar/dava_dosyasi_yorum.md`.", ""]
    yol = os.path.join(KOK, "docs", "sonuclar", "dava_dosyasi.md")
    with open(yol, "w", encoding="utf-8") as f:
        f.write("\n".join(md))
    return yol


def ayrilmis_kume() -> list[dict]:
    """v2 sınav kümesi: G′ = svd ileri adaylarından katalogla eşleşen ama sınıflandırıcının reddettiği (13. dal
    gruplarında yok); Y′ = svd eğitim kümesindeki ters adaylardan 13. dal Y seçimine girmeyenler."""
    from gercek.egitim_kumesi import kume_oku
    from gercek.katalog import katalog_oku
    from gercek.kiyas import Aday, eslestir
    rows = kume_oku(os.path.join(KOK, "data", "gercek", "siniflandirici_svd_prizma", "kume.csv"))
    d = json.load(open(os.path.join(KOK, "data", "gercek", "dogrulama_svd_prizma", "sonuc.json"), encoding="utf-8"))
    kul = {(o["gun"], round(o["t_s"], 3)) for o in d["sonuc"]}
    kat = katalog_oku()
    out = []
    for g in sorted({r["gun"] for r in rows}):
        il = [r for r in rows if r["gun"] == g and r["kaynak"] == "ileri_aday"]
        ad = [Aday(float(r["t_s"]), float(r["dm"]), float(r["w_s"]), float(r["snr"])) for r in il]
        for a in eslestir([k for k in kat if k.gun == g], ad).values():
            if (g, round(a.t_s, 3)) not in kul:
                out.append({"grup": "katalog", "gun": g, "t_s": a.t_s, "dm": a.dm, "snr": a.snr})
        for r in rows:
            if r["gun"] == g and r["kaynak"] == "ters_aday" and (g, round(float(r["t_s"]), 3)) not in kul:
                out.append({"grup": "ters", "gun": g, "t_s": float(r["t_s"]), "dm": float(r["dm"]), "snr": float(r["snr"])})
    return out


def hesapla_ayrilmis(isci: int) -> list[dict]:
    from moduller.rf.okuyucu import FilDosyasi
    yollar = {os.path.basename(y).split("_")[1]: y
              for y in glob.glob(os.path.join(KOK, "data", "gercek", "acik", "**", "*.fil"), recursive=True)}
    ref = {g: cevre_referansi(FilDosyasi(y)) for g, y in yollar.items()}
    isler = [(yollar[o["gun"]], o, ref[o["gun"]]) for o in ayrilmis_kume()]
    from concurrent.futures import ProcessPoolExecutor
    with ProcessPoolExecutor(isci) as ex:
        return list(ex.map(_is, isler, chunksize=2))


def _olc(ayrilmis: list[dict], fn) -> dict:
    kr = [(o["grup"], fn(o)["karar"]) for o in ayrilmis]
    nG, nY = sum(g == "katalog" for g, _ in kr), sum(g == "ters" for g, _ in kr)
    tp = sum(g == "katalog" and k == "gerçek" for g, k in kr)
    fp = sum(g == "ters" and k == "gerçek" for g, k in kr)
    tpr, fpr = tp / max(nG, 1), fp / max(nY, 1)
    return {"n_g": nG, "n_y": nY, "tp": tp, "fp": fp, "tpr": tpr, "fpr": fpr,
            "dengeli_kesinlik": dengeli_kesinlik(tpr, fpr),
            "ham_kesinlik": tp / (tp + fp) if tp + fp else float("nan"),
            "g_yanlis": sum(g == "katalog" and k == "yanlış" for g, k in kr) / max(nG, 1),
            "y_yanlis": sum(g == "ters" and k == "yanlış" for g, k in kr) / max(nY, 1)}


def degerlendir_v2(ogeler: list[dict], ayrilmis: list[dict]) -> dict:
    kal = [o for o in ogeler if o["grup"] in ("katalog", "ters") and o["snr"] <= KALIBRASYON_SNR]
    e = np.array([o["grup"] == "katalog" for o in kal])
    tablo = {k: np.array([o["kanit"][k] for o in kal]) for k in KANITLAR}
    K = KalibrasyonV2(tablo, np.array([o["ses"] for o in kal]), e)
    sonuc = {"v2": _olc(ayrilmis, lambda o: K.puan(o["kanit"], o["ses"])),
             "v1": _olc(ayrilmis, lambda o: K.v1.puan(o["kanit"], o["ses"]))}
    v2 = sonuc["v2"]
    h6 = v2["dengeli_kesinlik"] >= 0.95 and v2["tpr"] >= 0.30
    adaylar = []
    for o in ogeler:
        if o["grup"] == "katalog_disi":
            p = K.puan(o["kanit"], o["ses"])
            adaylar.append({a: o[a] for a in ("gun", "t_s", "dm", "snr")} |
                           {"toplam": p["toplam"], "sonsal": p["sonsal"], "karar": p["karar"]})
    return {"H6": "KABUL" if h6 else "RED", "ayrilmis": sonuc, "secilen": K.secilen,
            "agirlik": dict(zip(K.secilen, map(float, K.w))), "sabit": K.b, "auc": K.v1.auc, "adaylar": adaylar}


def rapor_yaz_v2(s: dict) -> str:
    md = ["# Dava dosyası v2 — ayrılmış sınav kümesinde (14. dal)", "",
          "Ön kayıt (G′/Y′ kanıtları hesaplanmadan commit edildi): `docs/superpowers/specs/2026-11-10-dava-dosyasi-v2-design.md`. "
          "Kalibrasyon yalnız v1'in G/Y kümesiyle; sınav, hiç kullanılmamış G′ (sınıflandırıcının reddettiği katalog darbeleri) "
          "ve Y′ (kullanılmamış ters adaylar) üzerinde. Kod: `gercek/dava.py`.", "",
          f"Seçilen kanıtlar (LOO AUC ≥ {AUC_ESIK_V2}, grup içi |ρ| ≤ {RHO_SINIR}) ve lojistik ağırlıkları: "
          + ", ".join(f"{k} {v:+.2f}" for k, v in s["agirlik"].items()) + f"; sabit {s['sabit']:+.2f}.", "",
          "| Sürüm | G′ (n) | Y′ (n) | G′ 'gerçek' (TPR) | Y′ 'gerçek' (FPR) | Dengeli kesinlik | Ham kesinlik | G′ 'yanlış' | Y′ 'yanlış' |",
          "|---|---|---|---|---|---|---|---|---|"]
    for ad, et in (("v2", "lojistik"), ("v1", "naif toplam")):
        o = s["ayrilmis"][ad]
        md.append(f"| {ad} ({et}) | {o['n_g']} | {o['n_y']} | {o['tp']} ({o['tpr']:.2f}) | {o['fp']} ({o['fpr']:.3f}) | "
                  f"{o['dengeli_kesinlik']:.3f} | {o['ham_kesinlik']:.3f} | {o['g_yanlis']:.2f} | {o['y_yanlis']:.2f} |")
    md += ["", f"**H6** (v2 dengeli kesinlik ≥ 0.95 ve TPR ≥ 0.30): **{s['H6']}**.", "",
           "## 29 katalog dışı aday (v2)" + ("" if s["H6"] == "KABUL" else " — yalnız keşif niteliğinde"), "",
           "| Gün | t (s) | DM | S/N | Sonsal | Karar |", "|---|---|---|---|---|---|"]
    for a in sorted(s["adaylar"], key=lambda q: -q["sonsal"]):
        md.append(f"| {a['gun']} | {a['t_s']:.2f} | {a['dm']:.1f} | {a['snr']:.1f} | {a['sonsal']:.3f} | {a['karar']} |")
    say = {k: sum(a["karar"] == k for a in s["adaylar"]) for k in ("gerçek", "bilinmiyor", "yanlış")}
    md += ["", f"Özet: gerçek {say['gerçek']}, bilinmiyor {say['bilinmiyor']}, yanlış {say['yanlış']}.", "",
           "Yorum (sonuçlar görüldükten sonra): `docs/sonuclar/dava_dosyasi_v2_yorum.md`.", ""]
    yol = os.path.join(KOK, "docs", "sonuclar", "dava_dosyasi_v2.md")
    with open(yol, "w", encoding="utf-8") as f:
        f.write("\n".join(md))
    return yol


if __name__ == "__main__":
    os.makedirs(CIKTI, exist_ok=True)
    k_yol = os.path.join(CIKTI, "kanit.json")
    if not os.path.isfile(k_yol) or (len(sys.argv) > 1 and sys.argv[1] == "yeniden"):
        og = hesapla(max((os.cpu_count() or 4) - 2, 1))
        with open(k_yol, "w", encoding="utf-8") as f:
            json.dump(og, f, ensure_ascii=False)
    og = json.load(open(k_yol, encoding="utf-8"))
    s = degerlendir(og)
    with open(os.path.join(CIKTI, "sonuc.json"), "w", encoding="utf-8") as f:
        json.dump(s, f, ensure_ascii=False, indent=1)
    print(json.dumps({k: s[k] for k in ("n_g", "n_y", "loo", "H5", "secilen")}, ensure_ascii=False))
    print(rapor_yaz(s))
    if len(sys.argv) > 1 and sys.argv[1] == "v2":
        a_yol = os.path.join(CIKTI, "kanit_ayrilmis.json")
        if not os.path.isfile(a_yol):
            ay = hesapla_ayrilmis(max((os.cpu_count() or 4) - 2, 1))
            with open(a_yol, "w", encoding="utf-8") as f:
                json.dump(ay, f, ensure_ascii=False)
        ay = json.load(open(a_yol, encoding="utf-8"))
        s2 = degerlendir_v2(og, ay)
        with open(os.path.join(CIKTI, "sonuc_v2.json"), "w", encoding="utf-8") as f:
            json.dump(s2, f, ensure_ascii=False, indent=1)
        print(json.dumps({k: s2[k] for k in ("H6", "ayrilmis", "agirlik")}, ensure_ascii=False))
        print(rapor_yaz_v2(s2))
