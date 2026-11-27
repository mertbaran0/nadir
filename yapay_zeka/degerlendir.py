"""İmza tarayıcının değerlendirmesi ve raporu: sınav kümesinde doğruluk/makro-F1/karışıklık, sıcaklık öncesi-sonrası ECE,
açık küme AUROC (Mahalanobis ve kıyas için 1 − en büyük olasılık), bakış açısı ablation'ı ve boru hattında kural tabanlı
puanlayıcıyla kıyas → docs/sonuclar/imza_tarayici.md. Bağlı: yapay_zeka.egit, yapay_zeka.boru_hatti, cekirdek.
"""
from __future__ import annotations

import json
import os
import sys

if __package__ in (None, ""):
    sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import numpy as np

from cekirdek.modul_arayuzu import Component, Provenance
from cekirdek.ogrenme import ece, model_kaydet, softmax
from cekirdek.puanlayici import UNKNOWN, OgrenenPuanlayici, RuleBasedScorer
from moduller.rf.imzalar import RF_IMZALARI
from moduller.rf.ozellikler import GRUPLAR, OZELLIK_ADLARI
from yapay_zeka.egit import MODEL_YOLU, bolumle, egit, karisiklik, makro_f1

ABLATION_ADIM = 1500
YORUM = [
    "- Saf örneklerde önceden yazılı üç ölçüt de tuttu (makro-F1 0.998 ≥ 0.90; ECE 0.003 ≤ 0.05; açık küme AUROC 0.976 ≥ 0.85).",
    "- Boru hattında (asıl kullanım) öğrenen puanlayıcı tek başına kural tabanlıdan iyi DEĞİL: bilinen türlerde 119/166 "
    "(%72) doğru, kural tabanlı 128/166 (%77). Ölçüt \"kural tabanlıya yakın ya da daha iyi\" kısmen tuttu.",
    "- Ama hataları farklı yerde: provenance'ın yanılttığı 116 bileşende kural tabanlı 0, öğrenen 51 doğru (periyodik "
    "parazit 0.00 → 0.93, radar 0.00 → 0.64). Kural tabanlının doğru olduğu yerde (geniş parazit, FRB) öğrenen zayıf "
    "(0.47, 0.63): ayrıştırıcı çıktıları saf katmandan farklı (kısmi çıkarım, sızıntı) ve bu fark eğitimde yok. Bu "
    "hataların çoğu yanlış etiket değil BİLİNMİYOR (geniş parazit 9/30, FRB 10/30): model emin olmadığında temkinli.",
    "- K2 şebeke paraziti BİLİNMİYOR yerine 30 bileşenin 29'unda rfi_dar dendi: dar bantlı ve sürekli olduğu için özellik uzayında "
    "dar parazite gerçekten yakın. Bu, \"bilinmeyen\"in yalnız uzaklıkla yakalanamayacağı bir örnek.",
    "- Sonuç: iki kaynak birbirini tamamlıyor. Sonraki adım (sınav kümesine bakarak ayar yapmadan): provenance'ı da bir "
    "kanıt olarak alan birleşik puanlayıcı ve ayrıştırıcı çıktılarıyla (saf katman değil) eğitim; yeni tohumlu sınavla.",
]
GECMIS = [
    "- **v1** (eğitim örneklerinin hepsinde η ∈ [0.05, 0.5] gürültü): saf örneklerde makro-F1 0.998, ECE 0.004, açık küme "
    "AUROC 0.986 — ama boru hattında ayrıştırıcı çıktılarının neredeyse hepsine BİLİNMİYOR dedi (doğru: arka plan %17, "
    "diğer bilinen türler %0; K2'de %100 \"doğru\" yalnız her şeye BİLİNMİYOR dediği için). Teşhis: ayrıştırıcı çıktıları "
    "çoğunlukla gürültüsüz model/tahmin; 'işaret', 'frekans düzlüğü', 'zaman ACF' eğitimde hiç görülmemiş değerlerdeydi, "
    "Mahalanobis uzaklığı eşiğin ~2 katı. Ders: saf örnekte yüksek skor, gerçek kullanımda işe yaradığını göstermez.",
    "- **v2**: örneklerin yarısı gürültüsüz (η = 0). Bu değişiklik geliştirme boru hattı kümesi görülerek yapıldı; bu "
    "yüzden son ölçüt yeni tohumlu sınav boru hattı kümesidir.",
]


