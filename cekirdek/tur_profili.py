"""A0 tür profili (45. dal; ön kayıt docs/superpowers/specs/2026-11-23-katalog-profil-onkayit.md): verinin türünü kayıt
defterinden alır ve modülün alan denetimlerini zarfın üst verisine uygular. Belgelenmiş alan denetimi geçerse doğrulanmış,
kalırsa çelişkili (gerekçesiyle) olur, denetlenemezse belgelenmiş kalır. Bilinmeyen alan ve tanınmayan veri tahmin
edilmez. Bağlı: cekirdek.zarf, cekirdek.kayit_defteri (modül `denetle(source)` ve isteğe bağlı `ust_veri(source)` verir).
"""
from __future__ import annotations

from typing import Mapping

from cekirdek.zarf import FieldStatus, MetaField

Sonuc = tuple  # (True | False | None, gerekçe)


def dogrula(meta: Mapping[str, MetaField], sonuclar: Mapping[str, Sonuc]) -> dict[str, MetaField]:
    out = dict(meta)
    for alan, (gecti, gerekce) in sonuclar.items():
        m = meta.get(alan)
        if gecti is None:
            continue
        if m is None:                       # zarfta olmayan, veride denetlenen alan (ör. CSV sütunu)
            out[alan] = MetaField("veride", FieldStatus.VERIFIED if gecti else FieldStatus.CONFLICTING,
                                  f"veri denetimi: {gerekce}")
            continue
        if m.status is not FieldStatus.DOCUMENTED:
            continue
        durum = FieldStatus.VERIFIED if gecti else FieldStatus.CONFLICTING
        out[alan] = MetaField(m.value, durum, f"{m.source}; denetim: {gerekce}")
    return out


def profil(kayit_defteri, source: str) -> dict:
    """{tur, modul, tanima, alanlar: {alan: (değer, durum, kaynak)}}. Tanınmazsa tür 'bilinmiyor' ve alan yok."""
    t = kayit_defteri.recognize(source)
    if t.module is None:
        return {"tur": "bilinmiyor", "modul": None, "tanima": t.status, "alanlar": {}}
    m = t.module
    ust = m.ust_veri(source) if hasattr(m, "ust_veri") else m.read(source).meta   # büyük veriyi gereksiz okumaz
    sonuc = m.denetle(source) if hasattr(m, "denetle") else {}
    meta = dogrula(ust, sonuc)
    return {"tur": m.name, "modul": m.name, "tanima": t.status,
            "alanlar": {k: (v.value, v.status.value, v.source) for k, v in meta.items()},
            "denetimler": {k: (v[0], v[1]) for k, v in sonuc.items()}}
