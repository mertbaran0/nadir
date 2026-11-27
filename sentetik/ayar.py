"""Üreteç ayarları: ölçek ön ayarları, darbe/parazit/bozucu ayarları ve bir test verisinin (vektörün) tam tanımı.
Ayarlar JSON'a yazılıp aynen geri okunabilir; böylece silinen veri ayarlardan yeniden üretilebilir.
Bağlı: numpy, standart kütüphane.
"""
from __future__ import annotations

from dataclasses import asdict, dataclass, field
from typing import Any, Literal

import numpy as np


@dataclass(frozen=True)
class Olcek:
    ad: str
    n_kanal: int
    tsamp_s: float
    sure_s: float
    f_ust_mhz: float = 1670.0
    f_alt_mhz: float = 1350.0

    @property
    def n_ornek(self) -> int:
        return int(round(self.sure_s / self.tsamp_s))

    @property
    def foff_mhz(self) -> float:
        return -(self.f_ust_mhz - self.f_alt_mhz) / self.n_kanal

    @property
    def fch1_mhz(self) -> float:
        return self.f_ust_mhz + self.foff_mhz / 2.0

    @property
    def frekanslar_mhz(self) -> np.ndarray:
        """Kanal merkez frekansları, azalan sırada (kanal 0 = en üst)."""
        return self.fch1_mhz + self.foff_mhz * np.arange(self.n_kanal)


ON_AYARLAR: dict[str, Olcek] = {
    "kucuk": Olcek("kucuk", 256, 1.024e-3, 60.0),
    "orta": Olcek("orta", 1024, 256e-6, 60.0),
    "tam": Olcek("tam", 4096, 64e-6, 60.0),
}


@dataclass(frozen=True)
class DarbeAyari:
    tur: Literal["dizi", "frb", "pulsar"]
    dm: float
    genislik_s: float
    snr: float
    periyot_s: float = 8.0
    sayi: int = 6
    ilk_varis_s: float | None = None
    konum_derece: tuple[float, float] = (0.0, 0.0)
    tayf_indisi: float = 0.0
    sacilma_s: float = 0.0


@dataclass(frozen=True)
class ParazitK1:
    tur: Literal["dar", "genis", "periyodik"]
    siddet: float
    oran: float
    periyot_s: float = 1.0


@dataclass(frozen=True)
class ParazitK2:
    tur: Literal["sebeke", "radar", "uydu"]
    siddet: float
    oran: float = 0.1
    parametreler: dict = field(default_factory=dict)


@dataclass(frozen=True)
class KirmiziAyari:
    alfa: float
    genlik: float
    ortak_oran: float = 0.5


@dataclass(frozen=True)
class KazancAyari:
    bant_egim: float = 0.2
    dalga_genlik: float = 0.05
    dalga_periyot_mhz: float = 40.0
    surukleme_genlik: float = 0.05
    surukleme_periyot_s: float = 20.0


@dataclass(frozen=True)
class KirpmaAyari:
    alt: float
    ust: float


@dataclass(frozen=True)
class HuzmeAyari:
    n: Literal[1, 3, 7] = 1
    aralik_derece: float = 0.2
    sigma_b_derece: float = 0.1
    parazit_kazanc_sapma: float = 0.05


@dataclass(frozen=True)
class VektorAyari:
    olcek: Olcek
    ana_tohum: int
    darbeler: tuple[DarbeAyari, ...] = ()
    k1: tuple[ParazitK1, ...] = ()
    k2: tuple[ParazitK2, ...] = ()
    kirmizi: KirmiziAyari | None = None
    kazanc: KazancAyari | None = None
    kirpma: KirpmaAyari | None = None
    huzme: HuzmeAyari = HuzmeAyari()
    ortusme: bool = False


def ayar_sozluge(a: VektorAyari) -> dict:
    return asdict(a)


def _darbe(d: dict) -> DarbeAyari:
    d = dict(d)
    d["konum_derece"] = tuple(d["konum_derece"])
    return DarbeAyari(**d)


def _opt(cls, d: Any):
    return None if d is None else cls(**d)


def ayar_sozlukten(d: dict) -> VektorAyari:
    return VektorAyari(
        olcek=Olcek(**d["olcek"]),
        ana_tohum=int(d["ana_tohum"]),
        darbeler=tuple(_darbe(x) for x in d.get("darbeler", ())),
        k1=tuple(ParazitK1(**x) for x in d.get("k1", ())),
        k2=tuple(ParazitK2(**x) for x in d.get("k2", ())),
        kirmizi=_opt(KirmiziAyari, d.get("kirmizi")),
        kazanc=_opt(KazancAyari, d.get("kazanc")),
        kirpma=_opt(KirpmaAyari, d.get("kirpma")),
        huzme=HuzmeAyari(**d["huzme"]) if d.get("huzme") else HuzmeAyari(),
        ortusme=bool(d.get("ortusme", False)),
    )
