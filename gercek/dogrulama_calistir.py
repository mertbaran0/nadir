"""Doğrulama testlerini üç gruba uygular ve rapor yazar → docs/sonuclar/frb121102_dogrulama.md.
Gruplar (gün gün çapraz sınıflandırıcıyla, frb121102.md §6 ile aynı): katalog (kabul edilen + katalogla eşleşen = gerçek
darbe), ters (ters adaylar = kesin yanlış: sınıflandırıcıyı en çok yanıltan 40 + S/N 6.5–10 arası rastgele 40, gün başına),
katalog dışı (kabul edilen, katalogda yok = incelenen). "Tutarlı" ölçütü SONUÇLARDAN ÖNCE sabitlendi (TUTARLI_*).
Bağlı: gercek.dogrulama, gercek.siniflandirici, gercek.egitim_kumesi, gercek.kiyas.
"""
from __future__ import annotations

import glob
import json
import os
import sys

if __package__ in (None, ""):
    sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import numpy as np

from gercek.dogrulama import altbant_tutarlilik, ampirik_p, tam_cozunurluk
from gercek.egitim_kumesi import kume_oku
from gercek.katalog import katalog_oku
from gercek.kiyas import Aday, eslestir
from gercek.siniflandirici import egit, puan_esigi, puanla
from moduller.rf.okuyucu import FilDosyasi

TUTARLI_SNR = 6.5
TUTARLI_DDM = 5.0
TUTARLI_ALTBANT = 1
DM_PENCERE = (560.0, 575.0)
CIKTI = os.path.join("data", "gercek", "dogrulama")
YONTEM = "zdmf"            # 13. dal: komut satırından svd_prizma
KLASOR = "siniflandirici"  # 13. dal: siniflandirici_svd_prizma


def _dosyalar() -> dict:
    return {os.path.basename(y).split("_")[1]: y
            for y in glob.glob(os.path.join("data", "gercek", "acik", "**", "*.fil"), recursive=True)}


def _is(a):
    yol, grup, gun, t, dm, w, snr, yon = a[:8]
    yontem = a[8] if len(a) > 8 else "zdmf"
    d = FilDosyasi(yol)
    r = tam_cozunurluk(d, t, dm, yon=yon, yontem=yontem)
    ab = altbant_tutarlilik(d, r["t_s"], r["dm"], r["w_s"], yon=yon, yontem=yontem)
    tutarli = r["snr"] >= TUTARLI_SNR and abs(r["dm"] - dm) <= TUTARLI_DDM and ab["anlamli"] >= TUTARLI_ALTBANT
    return {"grup": grup, "yontem": yontem, "gun": gun, "t_s": t, "dm": dm, "w_ms": w * 1e3, "snr": snr, "snr_tam": r["snr"],
            "dm_tam": r["dm"], "w_tam_ms": r["w_s"] * 1e3, **ab, "tutarli": bool(tutarli)}


