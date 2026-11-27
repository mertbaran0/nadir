"""F5 (65. dal): kontrol yıldızları — Y1 kapı kuralı, binom kuyruğu ve 49b yolunun kör yıldızda (KIC 3542116) 49b kaydını
yeniden üretmesi (veri yoksa atlanır). Bağlı: gercek.kontrol_yildizlari.
"""
import json
import os

import pytest

from gercek import kontrol_yildizlari as K

KOK = os.path.join(os.path.dirname(__file__), "..")
VERI_VAR = pytest.mark.skipif(not os.path.isdir(os.path.join(KOK, "data", "kepler_3542116", "indirilen")),
                              reason="KIC 3542116 verisi yok (data/ git dışında)")


def test_binom_ust():
    assert abs(K.binom_ust(4, 20, 0.05) - 0.015902) < 1e-5
    assert K.binom_ust(0, 20, 0.05) == pytest.approx(1.0)


def test_y1_karari():
    assert K.y1([0.5] * 17 + [0.01, 0.02, 0.04])["karar"] == "TUTTU"
    assert K.y1([0.5] * 16 + [0.01, 0.02, 0.04, 0.05])["karar"] == "TUTMADI"


@VERI_VAR
def test_49b_yolu_kor_yildizi_yeniden_uretir():
    kay = json.load(open(os.path.join(KOK, "data", "olay", "yildiz_kepler_3542116_49b.json"), encoding="utf-8"))
    kic, o = K._yildiz(("3542116", 75000))
    assert o["p"] == kay["p"] and o["isaretli"] == kay["isaretli"] and o["O"] == pytest.approx(kay["O"])
