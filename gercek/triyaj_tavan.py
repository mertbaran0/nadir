"""Triyaj yöneticisi — tavan ölçümü (ön kayıt: docs/superpowers/specs/2026-11-10-triyaj-tavan-design.md; beyin fırtınası 4):
yanlış alarm bütçesini zaman parçalarının riskine (yeşil/sarı/kırmızı) göre dağıtan bir "kâhin", tek küresel eşiğe göre en
fazla kaç katalog darbesi daha bulur? Risk B ∪ C dünyalarından, eşikler katalogla seçilir → üst sınır. Kazanç < 5 ise
triyaj yöneticisi kurulmaz. Bağlı: gercek.dunya_analiz (maske, roller), gercek.siniflandirici, gercek.kiyas.
"""
from __future__ import annotations

import json
import os
import sys

if __package__ in (None, ""):
    sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import numpy as np

from gercek.dunya_analiz import A_YON, B_YON, C_YON, MASKE_SNR, _aday, araliklar, icinde, maskeli_sure
from gercek.kiyas import eslestir
from gercek.siniflandirici import egit, puanla

BLOK_S = 8.0
KIRMIZI, SARI = 0.05, 0.15
KAZANC_SINIRI = 5


def siniflar(risk: np.ndarray) -> np.ndarray:
    """0 = yeşil, 1 = sarı, 2 = kırmızı: en riskli %5 kırmızı, sonraki %15 sarı (eşitlikte parça sırası)."""
    n = risk.size
    nk = int(np.ceil(KIRMIZI * n))
    ns = int(np.ceil((KIRMIZI + SARI) * n))
    sira = np.argsort(-risk, kind="stable")
    s = np.zeros(n, dtype=int)
    s[sira[:ns]] = 1
    s[sira[:nk]] = 2
    return s


def _bulunan(arka_azalan: np.ndarray, gercek: np.ndarray, m: int) -> int:
    """Sınıfta m arka plan aşımına izin veren eşikte bulunan gerçek sayısı."""
    if m >= arka_azalan.size:
        return int(gercek.size)
    return int(np.sum(gercek >= np.nextafter(arka_azalan[m], np.inf)))


def en_iyi_dagitim(arka: list[np.ndarray], gercek: list[np.ndarray], izin: int) -> int:
    """Sınıf başına izinli aşım sayıları toplamı ≤ izin olacak biçimde bulunan gerçek sayısının en büyüğü."""
    az = [np.sort(np.asarray(a, float))[::-1] for a in arka]
    f = [[_bulunan(az[c], np.asarray(gercek[c], float), m) for m in range(izin + 1)] for c in range(len(arka))]
    en = np.array(f[0])                       # en[m]: ilk sınıflarda toplam m aşımla en iyi (f azalmayan)
    for c in range(1, len(arka)):
        en = np.array([max(en[j] + f[c][m - j] for j in range(m + 1)) for m in range(izin + 1)])
    return int(en[izin])


