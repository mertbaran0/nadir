"""Zemin yarışı orkestrasyonu (11. dal): (1) her yeni yöntem için tarama (ileri + ters, iki gün; kaldığı yerden),
(2) ekleme sınavı (tüm yöntemler, aynı eklemeler), (3) rapor → docs/sonuclar/zemin_yarisi.md. Her adımda nöbet dosyasını
(data/gercek/yaris/DURUM.md) günceller ki saatlik nöbet görevi çalışan işi devralmaya kalkmasın. Ölçüt tasarımda önceden
yazılı: docs/superpowers/specs/2026-11-09-zemin-yarisi-design.md. Bağlı: gercek.tarama, gercek.ekleme_sinavi, gercek.rapor.
"""
from __future__ import annotations

import datetime
import glob
import json
import os
import re
import subprocess
import sys

if __package__ in (None, ""):
    sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import numpy as np

KOK = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
YENI = ("medyan_zemin", "komsu_fark", "svd_prizma", "hizli_avci", "kalbur", "etiketle")
KIYAS = ("ham", "zdmf", "rf_korumali")
DURUM = os.path.join(KOK, "data", "gercek", "yaris", "DURUM.md")
YARIS = os.path.join(KOK, "data", "gercek", "yaris")


def nabiz(not_: str | None = None) -> None:
    if not os.path.isfile(DURUM):
        return
    with open(DURUM, encoding="utf-8") as f:
        s = f.read()
    simdi = datetime.datetime.now().astimezone().strftime("%Y-%m-%d %H:%M %z")
    s = re.sub(r"^SON_GUNCELLEME:.*$", f"SON_GUNCELLEME: {simdi}", s, flags=re.M)
    if not_:
        s = s.rstrip() + f"\n- {simdi} yarış betiği: {not_}\n"
    with open(DURUM, "w", encoding="utf-8") as f:
        f.write(s)


def _sureler_yollar():
    from moduller.rf.okuyucu import FilDosyasi
    yollar = {os.path.basename(y).split("_")[1]: y
              for y in glob.glob(os.path.join(KOK, "data", "gercek", "acik", "**", "*.fil"), recursive=True)}
    return {g: FilDosyasi(y).sure_s for g, y in yollar.items()}, yollar


def taramalar() -> None:
    for y in YENI:
        for d in ("ileri", "ters"):
            nabiz(f"tarama başlıyor: {y} {d}")
            r = subprocess.run([sys.executable, "gercek/tarama.py", y, d], cwd=KOK)
            if r.returncode != 0:
                raise RuntimeError(f"tarama başarısız: {y} {d}")


def ekleme() -> None:
    from gercek.ekleme_sinavi import ekleme_listesi, sinav
    nabiz("ekleme sınavı başlıyor")
    sureler, yollar = _sureler_yollar()
    sinav(yollar, ekleme_listesi(sureler), list(KIYAS + YENI), os.path.join(YARIS, "ekleme.csv"),
          isci=max((os.cpu_count() or 4) - 2, 1))


