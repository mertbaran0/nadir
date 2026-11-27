"""FRB 121102 tarama raporu: her temizleme yöntemi için ters zaman kontrolünden eşik (saatte ≤ 1 yanlış alarm), o eşikte
katalog geri kazanımı, katalog S/N aralıklarına göre geri kazanım, DM uyumu, kaçırılan darbeler ve katalog dışı güçlü
adaylar (hipotez, bulgu değil) → docs/sonuclar/frb121102.md. Bağlı: gercek.katalog, gercek.kiyas, moduller.rf.okuyucu.
"""
from __future__ import annotations

import glob
import json
import os
import sys

if __package__ in (None, ""):
    sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import numpy as np

from gercek.katalog import katalog_oku
from gercek.kiyas import aday_oku, birlestir, egri, eslestir, esik_sec, gecerli
from gercek.tarama import DM_ARALIK
from moduller.rf.okuyucu import FilDosyasi

YONTEMLER = ("ham", "zdmf", "rf_korumali")
YORUM = [
    "- **Önceden yazılı ölçüt tutmadı** (saatte ≤ 1 yanlış alarmda geri kazanım ≥ %80): üç yöntemde de %2–5.",
    "- **Arama darbeleri buluyor:** S/N ≥ 6'da 133 darbenin 120–124'ü bir adayla eşleşiyor, DM farkı medyanda ≤ 0.3 pc/cm³. "
    "Sorun tespit değil, ayırma: aynı eşikte ~7 000–8 000 katalog dışı aday var.",
    "- **Ters zaman kontrolü geçerli:** ters verideki yanlış aday sayısı ileri yöndeki katalog dışı aday sayısıyla her eşikte "
    "neredeyse aynı; katalog dışı adayların büyük çoğunluğu istatistiksel olarak yanlış alarm. Gürültü Gauss değil (ağır kuyruk).",
    "- **Bizim temizleme zincirimiz (rf_korumali) gerçek veride ham veriden farksız**; ZDMF yüksek eşiklerde belirgin daha "
    "temiz (S/N ≥ 15'te katalog dışı 38'e karşı 145). Sentetikteki üstünlük (dispersiyonla korunan geniş bant temizleme) burada "
    "görülmedi; olası neden: sentetikte kalibre edilen eşikler bu verinin parazit/gürültü yapısına uymuyor — incelenmedi, hipotez.",
    "- Katalog yazarları bu ayırmayı derin öğrenmeli sınıflandırıcı (FETCH) + elle doğrulamayla yaptı. Bizde karşılığı bir aday "
    "sınıflandırıcısı; katalog görülmeden eğitilebilir (olumsuz: ters zaman adayları, olumlu: gerçek veriye eklenmiş sentetik darbeler).",
]
SAATTE_YANLIS = 1.0
ESIKLER = (6.0, 6.5, 7.0, 7.5, 8.0, 9.0, 10.0, 12.0, 15.0)
SNR_ARALIK = ((6, 7), (7, 8), (8, 10), (10, 20), (20, 1e9))
TARAMA = os.path.join("data", "gercek", "tarama")


def _sureler() -> dict:
    out = {}
    for y in glob.glob(os.path.join("data", "gercek", "acik", "**", "*.fil"), recursive=True):
        out[os.path.basename(y).split("_")[1]] = FilDosyasi(y).sure_s
    return out


F_UST, F_ALT_AKTIF = 1774.53125, 1124.53125  # en alt aktif kanal (alt 11 kanal yazarlarca sıfırlanmış)
W_MAX_S = 128 * 8 * 8.192e-05


def _suz(adaylar, sure_s: float, kurallar: bool):
    if not kurallar:
        return adaylar
    return [a for a in adaylar if gecerli(a, DM_ARALIK, W_MAX_S, sure_s, F_UST, F_ALT_AKTIF)]