def triyaj_tavani(dunya: list[dict], eski: list[dict], katalog, sureler: dict) -> dict:
    gunler = sorted(sureler)
    maske = {g: araliklar([float(r["t_s"]) for r in eski if r["gun"] == g and r["kaynak"] == "ileri_aday"
                           and float(r["snr"]) >= MASKE_SNR], sureler[g]) for g in gunler}
    saat = {g: maskeli_sure(sureler[g], maske[g]) / 3600 for g in gunler}
    dz = [r for r in dunya if r["kaynak"] == "dunya_aday" and not icinde(float(r["t_s"]), maske[r["gun"]])]
    out = {"gunler": {}, "taban": 0, "kahin": 0}
    for g in gunler:
        x = [h for h in gunler if h != g]
        model = egit([r for r in dunya if r["gun"] in x and r["kaynak"] == "ekleme"] +
                     [r for r in dz if r["gun"] in x and r["yon"] in A_YON])[:3]
        bc = [r for r in dz if r["gun"] == g and r["yon"] in B_YON + C_YON]
        p_bc = puanla(model, bc)
        n_blok = int(sureler[g] // BLOK_S) + 1
        blok = lambda rows: np.array([int(float(r["t_s"]) // BLOK_S) for r in rows], dtype=int)
        b_bc = blok(bc)
        sinif = siniflar(np.bincount(b_bc, minlength=n_blok).astype(float))
        izin = int(np.floor((len(B_YON) + len(C_YON)) * saat[g]))
        ileri = [r for r in eski if r["gun"] == g and r["kaynak"] == "ileri_aday"]
        p_i, ad = puanla(model, ileri), [_aday(r) for r in ileri]
        es = {id(v) for v in eslestir([d for d in katalog if d.gun == g], ad).values()}
        esli = np.array([id(a) in es for a in ad], dtype=bool)
        s_i = sinif[np.clip(blok(ileri), 0, n_blok - 1)] if ileri else np.array([], dtype=int)
        s_bc = sinif[np.clip(b_bc, 0, n_blok - 1)] if bc else np.array([], dtype=int)
        kuresel = np.sort(p_bc)[::-1]
        esik = float(np.nextafter(kuresel[izin], np.inf)) if kuresel.size > izin else 0.0
        taban = int(np.sum(p_i[esli] >= esik))
        kahin = en_iyi_dagitim([p_bc[s_bc == c] for c in range(3)], [p_i[esli & (s_i == c)] for c in range(3)], izin)
        ust = p_bc >= esik
        out["gunler"][g] = {"parca": [int((sinif == c).sum()) for c in range(3)], "izin": izin, "taban": taban,
                            "kahin": kahin, "kazanc": kahin - taban,
                            "ya_payi": [float(np.sum(ust & (s_bc == c)) / max(ust.sum(), 1)) for c in range(3)],
                            "aday_payi": [float(np.mean(s_bc == c)) if s_bc.size else 0.0 for c in range(3)]}
        out["taban"] += taban
        out["kahin"] += kahin
    out["kazanc"] = out["kahin"] - out["taban"]
    out["karar"] = "DENEY TASARLA" if out["kazanc"] >= KAZANC_SINIRI else "KURULMAZ"
    return out


def rapor_yaz(s: dict, kok: str) -> str:
    md = ["# Triyaj yöneticisi — tavan ölçümü (beyin fırtınası 4)", "",
          "Ön kayıt (dünyaların analiz sonuçlarından önce commit edildi): "
          "`docs/superpowers/specs/2026-11-10-triyaj-tavan-design.md`. Kod: `gercek/triyaj_tavan.py`. Soru: yanlış alarm "
          "bütçesini 8 saniyelik parçaların riskine göre (yeşil %80 / sarı %15 / kırmızı %5) dağıtan bir kâhin, tek küresel "
          "eşiğe göre en fazla kaç katalog darbesi daha bulur? Risk ve eşikler bilerek fazla iyimser seçildi (üst sınır).", "",
          "| Gün | Parça (yeşil / sarı / kırmızı) | Küresel eşikte yanlış alarm payı (yeşil / sarı / kırmızı) | Taban | Kâhin | Kazanç |",
          "|---|---|---|---|---|---|"]
    for g, o in s["gunler"].items():
        md.append(f"| {g} | {' / '.join(map(str, o['parca']))} | {' / '.join(f'{v:.0%}' for v in o['ya_payi'])} | "
                  f"{o['taban']} | {o['kahin']} | {o['kazanc']:+d} |")
    md += ["", f"**Toplam:** taban {s['taban']}, kâhin {s['kahin']}, kazanç **{s['kazanc']:+d}** darbe (sınır ≥ {KAZANC_SINIRI}) → "
           f"**{s['karar']}**.", "",
           "Kazanç bir üst sınırdır: gerçek bir yönetici riski aynı dünyalardan göremez ve eşiklerini katalogla seçemez.", ""]
    yol = os.path.join(kok, "docs", "sonuclar", "triyaj_tavan.md")
    with open(yol, "w", encoding="utf-8") as f:
        f.write("\n".join(md))
    return yol


if __name__ == "__main__":
    from gercek.dunya_analiz import CIKTI, KOK, _oku
    from gercek.katalog import katalog_oku
    from gercek.zemin_yarisi import _sureler_yollar
    sureler, _ = _sureler_yollar()
    s = triyaj_tavani(_oku(os.path.join(CIKTI, "kume.csv")),
                      _oku(os.path.join(KOK, "data", "gercek", "siniflandirici_svd_prizma", "kume.csv")), katalog_oku(), sureler)
    with open(os.path.join(CIKTI, "triyaj_tavan.json"), "w", encoding="utf-8") as f:
        json.dump(s, f, ensure_ascii=False, indent=1)
    print(json.dumps(s, ensure_ascii=False))
    print(rapor_yaz(s, KOK))
