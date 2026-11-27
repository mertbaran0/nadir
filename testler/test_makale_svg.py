"""Makale SVG yardımcıları: her çizim geçerli XML üretir ve beklenen öğeleri içerir."""
import xml.etree.ElementTree as ET

import numpy as np

from makale import svg


def _gecerli(s):
    k = ET.fromstring(s)
    assert k.tag.endswith("svg")
    return k


def test_cizimler_gecerli_xml():
    _gecerli(svg.cizgi({"a": ([6, 8, 10], [0.1, 0.5, 0.9]), "b & c": ([6, 8, 10], [0, 0.2, 0.7])}, "başlık <x>", "S/N", "oran"))
    k = _gecerli(svg.cubuk(["A", "B\nC"], [80, 119], "gelişim", "bulunan", vurgu=1))
    assert sum(1 for e in k.iter() if e.tag.endswith("rect")) >= 3
    _gecerli(svg.histogram(np.linspace(0, 1, 11), {"n": np.arange(10)}, "h", "x", "y", cizgiler=[(0.5, "J/ψ")], ylog=True))
    _gecerli(svg.isi([np.random.default_rng(0).normal(size=(8, 8))] * 2, ["ft", "dm"], "resim"))