def yontem_ozeti(yontem: str, katalog, sureler: dict, kurallar: bool = True) -> dict | None:
    ileri, ters = {}, {}
    for gun in sureler:
        a, b = (os.path.join(TARAMA, f"{gun}_{yontem}_{y}.csv") for y in ("ileri", "ters"))
        if not (os.path.isfile(a) and os.path.isfile(b)):
            return None
        ileri[gun] = _suz(birlestir(aday_oku(a)), sureler[gun], kurallar)
        ters[gun] = _suz(birlestir(aday_oku(b)), sureler[gun], kurallar)
    sure_saat = sum(sureler.values()) / 3600
    tum_ters = [x for v in ters.values() for x in v]
    esik = esik_sec(tum_ters, sure_saat, SAATTE_YANLIS)
    g_top = {e: {"bulunan": 0, "katalog_disi": 0} for e in ESIKLER + (esik,)}
    eslesen, disi = {}, []
    for gun in sureler:
        kat = [d for d in katalog if d.gun == gun]
        for e, r in egri(kat, ileri[gun], g_top).items():
            g_top[e]["bulunan"] += r["bulunan"]
            g_top[e]["katalog_disi"] += r["katalog_disi"]
        ust = [x for x in ileri[gun] if x.snr >= esik]
        es = eslestir(kat, ust)
        eslesen.update(es)
        kul = {id(v) for v in es.values()}
        disi += [(gun, x) for x in ust if id(x) not in kul]
    n = len(katalog)
    aralik = {}
    for lo, hi in SNR_ARALIK:
        k = [d for d in katalog if lo <= d.snr < hi]
        aralik[f"{lo}–{hi if hi < 1e8 else '∞'}"] = (sum(d.kimlik in eslesen for d in k), len(k))
    ddm = [eslesen[d.kimlik].dm - d.dm for d in katalog if d.kimlik in eslesen]
    return {
        "esik": esik, "ters_sayi_esikte": int(sum(x.snr >= esik for x in tum_ters)), "sure_saat": sure_saat,
        "ters_en_buyuk": max((x.snr for x in tum_ters), default=0.0),
        "egri": {str(e): {**v, "geri_kazanim": v["bulunan"] / n} for e, v in g_top.items()},
        "bulunan": len(eslesen), "geri_kazanim": len(eslesen) / n, "katalog_disi": len(disi),
        "aralik": aralik, "dm_fark_medyan": float(np.median(ddm)) if ddm else None,
        "dm_fark_mad": float(np.median(np.abs(np.array(ddm) - np.median(ddm)))) if ddm else None,
        "kacirilan": [(d.kimlik, d.gun, round(d.t_s, 3), d.dm, d.snr) for d in katalog if d.kimlik not in eslesen],
        "disi_guclu": [(g, round(x.t_s, 3), round(x.dm, 1), round(x.w_s * 1e3, 2), round(x.snr, 1))
                       for g, x in sorted(disi, key=lambda p: -p[1].snr)[:15]],
        "eslesen_kimlik": sorted(eslesen),
    }


def _disi_analizi(s: dict, dm_pencere=(560.0, 575.0)) -> list[str]:
    """Katalog dışı adaylar: en yakın katalog darbesine uzaklık ve DM kümelenmesinin düzgün dağılıma göre olasılığı."""
    from math import comb
    kat = katalog_oku()
    uz, dms = [], []
    for g, o in s["gunler"].items():
        T = np.array([d.t_s for d in kat if d.gun == g])
        for a in o["disi"]:
            uz.append(float(np.min(np.abs(T - a[0]))) if T.size else float("inf"))
            dms.append(a[1])
    if not dms:
        return []
    n, k = len(dms), sum(dm_pencere[0] <= d <= dm_pencere[1] for d in dms)
    q = (dm_pencere[1] - dm_pencere[0]) / (DM_ARALIK[1] - DM_ARALIK[0])
    p = sum(comb(n, i) * q ** i * (1 - q) ** (n - i) for i in range(k, n + 1))
    return ["", f"- En yakın katalog darbesine uzaklık: en az {min(uz):.1f} s (medyan {np.median(uz):.0f} s) — hiçbiri katalogdaki bir "
            "darbenin eşleşmeyen bileşeni değil.",
            f"- {n} adayın {k} tanesi DM {dm_pencere[0]:g}–{dm_pencere[1]:g} aralığında (FRB 121102'nin DM'i). DM sınıflandırıcıya "
            f"girmez ve eklenen darbelerin DM'i 455–645'te düzgündü; yanlış alarmların DM'i düzgün dağılsaydı en az {k} tanesinin bu "
            f"pencereye düşme olasılığı ≈ {p:.0e}. Bu adayların katalogun kaçırdığı zayıf darbeler olması güçlü bir **hipotezdir** "
            "(dinamik tayfla doğrulanmadı).",
            "- 57644'te 3286–3298 s arasındaki geniş (≥ 29 ms), DM'i dağınık 4–5 aday tek bir parazit olayına benziyor (hipotez)."]


