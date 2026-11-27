"""42. dal: kalıntı muayenesi hattı uçtan uca (küçük ölçek). Bağlı: gercek.kalinti_muayene."""
import numpy as np


def test_arka_plan_ve_haritalar():
    from gercek.kalinti_muayene import dunyalar, haritalar, sentetik_arka_plan, sentetik_geo
    geo = sentetik_geo()
    x, m = sentetik_arka_plan(4.0, 1, geo)
    assert x.shape == (64, int(round(4.0 / geo.tsamp_s))) and (~m).sum() == 4 and np.all(x[~m] == 0)
    h = haritalar(x, m, geo, dunyalar(x, m, 5))
    assert h["hasta_p"].shape == (4, 8) and h["olay_p"].shape == (4, 8)
    assert 0 < h["genel_p"] <= 1 and len(h["null_min"]) == 5


def test_muayene_bos_bolgede_cokmez_ve_darbeyi_bulur():
    from gercek.kalinti_muayene import (dunyalar, ekle, muayene, null_referans, sentetik_arka_plan, sentetik_geo,
                                        SONUCLAR)
    from cekirdek.kalinti_muayene import desen_tablosu
    from collections import Counter
    geo = sentetik_geo()
    x, m = sentetik_arka_plan(4.0, 2, geo)
    nul = dunyalar(x, m, 4)
    ref = null_referans(nul, geo, k=6)
    tablolar = {t: desen_tablosu({"H-gurultu": Counter(), "H-darbe": Counter()}, s) for t, s in SONUCLAR.items()}
    y = ekle(x, m, geo, "bilinen", 80.0, x.shape[1] // 2, 3)
    kart = muayene(y, m, geo, dunyalar(y, m, 4), tablolar, ref, azami_bolge=2)
    assert "uyari" in kart and kart["n_olay_bolgesi"] >= 1
    tz = x.shape[1] // 2 * geo.tsamp_s
    assert any(b["zaman_s"][0] - 0.5 <= tz <= b["zaman_s"][1] + 0.5 for b in kart["bolgeler"])
    b = kart["bolgeler"][0]
    assert set(b["bulgular"]) == set(SONUCLAR) and "karar" in b["teshis"]
