"""Fikir motoru çekirdeği (44. dal; ön kayıt docs/superpowers/specs/2026-11-20-fikir-motoru-onkayit.md): bir fikir metin
değil, modülün şablon dilbilgisinden yürütülebilir bir ayrıştırıcı şablonu + parametre kısıtıdır. Kaynağı (kural motoru,
açık model, Claude API) ne olursa olsun aynı motor kapısından geçer. Bu dosya alana bağımsızdır: şablon tanımları modülden
gelir. Dış dil modeli için dışa aktar / içe al JSON köprüsü burada. Bağlı: yalnız standart kitaplık.
"""
from __future__ import annotations

import json
from dataclasses import asdict, dataclass, field
from typing import Any, Mapping


@dataclass(frozen=True)
class Fikir:
    sablon: str
    param: Mapping[str, Any] = field(default_factory=dict)
    ongoru: str = ""
    kaynak: str = ""


def disa_aktar(bolgeler: list[dict], yol, sablonlar: Mapping[str, str]) -> None:
    """Bölge özetlerini ve şablon dilbilgisini, bir dil modelinin okuyacağı JSON'a yazar (yalnız sayısal özet; kişisel
    bilgi yok). Beklenen cevap: [{bolge, sablon, param, ongoru, kaynak}, …]."""
    d = {"talimat": "Her bolge icin en fazla 2 fikir oner. Fikir yalniz asagidaki sablonlardan biri olabilir; param "
                    "sablonun kisitidir. Cevap JSON listesi: {bolge, sablon, param, ongoru, kaynak}.",
         "sablonlar": dict(sablonlar), "bolgeler": bolgeler}
    with open(yol, "w", encoding="utf-8") as f:
        json.dump(d, f, ensure_ascii=False, indent=1)


def ice_al(yol, sablonlar: Mapping[str, str], kati: bool = False) -> dict[Any, list[Fikir]]:
    """Dil modeli cevabını okur: {bolge: [Fikir]}. Dilbilgisinde olmayan şablon atlanır (kati=True ise hata)."""
    with open(yol, encoding="utf-8") as f:
        ham = json.load(f)
    out: dict[Any, list[Fikir]] = {}
    for r in ham:
        if r.get("sablon") not in sablonlar:
            if kati:
                raise ValueError(f"dilbilgisinde olmayan şablon: {r.get('sablon')}")
            continue
        out.setdefault(r["bolge"], []).append(Fikir(r["sablon"], dict(r.get("param", {})), str(r.get("ongoru", "")),
                                                    str(r.get("kaynak", ""))))
    return out


def sozluk(f: Fikir) -> dict:
    d = asdict(f)
    d["param"] = dict(f.param)
    return d


def secim_ayristir(metin: str, gecerli: list[str], butce: int) -> list[str] | None:
    """Dil modelinin serbest metin cevabından ilk JSON listesini (ya da {"secim": [...]}) okur. Geçerli: hepsi dilbilgisinde,
    tekrarsız, en az 1 en fazla `butce` öğe. Geçersizse None (motor bunu "seçim yok" sayar; hiçbir şey sessizce düzeltilmez)."""
    import re
    for parca in re.findall(r"\[[^\[\]]*\]", metin):
        try:
            liste = json.loads(parca)
        except ValueError:
            continue
        if not isinstance(liste, list):
            continue
        if not (1 <= len(liste) <= butce) or len(set(liste)) != len(liste) or any(s not in gecerli for s in liste):
            return None
        return list(liste)
    return None
