"""A8 bilgi bağlama (45. dal; ön kayıt docs/superpowers/specs/2026-11-23-katalog-profil-onkayit.md): adayları bir kataloğa
bağlar ve her sonuca kaynağın kökenini (ad, sürüm, adres, güven, SHA-256) yazar. Durumlar: eşleşme / uyuşmazlık / yeni;
eşlenmeyen katalog kayıtları "kaçırılan"; iki katalog bağdaşmazsa "çelişkili". Hiçbir aday silinmez. Rastlantı eşleşme
oranı dairesel kaydırmalarla ölçülür. Alana bağımsız: eksenleri modül verir. Bağlı: numpy, hashlib, json.
"""
from __future__ import annotations

import hashlib
import json
from dataclasses import asdict, dataclass, field
from typing import Mapping

import numpy as np

GUVEN = ("dogrulanmis", "belgelenmis", "bilinmiyor", "celiskili")


@dataclass(frozen=True)
class Kaynak:
    ad: str
    surum: str
    adres: str
    guven: str
    sha256: str

    def __post_init__(self) -> None:
        if self.guven not in GUVEN:
            raise ValueError(f"güven düzeyi {self.guven!r} tanımsız; seçenekler {GUVEN}")


@dataclass(frozen=True)
class Kayit:
    kimlik: str
    konum: Mapping[str, float]
    nitelik: Mapping[str, float] = field(default_factory=dict)
    hata: Mapping[str, float] = field(default_factory=dict)


def kaynak_dosyadan(yol, ad: str, surum: str, adres: str, guven: str) -> Kaynak:
    """Dosyayı yalnız okuyarak SHA-256 özetini alır."""
    h = hashlib.sha256()
    with open(yol, "rb") as f:
        for parca in iter(lambda: f.read(1 << 20), b""):
            h.update(parca)
    return Kaynak(ad, surum, adres, guven, h.hexdigest())


def kaynak_tablodan(tablo: Mapping, ad: str, surum: str, adres: str, guven: str) -> Kaynak:
    """Kodda sabit tablo (ör. PDG kütleleri): özet, kanonik JSON'un (sıralı anahtar) özetidir."""
    if guven not in GUVEN:
        raise ValueError(f"güven düzeyi {guven!r} tanımsız")
    metin = json.dumps(tablo, sort_keys=True, ensure_ascii=True, separators=(",", ":"))
    return Kaynak(ad, surum, adres, guven, hashlib.sha256(metin.encode()).hexdigest())


def _s(a: Kayit, k: Kayit, e: str) -> float:
    s = float(np.hypot(a.hata.get(e, 0.0), k.hata.get(e, 0.0)))
    if s <= 0:
        raise ValueError(f"{e} ekseninde hata yok (iki taraf da 0): uzaklık tanımsız")
    return s


def bagla(adaylar: list[Kayit], katalog: list[Kayit], kaynak: Kaynak, konum_k: float = 2.0,
          nitelik_k: float = 3.0) -> dict:
    """Bire bir bağlama (en yakın çiftler önce). Döner: {kaynak, adaylar: [{aday, durum, katalog, d, z, uyusmayan}],
    kacirilan: [kimlik]}. Sıra adayların giriş sırasıdır."""
    ciftler = []
    if adaylar and katalog:
        D = np.zeros((len(adaylar), len(katalog)))
        for e in adaylar[0].konum:
            ka = np.array([a.konum[e] for a in adaylar])[:, None]
            kk = np.array([k.konum[e] for k in katalog])[None, :]
            s = np.hypot(np.array([a.hata.get(e, 0.0) for a in adaylar])[:, None],
                         np.array([k.hata.get(e, 0.0) for k in katalog])[None, :])
            if np.any(s <= 0):
                raise ValueError(f"{e} ekseninde hata yok (iki taraf da 0): uzaklık tanımsız")
            D = np.maximum(D, np.abs(ka - kk) / s)
        ii, jj = np.nonzero(D <= konum_k)
        ciftler = [(float(D[i, j]), int(i), int(j)) for i, j in zip(ii, jj)]
    eslenen: dict[int, tuple[int, float]] = {}
    kullanilan: set[int] = set()
    for d, i, j in sorted(ciftler):
        if i not in eslenen and j not in kullanilan:
            eslenen[i] = (j, d)
            kullanilan.add(j)
    out = []
    for i, a in enumerate(adaylar):
        if i not in eslenen:
            out.append({"aday": a.kimlik, "durum": "yeni", "katalog": None, "d": None, "z": {}, "uyusmayan": []})
            continue
        j, d = eslenen[i]
        k = katalog[j]
        z = {e: abs(a.nitelik[e] - k.nitelik[e]) / _s(a, k, e) for e in a.nitelik if e in k.nitelik}
        uy = sorted(e for e, v in z.items() if v > nitelik_k)
        out.append({"aday": a.kimlik, "durum": "uyusmazlik" if uy else "eslesme", "katalog": k.kimlik,
                    "d": float(d), "z": {e: float(v) for e, v in z.items()}, "uyusmayan": uy})
    return {"kaynak": asdict(kaynak), "konum_k": konum_k, "nitelik_k": nitelik_k, "adaylar": out,
            "kacirilan": [k.kimlik for j, k in enumerate(katalog) if j not in kullanilan]}


def celiski(sonuclar: list[dict]) -> dict:
    """Aynı aday farklı kataloglarda hem eşleşme hem uyuşmazlık alırsa çelişkili: {aday: [durumlar]}."""
    durum: dict[str, list[str]] = {}
    for s in sonuclar:
        for r in s["adaylar"]:
            if r["durum"] != "yeni":
                durum.setdefault(r["aday"], []).append(r["durum"])
    return {a: d for a, d in durum.items() if len(set(d)) > 1}


def rastlanti(adaylar: list[Kayit], katalog: list[Kayit], konum_k: float, eksen: str, aralik: tuple[float, float],
              kaydirmalar) -> dict:
    """Adayların `eksen` konumu aralık içinde dairesel kaydırılır; kaydırma başına bire bir eşleşme sayısı. E0 = ortalama
    (beklenen rastlantı eşleşmesi)."""
    lo, hi = aralik
    L = hi - lo
    sahte = Kaynak("rastlanti", "-", "-", "bilinmiyor", "0" * 64)
    sayilar = []
    for s in kaydirmalar:
        kay = [Kayit(a.kimlik, {**a.konum, eksen: lo + (a.konum[eksen] - lo + float(s)) % L}, {}, a.hata) for a in adaylar]
        r = bagla(kay, katalog, sahte, konum_k)
        sayilar.append(sum(x["durum"] != "yeni" for x in r["adaylar"]))
    return {"E0": float(np.mean(sayilar)), "sayilar": sayilar}