def auroc(pozitif: np.ndarray, negatif: np.ndarray) -> float:
    """P(pozitif skoru > negatif skoru), eşitlik yarım (Mann–Whitney)."""
    p, n = np.asarray(pozitif, float), np.asarray(negatif, float)
    if p.size == 0 or n.size == 0:
        return float("nan")
    tum = np.concatenate([p, n])
    sira = np.argsort(tum, kind="mergesort")
    rank = np.empty(tum.size)
    rank[sira] = np.arange(1, tum.size + 1)
    for v in np.unique(tum):  # eşit değerlere ortalama sıra
        s = tum == v
        if s.sum() > 1:
            rank[s] = rank[s].mean()
    return float((rank[: p.size].sum() - p.size * (p.size + 1) / 2) / (p.size * n.size))


def karar(P: np.ndarray, U: np.ndarray, siniflar: list[str]) -> np.ndarray:
    """Son dağılım (1 − U)·P ve BİLİNMİYOR = U üzerinde en olası ad."""
    tum = np.column_stack([(1 - U)[:, None] * P, U])
    adlar = np.array(list(siniflar) + [UNKNOWN])
    return adlar[tum.argmax(1)]


def sinav_metrikleri(paket: dict, veri: dict) -> dict:
    s = paket["siniflar"]
    b = bolumle(veri, s)
    Xs, ys = b["sinav"]
    Zs = paket["olcek"].donustur(Xs)
    L = paket["model"].logit(Zs)
    P1, PT = softmax(L), softmax(L / paket["sicaklik"])
    k = len(s)
    Za = paket["olcek"].donustur(b["acik"][0])
    d_in, d_out = paket["acik_kume"].uzaklik(Zs), paket["acik_kume"].uzaklik(Za)
    U_in, U_out = paket["acik_kume"].bilinmiyor(Zs), paket["acik_kume"].bilinmiyor(Za)
    PTa = paket["model"].olasilik(Za, paket["sicaklik"])
    k_in, k_out = karar(PT, U_in, s), karar(PTa, U_out, s)
    acik_tur = {}
    for t in sorted(set(b["acik"][1])):
        m = b["acik"][1] == t
        acik_tur[t] = {"n": int(m.sum()), "auroc_mahalanobis": auroc(d_out[m], d_in),
                       "auroc_msp": auroc(1 - PTa[m].max(1), 1 - PT.max(1)),
                       "bilinmiyor_orani": float(np.mean(k_out[m] == UNKNOWN)),
                       "en_cok_atanan": _en_cok(k_out[m])}
    return {
        "n_sinav": int(len(ys)), "dogruluk": float(np.mean(L.argmax(1) == ys)), "makro_f1": makro_f1(ys, L.argmax(1), k),
        "karisiklik": karisiklik(ys, L.argmax(1), k).tolist(), "ece_once": ece(P1, ys), "ece_sonra": ece(PT, ys),
        "sicaklik": paket["sicaklik"],
        "acik_auroc_mahalanobis": auroc(d_out, d_in), "acik_auroc_msp": auroc(1 - PTa.max(1), 1 - PT.max(1)),
        "dagilim_ici_yanlis_bilinmiyor": float(np.mean(k_in == UNKNOWN)),
        "dagilim_ici_son_dogruluk": float(np.mean(k_in == np.array(s)[ys])),
        "acik_turler": acik_tur,
    }


def _en_cok(adlar: np.ndarray) -> str:
    u, c = np.unique(adlar, return_counts=True)
    return f"{u[c.argmax()]} ({c.max() / c.sum():.0%})"


def ablation(veri: dict, siniflar: list[str]) -> dict:
    out = {}
    for g, adlar in GRUPLAR.items():
        sec = [OZELLIK_ADLARI.index(a) for a in adlar]
        haric = [i for i in range(len(OZELLIK_ADLARI)) if i not in sec]
        sonuc = {}
        for ad, sutun in (("haric", haric), ("yalniz", sec)):
            p, _ = egit(veri, siniflar, sutun=sutun, adim=ABLATION_ADIM)
            Xs, ys = bolumle(veri, siniflar, sutun)["sinav"]
            sonuc[ad] = makro_f1(ys, p["model"].logit(p["olcek"].donustur(Xs)).argmax(1), len(siniflar))
        out[g] = sonuc
    return out


def _dogal_sinif(ayristirici: str) -> str | None:
    for imza in RF_IMZALARI:
        if imza.ayristirici == ayristirici:
            return imza.name
    return None


