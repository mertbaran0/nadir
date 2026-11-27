"""33. dal analizi (ön kayıt docs/superpowers/specs/2026-11-13-bilinmeyen-lovell-design.md): Lovell pencerelerinde iki kademeli
bilinmeyen dedektörü. B/C kalibrasyonu tüm dosyalardan; N3 ölçütleri gruba göre: "on" (ilk 8 dosya, eşikler buradan) ve
"sinama" (kalan 23; asıl karar). Asıl parlaklık S/N 60. Bağlı: gercek.bilinmeyen_a3_analiz.
"""
from __future__ import annotations

import json
import os
import sys

if __package__ in (None, ""):
    sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import numpy as np

from gercek.bilinmeyen_a3_analiz import _pca, birlesik_p, egri_ve_karar

KOK = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
KLASOR = os.path.join(KOK, "data", "lovell", "pencere")
SNRLER = (30.0, 60.0, 120.0)
ASIL = 60.0


def _grup_rolu(rol, grup, g):
    """Öbür grubun N3 ve katalog satırları analiz dışında kalsın diye yeniden adlandırılır (kalibrasyon rolleri ortak)."""
    r = rol.astype("<U32").copy()
    disari = (grup != g) & (np.char.startswith(r, "n3_") | (r == "katalog"))
    r[disari] = "diger"
    return r


def calistir(grup: str) -> dict:
    V = np.load(os.path.join(KLASOR, "pencere_lovell.npz"))
    rol, etiket, snr, gr = V["rol"], V["etiket"], V["n3_snr"], V["grup"]
    r = _grup_rolu(rol, gr, grup)
    out = {"grup": grup, "pca": egri_ve_karar(birlesik_p({"X": _pca(V, "X"), "Y": _pca(V, "Y")}, rol), r, etiket, snr, SNRLER, ASIL)}
    ae = os.path.join(KLASOR, "puanlar_lovell.npz")
    if os.path.isfile(ae):
        P = np.load(ae)
        assert np.array_equal(P["rol"], rol), "puan dosyası pencere dosyasıyla uyuşmuyor"
        out["ae"] = egri_ve_karar(birlesik_p({"X": {k: P[k + "X"] for k in "eld"}, "Y": {k: P[k + "Y"] for k in "eld"}}, rol),
                                  r, etiket, snr, SNRLER, ASIL)
    with open(os.path.join(KLASOR, f"analiz_{grup}.json"), "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=1, default=float)
    return out


if __name__ == "__main__":
    print(json.dumps(calistir(sys.argv[1] if len(sys.argv) > 1 else "on"), ensure_ascii=False, indent=1, default=float))