def rapor() -> str:
    from gercek.ekleme_sinavi import sonuc_oku
    from gercek.katalog import katalog_oku
    from gercek.rapor import yontem_ozeti
    nabiz("rapor yazılıyor")
    sureler, _ = _sureler_yollar()
    kat = katalog_oku()
    eks = sonuc_oku(os.path.join(YARIS, "ekleme.csv"))
    satir, ozet = [], {}
    for y in KIYAS + YENI:
        o = yontem_ozeti(y, kat, sureler, kurallar=True)
        if o is None:
            continue
        dus, yuk = eks.get(("dusuk", y), []), eks.get(("yuksek", y), [])
        ozet[y] = {"esik": o["esik"], "bulunan": o["bulunan"], "katalog_disi": o["katalog_disi"],
                   "bulunan_6": o["egri"]["6.0"]["bulunan"], "disi_6": o["egri"]["6.0"]["katalog_disi"],
                   "ters_en_buyuk": o["ters_en_buyuk"],
                   "dusuk_dm_medyan": float(np.median(dus)) if dus else float("nan"),
                   "yuksek_dm_medyan": float(np.median(yuk)) if yuk else float("nan")}
    z = ozet.get("zdmf")
    for y, o in ozet.items():
        if z is None or y == "zdmf":
            karar = "kıyas" if y == "zdmf" else "–"
        else:
            k1 = o["bulunan"] > z["bulunan"] or (o["bulunan"] == z["bulunan"] and o["katalog_disi"] < z["katalog_disi"])
            k2 = o["dusuk_dm_medyan"] > z["dusuk_dm_medyan"]
            karar = "**KAZANDI**" if (k1 and k2) else f"ölçüt 1: {'✓' if k1 else '✗'}, ölçüt 2: {'✓' if k2 else '✗'}"
        o["karar"] = karar
        satir.append(f"| {y} | {o['esik']:.1f} | {o['ters_en_buyuk']:.1f} | {o['bulunan']} | {o['katalog_disi']} | "
                     f"{o['bulunan_6']} | {o['disi_6']} | {o['dusuk_dm_medyan']:.1f} | {o['yuksek_dm_medyan']:.1f} | {karar} |")
    with open(os.path.join(YARIS, "ozet.json"), "w", encoding="utf-8") as f:
        json.dump(ozet, f, ensure_ascii=False, indent=1)
    md = ["# Zemin yarışı (11. dal) — gerçek veride ortak zemini ayırma", "",
          "Beyin fırtınası 1'in fikirleri (kullanıcı) → yöntemler: `moduller/rf/zemin.py`. Tasarım ve önceden yazılı ölçüt: "
          "`docs/superpowers/specs/2026-11-09-zemin-yarisi-design.md`. Veri: FRB 121102 (Arecibo, 2 gün). Kod: "
          "`gercek/zemin_yarisi.py`, `gercek/ekleme_sinavi.py`.", "",
          "**Ölçüt:** bir yöntem ancak (1) ters zaman kontrolünden seçilen eşikte (saatte ≤ 1 yanlış alarm, aday kurallarıyla) "
          "ZDMF'den fazla katalog darbesi bulursa (eşitse daha az katalog dışı adayla) VE (2) gerçek veriye eklenen düşük DM'li "
          "(20–100, S/N 15) darbelerde ekleme konumundaki S/N medyanı ZDMF'ninkinden büyükse kazanır.", "",
          "| Yöntem | Eşik (ters) | Ters en yüksek S/N | Bulunan / 133 (eşikte) | Katalog dışı (eşikte) | Bulunan (S/N ≥ 6) | "
          "Katalog dışı (S/N ≥ 6) | Düşük DM ekleme S/N medyanı | Yüksek DM ekleme S/N medyanı | Karar |",
          "|---|---|---|---|---|---|---|---|---|---|", *satir, "",
          "Not: \"Bulunan (eşikte)\" sınıflandırıcısız, yalnız S/N eşiğiyle; sınıflandırıcı (rapor `frb121102.md` §6) ZDMF "
          "üzerinde eğitildi. Kazanan bir yöntem çıkarsa sınıflandırıcı onun adaylarıyla yeniden eğitilip sınanmalı (ayrı adım).", "",
          "Yorum (sonuçlar görüldükten sonra yazıldı): `docs/sonuclar/zemin_yarisi_yorum.md`.", ""]
    yol = os.path.join(KOK, "docs", "sonuclar", "zemin_yarisi.md")
    with open(yol, "w", encoding="utf-8") as f:
        f.write("\n".join(md))
    return yol


if __name__ == "__main__":
    adim = sys.argv[1] if len(sys.argv) > 1 else "hepsi"
    if adim in ("hepsi", "tarama"):
        taramalar()
    if adim in ("hepsi", "ekleme"):
        ekleme()
    if adim in ("hepsi", "rapor"):
        print(rapor())
    nabiz("yarış betiği bitti (rapor: docs/sonuclar/zemin_yarisi.md) — sıradaki: DURUM maddesi 4 (yorum)")