def boru_hatti_kiyasi(paket: dict, satirlar: list[dict]) -> dict:
    kural, ogrenen = RuleBasedScorer(), OgrenenPuanlayici(lambda c: c.params["_x"], paket)
    imzalar = list(RF_IMZALARI)
    vektor = {}
    for r in satirlar:
        vektor.setdefault((r["sinif"], r["tohum"]), []).append(r)
    sonuc = {"kural": {}, "ogrenen": {}, "kacirilan": {}, "yaniltici": {"n": 0, "kural": 0, "ogrenen": 0}}
    for (sinif, _), rows in vektor.items():
        es = [r for r in rows if r["eslesen"] == "True"]
        sonuc["kacirilan"][sinif] = sonuc["kacirilan"].get(sinif, 0) + (0 if es else 1)
        if not es:
            continue
        r = es[0]
        x = np.array([float(r[a]) for a in OZELLIK_ADLARI])
        dm = float(r["dm"]) if r["dm"] else None
        c = Component(params={"dm": dm, "_x": x}, provenance=Provenance(r["ayristirici"], 0, 0, None), data=np.zeros(1))
        dogru = sinif if sinif in [i.name for i in imzalar] else UNKNOWN
        for ad, p in (("kural", kural), ("ogrenen", ogrenen)):
            d = p.score(c, imzalar)
            tahmin = max(d, key=d.get)
            sonuc[ad].setdefault(sinif, []).append(tahmin == dogru)
        if _dogal_sinif(r["ayristirici"]) != dogru:
            sonuc["yaniltici"]["n"] += 1
            for ad, p in (("kural", kural), ("ogrenen", ogrenen)):
                d = p.score(c, imzalar)
                sonuc["yaniltici"][ad] += int(max(d, key=d.get) == dogru)
    for ad in ("kural", "ogrenen"):
        sonuc[ad] = {k: {"n": len(v), "dogru": float(np.mean(v))} for k, v in sonuc[ad].items()}
    return sonuc