def siniflandirici_bolumu(yol: str) -> list[str]:
    """sonuc.json varsa (gercek/siniflandirici.py) 6. bölüm; rakamlar doğrudan dosyadan."""
    if not os.path.isfile(yol):
        return []
    with open(yol, encoding="utf-8") as f:
        s = json.load(f)
    t = s["toplam"]
    md = ["", "## 6. Aday sınıflandırıcı (katalogsuz eğitim, gün gün çapraz)", "",
          "Bir günün **ters zaman** verisiyle eğitildi: olumsuz = ters taramanın adayları (kesinlikle darbe değil), olumlu = ters "
          "veriye eklenen sentetik dispers darbelerden aramada aday olanlar; iki sınıf da ters veriden (ileri/ters kısayolu "
          "yok). Öbür günde eşik o günün ters adaylarından seçildi (saatte ≤ 1 yanlış alarm), geri kazanım ileri adaylarda "
          "katalogla ölçüldü. Özellikler: DM eğrisi, alt bantlar, tayf, yerel gürültü, yalıtım, genişlik (S/N ve DM girmez). "
          "Kod: `gercek/kesit.py`, `gercek/aday_ozellik.py`, `gercek/egitim_kumesi.py`, `gercek/siniflandirici.py`.", "",
          "| Sınanan gün | Eğitim (olumlu / toplam) | Model | Eşik (olasılık) | Ters adaylar (eşiği aşan) | Bulunan / katalog | Katalog dışı |",
          "|---|---|---|---|---|---|---|"]
    for g, o in s["gunler"].items():
        e = o["egitim"]
        md.append(f"| {g} | {e['n_olumlu']} / {e['n']} | {e['secilen']} | {o['esik']:.4f} | {o['n_ters']} ({o['ters_esigi_asan']}) | "
                  f"{o['bulunan']} / {o['n_katalog']} | {o['katalog_disi']} |")
    md += ["", f"**Toplam: {t['bulunan']} / {t['n_katalog']} = %{100 * t['geri_kazanim']:.0f} geri kazanım, saatte ≤ 1 yanlış alarm** "
           f"(sınıflandırıcısız aynı koşulda %2–5). Önceden yazılı ölçüt (≥ %50 ve %5'ten belirgin yüksek) "
           f"{'TUTTU' if t['geri_kazanim'] >= 0.5 else 'TUTMADI'}.", "",
           "Yanlış alarm hızı – geri kazanım (tutulan günün ters adaylarının puan yüzdeliklerinde):", "",
           "| Gün | Ters yanlış alarm / saat | Bulunan / katalog | İleri aday sayısı |", "|---|---|---|---|"]
    for g, o in s["gunler"].items():
        for r in o["egri"]:
            md.append(f"| {g} | {r['ters_yanlis_saatte']:.1f} | {r['bulunan']} / {o['n_katalog']} | {r['aday']} |")
    beklenen = sum(1 for _ in s["gunler"]) and sum(o["ters_esigi_asan"] for o in s["gunler"].values())
    md += ["", f"Katalog dışı {t['katalog_disi']} aday var; ters kontrolde eşiği aşan (beklenen yanlış alarm ölçüsü) yalnız "
           f"{beklenen}. Fazlalık üç şeyden biri olabilir: katalogun kaçırdığı gerçek darbeler, ileri veride ters veride olmayan "
           "(zamanda asimetrik) parazit, ya da sınıflandırıcının ileri veride farklı davranması. **Hipotezdir, doğrulanmadı**; "
           "dinamik tayf incelemesi sıradaki adım.", "",
           "| Gün | t (s) | DM | W (ms) | S/N |", "|---|---|---|---|---|"]
    for g, o in s["gunler"].items():
        md += [f"| {g} | {a[0]} | {a[1]} | {a[2]} | {a[3]} |" for a in o["disi"]]
    md += _disi_analizi(s)
    md += ["", "Sınırlar: tek veri seti (iki gün); eklenen darbe dağılımı (genişlik, bant zarfı, S/N) genel önbilgiden "
           "seçildi ve sonucu etkiler; ters zaman kontrolü asimetrik paraziti yakalamaz."]
    return md


