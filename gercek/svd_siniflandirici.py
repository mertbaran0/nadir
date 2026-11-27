"""SVD prizma + sınıflandırıcı karşılaştırması (12. dal, ön kayıt: docs/superpowers/specs/2026-11-10-svd-siniflandirici-design.md):
H3 (svd+sınıflandırıcı > zdmf+sınıflandırıcı) ve H4 (svd+sınıflandırıcı > svd yalnız S/N) — 133 katalog darbesinde
eşleştirilmiş McNemar (tek yönlü, p < 0.05). Katalog dışı adaylar ve 10. daldaki parazit benzeri adaylarla kesişim yalnız
raporlanır (hipotez). Bağlı: gercek.geri_bulma (McNemar), gercek.rapor (yontem_ozeti), gercek.katalog.
"""
from __future__ import annotations

import json
import os
import sys

if __package__ in (None, ""):
    sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import numpy as np

from gercek.geri_bulma import mcnemar_tek_yonlu

KOK = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
# 10. dal görsel incelemesinde parazit benzeri (docs/sonuclar/frb121102_inceleme.md): (gün, t)
PARAZIT_BENZERI = [("57644", 3286.18), ("57644", 3286.92), ("57644", 3287.40), ("57644", 3297.00), ("57644", 3298.34),
                   ("57644", 3486.33), ("57644", 5803.40), ("57644", 5838.83), ("57645", 3990.70)]
ALFA = 0.05


def _eslesen(sonuc: dict) -> set:
    return {k for o in sonuc["gunler"].values() for k in o["eslesen"]}


def karsilastir(katalog, svd_sonuc: dict, zdmf_sonuc: dict, svd_snr_kimlik: set) -> dict:
    kim = [d.kimlik for d in katalog]
    a_svd, a_z = _eslesen(svd_sonuc), _eslesen(zdmf_sonuc)
    v = lambda s: np.array([k in s for k in kim])
    disi = [(g, *a) for g, o in svd_sonuc["gunler"].items() for a in o["disi"]]
    parazit = [p for p in PARAZIT_BENZERI if any(g == p[0] and abs(a[0] - p[1]) < 0.1 for g, *a in disi)]
    pencere = sum(560 <= a[2] <= 575 for a in disi)
    h3 = mcnemar_tek_yonlu(v(a_z), v(a_svd))
    h4 = mcnemar_tek_yonlu(v(svd_snr_kimlik), v(a_svd))
    return {"svd_sinif": len(a_svd), "zdmf_sinif": len(a_z), "svd_snr": len(svd_snr_kimlik), "n": len(kim),
            "H3_p": h3, "H3": "KABUL" if h3 < ALFA else "RED", "H4_p": h4, "H4": "KABUL" if h4 < ALFA else "RED",
            "yalniz_svd": sorted(a_svd - a_z), "yalniz_zdmf": sorted(a_z - a_svd),
            "katalog_disi": svd_sonuc["toplam"]["katalog_disi"], "disi": disi, "parazit_tekrar": parazit,
            "disi_dm_pencere": pencere,
            "gunler": {g: {k: o[k] for k in ("esik", "n_ters", "n_ileri", "ters_esigi_asan", "bulunan", "n_katalog",
                                             "katalog_disi")} | {"model": o["egitim"]["secilen"]}
                       for g, o in svd_sonuc["gunler"].items()}}


def rapor_yaz(s: dict) -> str:
    md = ["# SVD prizma + aday sınıflandırıcı (12. dal)", "",
          "Ön kayıt (sonuçlardan önce commit edildi): `docs/superpowers/specs/2026-11-10-svd-siniflandirici-design.md`. "
          "Sınıflandırıcı hattı 8.–10. daldakiyle aynı (katalogsuz eğitim, gün gün çapraz, eşik tutulan günün ters adaylarından "
          "saatte ≤ 1 yanlış alarm); yalnız temizleme ZDMF yerine SVD prizma. Kod: `gercek/svd_siniflandirici.py`.", "",
          "| Sistem | Bulunan / 133 |", "|---|---|",
          f"| zdmf + sınıflandırıcı (10. dal) | {s['zdmf_sinif']} |",
          f"| svd_prizma, yalnız S/N eşiği (11. dal) | {s['svd_snr']} |",
          f"| **svd_prizma + sınıflandırıcı** | **{s['svd_sinif']}** |", "",
          f"**H3** (svd+sınıflandırıcı > zdmf+sınıflandırıcı; McNemar tek yönlü, p < {ALFA}): p = {s['H3_p']:.2e} → **{s['H3']}**.",
          f"**H4** (svd+sınıflandırıcı > svd yalnız S/N): p = {s['H4_p']:.2e} → **{s['H4']}**.", "",
          f"Yalnız svd+sınıflandırıcının bulduğu: {len(s['yalniz_svd'])}; yalnız zdmf+sınıflandırıcının bulduğu: "
          f"{len(s['yalniz_zdmf'])}.", "",
          "| Sınanan gün | Model | Eşik (olasılık) | Ters adaylar (eşiği aşan) | İleri aday | Bulunan / katalog | Katalog dışı |",
          "|---|---|---|---|---|---|---|"]
    for g, o in s["gunler"].items():
        md.append(f"| {g} | {o['model']} | {o['esik']:.4f} | {o['n_ters']} ({o['ters_esigi_asan']}) | {o['n_ileri']} | "
                  f"{o['bulunan']} / {o['n_katalog']} | {o['katalog_disi']} |")
    md += ["", f"Katalog dışı {s['katalog_disi']} aday (**hipotez — doğrulanmadı**); {s['disi_dm_pencere']} tanesi DM "
           f"560–575'te. 10. dalda parazit benzeri işaretlenen 9 adaydan yeniden görünen: {len(s['parazit_tekrar'])}.", "",
           "| Gün | t (s) | DM | W (ms) | S/N |", "|---|---|---|---|---|"]
    md += [f"| {g} | {t} | {dm} | {w} | {snr} |" for g, t, dm, w, snr in s["disi"]]
    md += ["", "Not: kesit 5 s, tarama parçası ~10 s; SVD'nin kip sayısı pencere uzunluğuna bağlı (ön kayıtta yazılı fark).",
           "", "Yorum (sonuçlar görüldükten sonra): `docs/sonuclar/svd_siniflandirici_yorum.md`.", ""]
    yol = os.path.join(KOK, "docs", "sonuclar", "svd_siniflandirici.md")
    with open(yol, "w", encoding="utf-8") as f:
        f.write("\n".join(md))
    return yol


if __name__ == "__main__":
    from gercek.katalog import katalog_oku
    from gercek.rapor import yontem_ozeti
    from gercek.zemin_yarisi import _sureler_yollar
    oku = lambda k: json.load(open(os.path.join(KOK, "data", "gercek", k, "sonuc.json"), encoding="utf-8"))
    kat = katalog_oku()
    sureler, _ = _sureler_yollar()
    s = karsilastir(kat, oku("siniflandirici_svd_prizma"), oku("siniflandirici"),
                    set(yontem_ozeti("svd_prizma", kat, sureler)["eslesen_kimlik"]))
    with open(os.path.join(KOK, "data", "gercek", "siniflandirici_svd_prizma", "karsilastirma.json"), "w",
              encoding="utf-8") as f:
        json.dump(s, f, ensure_ascii=False, indent=1)
    print(rapor_yaz(s))
