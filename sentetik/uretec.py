"""Üreteç: katmanları sabit sırayla uygular, her katmanın katkısını (Δ) ayrı tutar, gerçek değerleri toplar ve
"gerçekleşen" S/N ile darbe–parazit örtüşme oranını ölçer. Korunum: Σ Δ = son veri.
Bağlı: sentetik.katmanlar.*, sentetik.olcum, sentetik.fizik, cekirdek (sürüm).
"""
from __future__ import annotations

import dataclasses
import zlib
from dataclasses import dataclass
from typing import Callable

import numpy as np

from cekirdek import __version__ as KOD_SURUMU
from sentetik.ayar import HuzmeAyari, VektorAyari, ayar_sozluge
from sentetik.fizik import kanal_ici_yayilma_s
from sentetik.katmanlar._ortak import huzmelere_yay
from sentetik.katmanlar.darbe import darbeler
from sentetik.katmanlar.gurultu import beyaz
from sentetik.katmanlar.kazanc import kazanc
from sentetik.katmanlar.kirmizi import kirmizi
from sentetik.katmanlar.kirpma import kirp
from sentetik.katmanlar.parazit_k1 import k1
from sentetik.katmanlar.parazit_k2 import k2
from sentetik.olcum import dedisperse, kutu_snr

KATMAN_SIRASI = ("gurultu", "darbe", "parazit_k1", "parazit_k2", "ortusme", "kirmizi", "kazanc", "kirpma")
ORTUSME_SIDDET = 2.0
ORTUSME_GENISLIK_KANAL = 3


@dataclass
class UretimSonucu:
    veri: np.ndarray
    katmanlar: dict[str, np.ndarray]
    maskeler: dict[str, np.ndarray]
    gercek: dict
    uretim: dict


def _iz(ayar: VektorAyari, i: int) -> np.ndarray:
    """i. darbe ayarının izi (kanal × örnek, bool): hüzme kazancından bağımsız, tek hüzmede, merkezde."""
    d = dataclasses.replace(ayar.darbeler[i], konum_derece=(0.0, 0.0))
    tek = dataclasses.replace(ayar, darbeler=(d,), huzme=HuzmeAyari(n=1))
    delta, _ = darbeler(np.zeros((1, ayar.olcek.n_kanal, ayar.olcek.n_ornek)), tek)
    return delta[0] != 0


def _ortusme(onceki: np.ndarray, ayar: VektorAyari) -> tuple[np.ndarray, dict]:
    """İlk FRB'nin izinin ortasındaki kanallara, darbe süresince dar bant parazit (tüm hüzmelerde)."""
    i = next((j for j, d in enumerate(ayar.darbeler) if d.tur == "frb"), None)
    if i is None:
        raise ValueError("örtüşme senaryosu için bir 'frb' darbesi gerekli")
    iz = _iz(ayar, i)
    n_c = iz.shape[0]
    c0 = n_c // 2 - ORTUSME_GENISLIK_KANAL // 2
    kanallar = list(range(c0, c0 + ORTUSME_GENISLIK_KANAL))
    zaman = iz[kanallar].any(axis=0)
    maske = np.zeros_like(iz)
    maske[np.ix_(kanallar, np.flatnonzero(zaman))] = True
    desen = ORTUSME_SIDDET * maske.astype(np.float64)
    delta, kaz = huzmelere_yay(desen, ayar, "ortusme")
    return delta, {"kanallar": kanallar, "siddet": ORTUSME_SIDDET, "huzme_kazanclari": kaz, "maske_ortusme": maske}


def _islev(ad: str) -> Callable:
    return {"gurultu": beyaz, "darbe": darbeler, "parazit_k1": k1, "parazit_k2": k2, "ortusme": _ortusme,
            "kirmizi": kirmizi, "kazanc": kazanc, "kirpma": kirp}[ad]


def _aktif(ad: str, a: VektorAyari) -> bool:
    return {"gurultu": True, "darbe": bool(a.darbeler), "parazit_k1": bool(a.k1), "parazit_k2": bool(a.k2),
            "ortusme": a.ortusme, "kirmizi": a.kirmizi is not None, "kazanc": a.kazanc is not None,
            "kirpma": a.kirpma is not None}[ad]


def uret(ayar: VektorAyari) -> UretimSonucu:
    o = ayar.olcek
    veri = np.zeros((ayar.huzme.n, o.n_kanal, o.n_ornek))
    katmanlar: dict[str, np.ndarray] = {}
    maskeler: dict[str, np.ndarray] = {}
    gercek: dict = {}
    nonlinear: list[str] = []
    for ad in KATMAN_SIRASI:
        if not _aktif(ad, ayar):
            continue
        delta, parca = _islev(ad)(veri, ayar)
        veri = veri + delta
        katmanlar[ad] = delta
        duz = {}
        for k, v in parca.items():
            if isinstance(v, np.ndarray):
                maskeler[k] = v
            else:
                duz[k] = v
        if duz.get("nonlinear"):
            nonlinear.append(ad)
        gercek["ortusme_katmani" if ad == "ortusme" else ad] = duz  # "ortusme" anahtarı aşağıda bool olarak kullanılır

    gercek["darbeler"] = gercek.get("darbe", {}).get("darbeler", [])
    gercek["ortusme"] = bool(ayar.ortusme)
    parazit = np.zeros((o.n_kanal, o.n_ornek), dtype=bool)
    for k in ("maske_k1", "maske_k2", "maske_ortusme"):
        if k in maskeler:
            parazit |= maskeler[k]

    for i, (d, kayit) in enumerate(zip(ayar.darbeler, gercek["darbeler"])):
        h = int(np.argmax(kayit["huzme_kazanclari"]))
        seri = dedisperse(veri[h], d.dm, o.frekanslar_mhz, o.tsamp_s)
        w_eff = d.genislik_s / o.tsamp_s + kanal_ici_yayilma_s(d.dm, o.foff_mhz, o.frekanslar_mhz).mean() / o.tsamp_s
        w = max(int(round(w_eff)), 1)
        snrler = [kutu_snr(seri, int(round(t / o.tsamp_s)) + w // 2, w) for t in kayit["varis_s"]]
        kayit["gerceklesen_snr_her_darbe"] = snrler
        kayit["gerceklesen_snr"] = float(np.mean(snrler)) if snrler else 0.0
        kayit["olcum_huzmesi"] = h
        iz = _iz(ayar, i)
        kayit["parazit_ortusme_orani"] = float((iz & parazit).sum() / iz.sum()) if iz.any() else 0.0

    uretim = {
        "ayar": ayar_sozluge(ayar),
        "kod_surumu": KOD_SURUMU,
        "katman_sirasi": list(katmanlar),
        "nonlinear": nonlinear,
        "tohum_akislari": {ad: [ayar.ana_tohum, zlib.crc32(ad.encode("utf-8"))] for ad in katmanlar},
    }
    return UretimSonucu(veri, katmanlar, maskeler, gercek, uretim)


def korunum_hatasi(s: UretimSonucu) -> float:
    toplam = sum(s.katmanlar.values())
    olcek = float(np.max(np.abs(s.veri)))
    hata = float(np.max(np.abs(s.veri - toplam)))
    return hata / olcek if olcek > 0 else hata
