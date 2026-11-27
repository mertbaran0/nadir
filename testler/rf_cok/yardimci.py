"""Çok hüzmeli testler için ortak yardımcılar.
Bağlı: sentetik.
"""
import dataclasses

from sentetik.ayar import HuzmeAyari, Olcek, VektorAyari
from sentetik.calistir import vektor_kaydet
from sentetik.uretec import uret

O = Olcek("cok_test", 64, 1.024e-3, 12.0)


def ayar(n=3, **kw) -> VektorAyari:
    return dataclasses.replace(VektorAyari(O, 31, huzme=HuzmeAyari(n=n)), **kw)


def diske(tmp_path, a, ad="v"):
    s = uret(a)
    d = str(tmp_path / ad)
    vektor_kaydet(d, ad, s, diziler=True, fil=False)
    return d, s