def rapor_yaz(ozet: dict, n_katalog: int, yol: str, kuralsiz: dict | None = None) -> str:
    md = ["# FRB 121102 — gerçek veride ilk sınav (8. dal)", "",
          "Veri: Arecibo PUPPI, MJD 57644 + 57645 (toplam ~3.2 sa), 64 kanal, 81.92 µs → 8× seyreltme (655 µs). Katalog: "
          f"Aggarwal ve ark. 2021, {n_katalog} darbe (ML sınıflandırıcı + elle doğrulama, S/N ≥ 6). Arama: DM 450–650, "
          "çok adaylı kutu süzgeci. Kod: `gercek/`. Ayrıntılı veri notu: `docs/veri/frb121102.md`.", "",
          "**Eşik katalogdan seçilmedi:** her yöntem için veri zamanda ters çevrilip aynı aramadan geçirildi (dispers darbe "
          "ters yönde toplanamaz; gürültü ve parazit istatistiği değişmez). Eşik = ters veride saatte ≤ 1 yanlış alarm.", "",
          "**Aday kuralları (önceden tanımlı, ileri ve ters veriye aynen uygulanır):** DM tepesi arama aralığının içinde "
          "(sınıra 2 pc/cm³'ten yakın değil), genişlik en geniş kutudan küçük, frekans süpürmesi dosyanın içinde bitiyor. Bu "
          "kurallar ters zaman kontrolündeki yanlış adayların izlerinden çıkarıldı; katalog kullanılmadı.", "",
          "## 1. Özet (kurallarla)", "",
          "| Yöntem | Eşik (ters kontrol) | Ters veride en yüksek S/N | Bulunan / 133 | Geri kazanım | Katalog dışı aday | DM farkı (medyan ± MAD) |",
          "|---|---|---|---|---|---|---|"]
    for y, o in ozet.items():
        if o is None:
            md.append(f"| {y} | – | – | – | – | – | tarama eksik |")
            continue
        dm = f"{o['dm_fark_medyan']:+.1f} ± {o['dm_fark_mad']:.1f}" if o["dm_fark_medyan"] is not None else "–"
        md.append(f"| {y} | {o['esik']:.1f} | {o['ters_en_buyuk']:.1f} | {o['bulunan']} | **{o['geri_kazanim']:.0%}** | "
                  f"{o['katalog_disi']} | {dm} |")
    if kuralsiz:
        md += ["", "Kurallar olmadan (karşılaştırma için):", "",
               "| Yöntem | Eşik | Ters en yüksek S/N | Bulunan / 133 | Katalog dışı |", "|---|---|---|---|---|"]
        for y, o in kuralsiz.items():
            if o:
                md.append(f"| {y} | {o['esik']:.1f} | {o['ters_en_buyuk']:.1f} | {o['bulunan']} | {o['katalog_disi']} |")
    hazir = {y: o for y, o in ozet.items() if o}
    if hazir:
        md += ["", "## 2. Katalog S/N aralığına göre (seçilen eşikte, bulunan / katalogdaki)", "",
               "| Katalog S/N | " + " | ".join(hazir) + " |", "|---" * (len(hazir) + 1) + "|"]
        for k in next(iter(hazir.values()))["aralik"]:
            md.append(f"| {k} | " + " | ".join(f"{o['aralik'][k][0]}/{o['aralik'][k][1]}" for o in hazir.values()) + " |")
        md += ["", "## 3. Eşiğe göre geri kazanım ve katalog dışı aday (eşik keyfi seçilseydi)", "",
               "| S/N eşiği | " + " | ".join(f"{y} (bulunan / dışı)" for y in hazir) + " |", "|---" * (len(hazir) + 1) + "|"]
        for e in ESIKLER:
            md.append(f"| {e:g} | " + " | ".join(f"{o['egri'][str(e)]['bulunan']} / {o['egri'][str(e)]['katalog_disi']}"
                                                  for o in hazir.values()) + " |")
        for y, o in hazir.items():
            md += ["", f"## 4. {y}: kaçırılan katalog darbeleri ({len(o['kacirilan'])})", "",
                   ", ".join(f"{k} (S/N {s:.1f})" for k, _, _, _, s in o["kacirilan"]) or "yok",
                   "", f"Katalog dışı en güçlü adaylar (**hipotez — doğrulanmadı**; yeni darbe, parazit ya da gürültü olabilir):", "",
                   "| Gün | t (s) | DM | W (ms) | S/N |", "|---|---|---|---|---|"]
            md += [f"| {g} | {t} | {dm} | {w} | {s} |" for g, t, dm, w, s in o["disi_guclu"]]
    md += ["", "## 5. Yorum", "", *YORUM]
    md += siniflandirici_bolumu(os.path.join("data", "gercek", "siniflandirici", "sonuc.json"))
    md += ["", "## Sınırlar", "",
           "- Katalog, bizim aramamızdan farklı bir hatla (Heimdall + FETCH + elle doğrulama) üretildi; kaçırılan bir darbe "
           "bizim hatamız olabileceği gibi, katalog dışı bir aday da onların kaçırdığı gerçek bir darbe olabilir.",
           "- Yalnız DM 450–650 tarandı (makalenin 1. araması); 8× seyreltme en dar (< 1 ms) darbelerin S/N'sini düşürür.",
           "- Ters zaman kontrolü zamanda tek yönlü (asimetrik) parazitlerin hızını tam yansıtmayabilir.", ""]
    with open(yol, "w", encoding="utf-8") as f:
        f.write("\n".join(md))
    return yol


if __name__ == "__main__":
    kat = katalog_oku()
    sureler = _sureler()
    ozet = {y: yontem_ozeti(y, kat, sureler, kurallar=True) for y in YONTEMLER}
    kuralsiz = {y: yontem_ozeti(y, kat, sureler, kurallar=False) for y in YONTEMLER}
    with open(os.path.join("data", "gercek", "ozet.json"), "w", encoding="utf-8") as f:
        json.dump({"kurallar": ozet, "kuralsiz": kuralsiz}, f, ensure_ascii=False, indent=1)
    print(rapor_yaz(ozet, len(kat), os.path.join("docs", "sonuclar", "frb121102.md"), kuralsiz))