def gruplar(klasor: str = KLASOR, yontem: str = YONTEM) -> tuple[list, dict]:
    rows = kume_oku(os.path.join("data", "gercek", klasor, "kume.csv"))
    kat = katalog_oku()
    isler, bos = [], {}
    rng = np.random.default_rng(0)
    for g, yol in sorted(_dosyalar().items()):
        sure = FilDosyasi(yol).sure_s
        olcek, m, T, _ = egit([r for r in rows if r["gun"] != g])
        ters = [r for r in rows if r["gun"] == g and r["kaynak"] == "ters_aday"]
        ileri = [r for r in rows if r["gun"] == g and r["kaynak"] == "ileri_aday"]
        p_t, p_i = puanla((olcek, m, T), ters), puanla((olcek, m, T), ileri)
        esik = puan_esigi(p_t, sure / 3600)
        kabul = [r for r, p in zip(ileri, p_i) if p >= esik]
        ad = [Aday(float(r["t_s"]), float(r["dm"]), float(r["w_s"]), float(r["snr"])) for r in kabul]
        es = eslestir([d for d in kat if d.gun == g], ad)
        es_id = {id(v) for v in es.values()}
        for a in ad:
            isler.append((yol, "katalog" if id(a) in es_id else "katalog_disi", g, a.t_s, a.dm, a.w_s, a.snr, "ileri",
                          yontem))
        zor = list(np.argsort(-p_t)[:40])
        orta = [i for i in range(len(ters)) if 6.5 <= float(ters[i]["snr"]) <= 10 and i not in zor]
        for i in zor + list(rng.choice(orta, size=min(40, len(orta)), replace=False)):
            r = ters[int(i)]
            isler.append((yol, "ters", g, float(r["t_s"]), float(r["dm"]), float(r["w_s"]), float(r["snr"]), "ters",
                          yontem))
        # ampirik boş dağılım: tutulan günün en yüksek puanlı %10 ters adayının DM'leri
        bos[g] = [float(ters[i]["dm"]) for i in np.argsort(-p_t)[: max(len(ters) // 10, 1)]]
    return isler, bos


def ozet(sonuc: list[dict]) -> dict:
    out = {}
    for g in ("katalog", "ters", "katalog_disi"):
        s = [x for x in sonuc if x["grup"] == g]
        if not s:
            continue
        out[g] = {"n": len(s), "tutarli": float(np.mean([x["tutarli"] for x in s])),
                  "snr_tam_medyan": float(np.median([x["snr_tam"] for x in s])),
                  "ddm_medyan": float(np.median([abs(x["dm_tam"] - x["dm"]) for x in s])),
                  "altbant_en_az_1": float(np.mean([x["anlamli"] >= 1 for x in s])),
                  "altbant_en_az_2": float(np.mean([x["anlamli"] >= 2 for x in s]))}
    return out


def rapor(sonuc: list[dict], bos: dict, yol: str) -> str:
    YONTEM_RAPOR = sonuc[0].get("yontem", "zdmf") if sonuc else "zdmf"
    o = ozet(sonuc)
    disi = [x for x in sonuc if x["grup"] == "katalog_disi"]
    tum_bos = [d for v in bos.values() for d in v]
    p, beklenen = ampirik_p([x["dm"] for x in disi], tum_bos, DM_PENCERE)
    q = float(np.mean([(DM_PENCERE[0] <= d <= DM_PENCERE[1]) for d in tum_bos]))
    k = sum(DM_PENCERE[0] <= x["dm"] <= DM_PENCERE[1] for x in disi)
    md = ["# FRB 121102 — katalog dışı adayların doğrulaması"
          + ("" if YONTEM_RAPOR == "zdmf" else f" ({YONTEM_RAPOR} + sınıflandırıcı, 13. dal)"), "",
          "Sınıflandırıcıdan bağımsız testler, ham 81.92 µs veride (seyreltme yok). Kod: `gercek/dogrulama.py`, "
          "`gercek/dogrulama_calistir.py`. Testlerin gücü, cevabı bilinen iki kontrol grubunda ölçüldü: **katalog** "
          "(sınıflandırıcının kabul ettiği ve katalogla eşleşen = gerçek darbe) ve **ters** (ters zaman adayları = kesin "
          "yanlış; sınıflandırıcıyı en çok yanıltanlar + S/N 6.5–10 arası rastgele).", "",
          f"**\"Tutarlı\" ölçütü (sonuçlardan önce sabitlendi):** tam çözünürlükte S/N ≥ {TUTARLI_SNR}, |ΔDM| ≤ {TUTARLI_DDM} "
          f"pc/cm³, en az {TUTARLI_ALTBANT} alt bantta (4 parça) S/N ≥ 5.", "",
          "## 1. Testlerin gücü (kontrol grupları) ve katalog dışı adaylar", "",
          "| Grup | n | Tutarlı | Tam çöz. S/N (medyan) | \\|ΔDM\\| medyan | ≥ 1 alt bant | ≥ 2 alt bant |", "|---|---|---|---|---|---|---|"]
    ad = {"katalog": "katalog (gerçek darbe)", "ters": "ters (kesin yanlış)", "katalog_disi": "**katalog dışı**"}
    for g, v in o.items():
        md.append(f"| {ad[g]} | {v['n']} | {v['tutarli']:.0%} | {v['snr_tam_medyan']:.1f} | {v['ddm_medyan']:.1f} | "
                  f"{v['altbant_en_az_1']:.0%} | {v['altbant_en_az_2']:.0%} |")
    md += ["", "## 2. DM kümelenmesi — ampirik boş dağılım", "",
           f"Yanlış adayların DM dağılımı varsayılmadı, ölçüldü: tutulan günün en yüksek puanlı %10 ters adayının "
           f"({len(tum_bos)} aday) DM'lerinin {q:.1%}'i {DM_PENCERE[0]:g}–{DM_PENCERE[1]:g} penceresinde. Katalog dışı "
           f"{len(disi)} adaydan {k} tanesi pencerede; yanlış olsalardı beklenen {beklenen:.1f}; P(≥ {k}) ≈ {p:.0e}. "
           f"Fazlalık (≈ {k - beklenen:.0f}) gerçek darbe sayısının kaba bir tahminidir.", "",
           "## 3. Aday bazında", "",
           "| Gün | t (s) | DM | S/N | Tam çöz. S/N | DM (tam) | Alt bant S/N | Anlamlı | Tutarlı |", "|---|---|---|---|---|---|---|---|---|"]
    for x in sorted(disi, key=lambda x: (x["gun"], x["t_s"])):
        md.append(f"| {x['gun']} | {x['t_s']:.2f} | {x['dm']:.1f} | {x['snr']:.1f} | {x['snr_tam']:.1f} | {x['dm_tam']:.1f} | "
                  f"{', '.join(f'{v:.1f}' for v in x['altbant_snr'])} | {x['anlamli']} | {'evet' if x['tutarli'] else 'hayır'} |")
    md += ["", "## 4. Keşifsel: S/N eşleştirilmiş karşılaştırma ve karışım tahmini", "",
           "**Önceden sabitlenmedi** (sonuçlar görüldükten sonra yapıldı): katalog grubu daha parlak olduğundan S/N ≤ 10 "
           "alt kümeleri karşılaştırıldı. Katalog dışı grup gerçek (oran a) ve yanlış (oran b) adayların karışımıysa, "
           "gözlenen oran c için gerçek kesri f = (c − b) / (a − b).", "",
           "| Ölçü (S/N ≤ 10) | katalog (a) | ters (b) | katalog dışı (c) | f = (c−b)/(a−b) |", "|---|---|---|---|---|"]
    alt = {g: [x for x in sonuc if x["grup"] == g and x["snr"] <= 10] for g in ("katalog", "ters", "katalog_disi")}
    for ad_, fn in (("tutarlı", lambda x: x["tutarli"]), ("≥ 2 alt bant", lambda x: x["anlamli"] >= 2)):
        a, b, c = (float(np.mean([fn(x) for x in alt[g]])) if alt[g] else float("nan") for g in ("katalog", "ters", "katalog_disi"))
        f = (c - b) / (a - b) if a > b else float("nan")
        md.append(f"| {ad_} | {a:.2f} (n={len(alt['katalog'])}) | {b:.2f} (n={len(alt['ters'])}) | "
                  f"{c:.2f} (n={len(alt['katalog_disi'])}) | {f:.2f} → ≈ {f * len(alt['katalog_disi']):.0f} gerçek |")
    if YONTEM_RAPOR != "zdmf":  # 13. dal: elle yazılmış (9. dala özgü) yorum yerine ayrı yorum dosyası
        md += ["", "## Yorum", "", "Sonuçlar görüldükten sonra yazıldı: `docs/sonuclar/svd_dogrulama_yorum.md`.", ""]
        with open(yol, "w", encoding="utf-8") as f:
            f.write("\n".join(md))
        return yol
    md += ["", "## Yorum ve sınırlar", "",
           f"- **Önceden sabitlenen \"tutarlı\" ölçütünün gücü düşük:** geçen oranı kesin yanlışlarda %{100 * o['ters']['tutarli']:.0f}, "
           f"gerçek darbelerde %{100 * o['katalog']['tutarli']:.0f}. Bu yüzden tek tek adaylar bu testlerle **doğrulanamaz**.",
           f"- **Toplu kanıt güçlü:** ampirik boş dağılımla DM kümelenmesi P ≈ {p:.0e}; fazlalık ≈ {k - beklenen:.0f} aday. "
           "Keşifsel karışım tahmini (yukarıda) de zayıf adayların kabaca yarısının gerçek olduğuyla uyumlu.",
           "- Makale için doğru ifade: \"yayımlanmış katalogda olmayan ~10 aday; DM dağılımları gerçek darbe nüfusuyla uyumlu "
           "(P ≈ 1e-9), tek tek doğrulanmadı\".",
           "- Bir aday \"tutarlı\" ise, testlerin gerçek darbelerde ve kesin yanlışlarda verdiği oranlar o adayın gerçek darbe "
           "olma olasılığını yükseltir ama kanıtlamaz; sonuç hâlâ **aday**dır. Bağımsız bir araçla (Heimdall/PRESTO) yeniden "
           "arama ve katalog yazarlarının görüşü gerekir.",
           "- Testler ve sınıflandırıcı aynı veriyi kullanır; tam bağımsız değildir (ama farklı çözünürlük ve farklı istatistik).",
           "- Bilinen ayrıntı: taramadaki `aday_ara`, dedisperse serinin eksik kanallı kuyruğunu σ hesabına katar (S/N hafif "
           "şişik; ileri ve ters adaylar aynı biçimde etkilenir). Doğrulama testlerinde bu bölge dışarıda.", ""]
    with open(yol, "w", encoding="utf-8") as f:
        f.write("\n".join(md))
    return yol


if __name__ == "__main__":
    yontem = sys.argv[1] if len(sys.argv) > 1 else "zdmf"
    if yontem != "zdmf":
        CIKTI = os.path.join("data", "gercek", f"dogrulama_{yontem}")
    isler, bos = gruplar("siniflandirici" if yontem == "zdmf" else f"siniflandirici_{yontem}", yontem)
    os.makedirs(CIKTI, exist_ok=True)
    from concurrent.futures import ProcessPoolExecutor
    with ProcessPoolExecutor(max((os.cpu_count() or 4) - 2, 1)) as ex:
        sonuc = list(ex.map(_is, isler, chunksize=2))
    with open(os.path.join(CIKTI, "sonuc.json"), "w", encoding="utf-8") as f:
        json.dump({"sonuc": sonuc, "bos": bos, "ozet": ozet(sonuc)}, f, ensure_ascii=False, indent=1)
    print(json.dumps(ozet(sonuc), ensure_ascii=False, indent=1))
    print(rapor(sonuc, bos, os.path.join("docs", "sonuclar", "frb121102_dogrulama.md" if yontem == "zdmf"
                                         else "svd_dogrulama.md")))
