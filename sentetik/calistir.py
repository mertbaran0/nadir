"""Izgara çalıştırıcı: bir ızgara ayar dosyasını test verilerine (vektörlere) açar, her birini üretir, kaydeder,
kullanıcı işlevini (ör. bir temizleme yöntemi) çalıştırır ve "üret → kullan → sil" modunda büyük dizileri siler.
Silinen her vektör uretim.json'daki ayarlardan birebir yeniden üretilebilir. Bağlı: sentetik.*, cekirdek.zarf.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
from typing import Callable, Literal

import numpy as np

if __package__ in (None, ""):  # "python sentetik/calistir.py" ile çalıştırılırsa
    import sys
    sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from cekirdek.zarf import payload_digest
from sentetik.ayar import (
    ON_AYARLAR,
    DarbeAyari,
    HuzmeAyari,
    KazancAyari,
    KirmiziAyari,
    KirpmaAyari,
    Olcek,
    ParazitK1,
    ParazitK2,
    VektorAyari,
    ayar_sozlukten,
)
from sentetik.sigproc import baslik_olustur, fil_yaz, nicemle
from sentetik.uretec import UretimSonucu, uret


def _json_default(o):
    if isinstance(o, np.generic):
        return o.item()
    if isinstance(o, np.ndarray):
        return o.tolist()
    raise TypeError(f"JSON'a çevrilemiyor: {type(o).__name__}")


def _json_yaz(yol: str, veri: dict) -> None:
    with open(yol, "w", encoding="utf-8") as f:
        json.dump(veri, f, ensure_ascii=False, indent=1, default=_json_default)


def _sha(yol: str) -> str:
    h = hashlib.sha256()
    with open(yol, "rb") as f:
        for parca in iter(lambda: f.read(1 << 20), b""):
            h.update(parca)
    return h.hexdigest()


def izgara_ac(izgara: dict) -> list[tuple[str, VektorAyari]]:
    o = izgara["olcek"]
    olcek = ON_AYARLAR[o] if isinstance(o, str) else Olcek(**o)
    d = izgara["darbe"]
    ortak = dict(
        k2=tuple(ParazitK2(**x) for x in izgara.get("k2") or ()),
        kirmizi=KirmiziAyari(**izgara["kirmizi"]) if izgara.get("kirmizi") else None,
        kazanc=KazancAyari(**izgara["kazanc"]) if izgara.get("kazanc") else None,
        kirpma=KirpmaAyari(**izgara["kirpma"]) if izgara.get("kirpma") else None,
        huzme=HuzmeAyari(**izgara["huzme"]) if izgara.get("huzme") else HuzmeAyari(),
    )
    ek = {k: d[k] for k in ("periyot_s", "sayi", "ilk_varis_s") if k in d}
    out = []
    i = 0
    for dm in d["dm"]:
        for w in d["genislik_s"]:
            for snr in d["snr"]:
                for r, secenek in enumerate(izgara["parazit_secenekleri"]):
                    kimlik = f"dm{dm:g}_w{w * 1000:g}ms_snr{snr:g}_p{r:02d}"
                    tohum = int(np.random.SeedSequence([int(izgara["ana_tohum"]), i]).generate_state(1)[0])
                    a = VektorAyari(olcek, tohum,
                                    darbeler=(DarbeAyari(d["tur"], float(dm), float(w), float(snr), **ek),),
                                    k1=tuple(ParazitK1(**x) for x in secenek), **ortak)
                    out.append((kimlik, a))
                    i += 1
    return out


def vektor_kaydet(dizin: str, kimlik: str, s: UretimSonucu, diziler: bool, fil: bool) -> dict[str, str]:
    os.makedirs(dizin, exist_ok=True)
    dosyalar: dict[str, str] = {}
    maskeler = dict(s.maskeler)
    if fil:
        for k in range(s.veri.shape[0]):
            u8, kesik = nicemle(s.veri[k])
            ad = f"huzme_{k}.fil"
            fil_yaz(os.path.join(dizin, ad), u8, baslik_olustur(_ayar_of(s), k))
            maskeler[f"maske_nicemleme_{k}"] = kesik
            dosyalar[ad] = _sha(os.path.join(dizin, ad))
    if diziler:
        np.savez(os.path.join(dizin, "katmanlar.npz"), **s.katmanlar, **maskeler)
        np.savez(os.path.join(dizin, "veri.npz"), veri=s.veri)
        for ad in ("katmanlar.npz", "veri.npz"):
            dosyalar[ad] = _sha(os.path.join(dizin, ad))
    _json_yaz(os.path.join(dizin, "gercek.json"), {"kimlik": kimlik, **s.gercek})
    uretim = {**s.uretim, "kimlik": kimlik, "veri_ozeti": payload_digest(s.veri), "dosyalar": dosyalar}
    _json_yaz(os.path.join(dizin, "uretim.json"), uretim)
    return dosyalar


def _ayar_of(s: UretimSonucu) -> VektorAyari:
    return ayar_sozlukten(s.uretim["ayar"])


def izgara_calistir(
    izgara_yolu: str,
    cikti: str,
    mod: Literal["sil", "sakla"] = "sil",
    islev: Callable[[str, str, UretimSonucu], dict] | None = None,
    secili: set[str] | None = None,
    sinir: int | None = None,
) -> list[dict]:
    with open(izgara_yolu, encoding="utf-8") as f:
        vektorler = izgara_ac(json.load(f))
    if sinir is not None:
        vektorler = vektorler[:sinir]
    secili = secili or set()
    ozet = []
    for kimlik, ayar in vektorler:
        s = uret(ayar)
        dizin = os.path.join(cikti, kimlik)
        tut = mod == "sakla" or kimlik in secili
        dosyalar = vektor_kaydet(dizin, kimlik, s, diziler=tut, fil=True)
        sonuc = islev(kimlik, dizin, s) if islev else {}
        _json_yaz(os.path.join(dizin, "sonuc.json"), sonuc)
        if not tut:
            for ad in dosyalar:
                os.remove(os.path.join(dizin, ad))
        ozet.append({"kimlik": kimlik, "dizin": dizin, "sonuc": sonuc, "tutuldu": tut})
    return ozet


if __name__ == "__main__":
    p = argparse.ArgumentParser(description="Sentetik ızgara üret")
    p.add_argument("izgara")
    p.add_argument("cikti")
    p.add_argument("--sinir", type=int, default=None)
    p.add_argument("--sakla", action="store_true")
    a = p.parse_args()
    for r in izgara_calistir(a.izgara, a.cikti, mod="sakla" if a.sakla else "sil", sinir=a.sinir):
        print(r["kimlik"], "tutuldu" if r["tutuldu"] else "silindi")
