"""Düz Python kaynağını ("# %%" hücreleri) Jupyter/Colab defterine (.ipynb) çevirir; defter elle düzenlenmez, kaynağı
git'te okunur kalır. Kullanım: python araclar/defter_uret.py colab/derin_ag_kaynak.py colab/derin_ag.ipynb.
Bağlı: yalnız standart kitaplık.
"""
from __future__ import annotations

import json
import sys


def cevir(kaynak: str) -> dict:
    hucreler, tur, satir = [], None, []

    def bitir():
        if tur is None:
            return
        while satir and not satir[-1].strip():
            satir.pop()
        if tur == "markdown":
            metin = [s[2:] if s.startswith("# ") else s.lstrip("#") for s in satir]
            hucreler.append({"cell_type": "markdown", "metadata": {}, "source": [s + "\n" for s in metin][:-1] +
                             ([metin[-1]] if metin else [])})
        else:
            hucreler.append({"cell_type": "code", "metadata": {}, "execution_count": None, "outputs": [],
                             "source": [s + "\n" for s in satir][:-1] + ([satir[-1]] if satir else [])})

    for s in kaynak.splitlines():
        if s.startswith("# %%"):
            bitir()
            tur, satir = ("markdown" if "[markdown]" in s else "code"), []
        elif tur is not None:
            satir.append(s)
    bitir()
    return {"cells": hucreler, "metadata": {"accelerator": "GPU", "colab": {"provenance": []},
                                            "kernelspec": {"name": "python3", "display_name": "Python 3"},
                                            "language_info": {"name": "python"}},
            "nbformat": 4, "nbformat_minor": 0}


if __name__ == "__main__":
    with open(sys.argv[1], encoding="utf-8") as f:
        d = cevir(f.read())
    with open(sys.argv[2], "w", encoding="utf-8") as f:
        json.dump(d, f, ensure_ascii=False, indent=1)
    print(len(d["cells"]), "hücre")