def rapor_yaz(m: dict, abl: dict | None, bh: dict | None, siniflar: list[str], bilgi: dict, yol: str,
              gecmis: list[str] | None = None) -> str:
    md = ["# İmza tarayıcı (yol haritası 6a) — sonuçlar", "",
          "Sentetik, `kucuk` ölçek (256 kanal, 1.024 ms), 8 s örnekler. Kod: `yapay_zeka/`, `cekirdek/ogrenme.py`, "
          "`moduller/rf/ozellikler.py`. Model: `moduller/rf/model/imza_tarayici_v2.json`. Puanlayıcı provenance'a bakmaz.", "",
          f"Seçilen model: **{bilgi['secilen']}** (doğrulama makro-F1: " +
          ", ".join(f"{k} {v:.3f}" for k, v in bilgi["dogrulama_makro_f1"].items()) +
          f"); eğitim {bilgi['n_egitim']}, doğrulama {bilgi['n_dogrulama']}, sınav {m['n_sinav']} örnek.", "",
          "## 1. Dağılım içi (sınav kümesi, hiç görülmedi)", "",
          "| Ölçüt | Değer | Önceden yazılı ölçüt |", "|---|---|---|",
          f"| Doğruluk | {m['dogruluk']:.3f} | |",
          f"| Makro-F1 | **{m['makro_f1']:.3f}** | ≥ 0.90 |",
          f"| ECE (sıcaklık öncesi) | {m['ece_once']:.3f} | |",
          f"| ECE (sıcaklık sonrası, T = {m['sicaklik']:.2f}) | **{m['ece_sonra']:.3f}** | ≤ 0.05 |",
          f"| Açık küme payıyla son karar doğruluğu | {m['dagilim_ici_son_dogruluk']:.3f} | |",
          f"| Dağılım içinde yanlışlıkla BİLİNMİYOR | {m['dagilim_ici_yanlis_bilinmiyor']:.3f} | |", "",
          "Karışıklık matrisi (satır = gerçek, sütun = tahmin):", "",
          "| | " + " | ".join(siniflar) + " |", "|---" * (len(siniflar) + 1) + "|"]
    for s, row in zip(siniflar, m["karisiklik"]):
        md.append(f"| {s} | " + " | ".join(str(v) for v in row) + " |")
    md += ["", "## 2. Açık küme (eğitimde hiç görülmeyen K2 türleri)", "",
           f"AUROC (dağılım içi sınav vs K2): Mahalanobis **{m['acik_auroc_mahalanobis']:.3f}** (ölçüt ≥ 0.85); "
           f"kıyas: 1 − en büyük olasılık {m['acik_auroc_msp']:.3f}.", "",
           "| Tür | n | AUROC Mahalanobis | AUROC MSP | BİLİNMİYOR denen | En çok atanan |", "|---|---|---|---|---|---|"]
    for t, o in m["acik_turler"].items():
        md.append(f"| {t} | {o['n']} | {o['auroc_mahalanobis']:.3f} | {o['auroc_msp']:.3f} | "
                  f"{o['bilinmiyor_orani']:.2f} | {o['en_cok_atanan']} |")
    if abl:
        tam = m["makro_f1"]
        md += ["", "## 3. Bakış açısı ablation'ı (sınav makro-F1)", "",
               f"Tüm özelliklerle: {tam:.3f}. \"Hariç\": o bakış açısı çıkarılınca; \"yalnız\": sadece o bakış açısıyla.", "",
               "| Bakış açısı | Hariç | Kayıp | Yalnız |", "|---|---|---|---|"]
        for g, o in sorted(abl.items(), key=lambda kv: kv[1]["haric"]):
            md.append(f"| {g} | {o['haric']:.3f} | {tam - o['haric']:+.3f} | {o['yalniz']:.3f} |")
    for baslik, bh in (bh or {}).items():
        md += ["", f"## 4. Boru hattında kural tabanlı puanlayıcıyla kıyas — {baslik}", "",
               "Gürültülü tek türlü vektörlerde RF ayrıştırıcılarının gerçekten çıkardığı, gerçek katkıyla en ilişkili bileşen. "
               "K2 türlerinde doğru cevap BİLİNMİYOR'dur.", "",
               "| Gerçek tür | Bileşen | Kural tabanlı doğru | Öğrenen doğru | Hiçbir bileşen yakalayamadı |",
               "|---|---|---|---|---|"]
        for s in list(bh["kacirilan"]):
            k, o = bh["kural"].get(s), bh["ogrenen"].get(s)
            md.append(f"| {s} | {k['n'] if k else 0} | {k['dogru']:.2f} | {o['dogru']:.2f} | {bh['kacirilan'][s]} |"
                      if k else f"| {s} | 0 | – | – | {bh['kacirilan'][s]} |")
        y = bh["yaniltici"]
        if y["n"]:
            md += ["", f"Provenance'ın yanılttığı bileşenler (ayrıştırıcının doğal türü ≠ gerçek tür, K2 dahil): {y['n']}; "
                   f"kural tabanlı doğru {y['kural']}, öğrenen doğru {y['ogrenen']}."]
    md += ["", "## 5. Yorum (v2, sınav boru hattı kümesi)", ""] + YORUM
    if gecmis:
        md += ["", "## Sürüm geçmişi", ""] + gecmis
    md += ["", "## Sınırlar", "",
           "- Yalnız sentetik; gerçek veride dağılım kayması beklenir.",
           "- Açık küme eşikleri (yüzdelik 95 / 99.9) keyfi; tek bir bilinmeyen ailesiyle (K2) sınandı.",
           "- Eğitim örnekleri saf katman + beyaz gürültü; ayrıştırıcı hatalarının (sızıntı, kısmi çıkarım) dağılımı eğitimde yok.",
           ""]
    with open(yol, "w", encoding="utf-8") as f:
        f.write("\n".join(md))
    return yol


if __name__ == "__main__":
    from yapay_zeka import boru_hatti
    from yapay_zeka.veri_kumesi import SINIFLAR, kume_oku
    veri = kume_oku(os.path.join("data", "yapay_zeka", "ornekler.csv"))
    paket, _ = egit(veri, SINIFLAR)
    os.makedirs(os.path.dirname(MODEL_YOLU), exist_ok=True)
    model_kaydet(MODEL_YOLU, paket)
    m = sinav_metrikleri(paket, veri)
    abl = ablation(veri, SINIFLAR) if "--ablationsuz" not in sys.argv else None
    bh = {}
    for baslik, ad in (("sınav kümesi (yeni tohumlar, tasarımda hiç görülmedi)", "boru_hatti_sinav.csv"),
                       ("geliştirme kümesi (v1 → v2 teşhisinde görüldü)", "boru_hatti.csv")):
        y = os.path.join("data", "yapay_zeka", ad)
        if os.path.isfile(y):
            bh[baslik] = boru_hatti_kiyasi(paket, boru_hatti.kume_oku(y))
    with open(os.path.join("data", "yapay_zeka", "metrikler.json"), "w", encoding="utf-8") as f:
        json.dump({"sinav": m, "ablation": abl, "boru_hatti": bh, "bilgi": paket["bilgi"]}, f, ensure_ascii=False, indent=1)
    print(rapor_yaz(m, abl, bh, SINIFLAR, paket["bilgi"], os.path.join("docs", "sonuclar", "imza_tarayici.md"), GECMIS))
