"""Ön kayıt kaydı sayacı: tablo satırlarındaki karar sütununu (T/X/S/K) sayar. Bağlı: araclar.on_kayit_say."""


def test_say_sentetik():
    from araclar.on_kayit_say import say
    metin = ("| Dal | Ön kayıt | Kapı | Sonuç | Karar | Belge |\n|---|---|---|---|---|---|\n"
             "| 1 | a | k1 | 1 | T | b |\n| 1 | a | k2 | 2 | X | b |\n| 2 | c | k3 | 3 | S | d |\n| 3 | e | k4 | 4 | K | f |\n"
             "| 4 | g | k5 | — | D | h |\n")
    s = say(metin)
    assert s == {"toplam": 4, "T": 1, "X": 1, "S": 1, "K": 1, "D": 1, "on_kayit": 4}


def test_gercek_tablo_tutarli():
    import os
    from araclar.on_kayit_say import say
    kok = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    s = say(open(os.path.join(kok, "docs", "makale", "on_kayit_kaydi.md"), encoding="utf-8").read())
    assert s["toplam"] == s["T"] + s["X"] + s["S"] + s["K"] and s["toplam"] > 50
