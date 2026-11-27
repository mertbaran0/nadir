"""Colab için kod paketi: projenin Python paketlerindeki (cekirdek, moduller, sentetik, gercek, kiyas, arayuz) .py dosyalarını
tek bir zip'e koyar (veri, defter ve önbellek DEĞİL). Kod GitHub'da olmadığı için Colab'a Drive üzerinden taşınır.
Kullanım: python araclar/kod_paketi.py → data/colab/kod_paketi.zip. Bağlı: yalnız standart kitaplık.
"""
from __future__ import annotations

import os
import zipfile

KOK = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PAKETLER = ("cekirdek", "moduller", "sentetik", "gercek", "kiyas", "arayuz")


def paketle(hedef: str | None = None) -> str:
    hedef = hedef or os.path.join(KOK, "data", "colab", "kod_paketi.zip")
    os.makedirs(os.path.dirname(hedef), exist_ok=True)
    with zipfile.ZipFile(hedef, "w", zipfile.ZIP_DEFLATED) as z:
        for p in PAKETLER:
            for d, klasorler, dosyalar in os.walk(os.path.join(KOK, p)):
                klasorler[:] = [k for k in klasorler if k != "__pycache__"]
                for f in dosyalar:
                    if f.endswith(".py"):
                        yol = os.path.join(d, f)
                        z.write(yol, os.path.relpath(yol, KOK).replace(os.sep, "/"))
    return hedef


if __name__ == "__main__":
    y = paketle()
    with zipfile.ZipFile(y) as z:
        print(y, len(z.namelist()), "dosya", round(os.path.getsize(y) / 1e6, 2), "MB")
