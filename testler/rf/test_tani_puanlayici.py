"""B2 testleri: ayırıcı tanı (H1 gerçek darbe / H2 parazit / H3 işlemsel kalıntı / H4 gürültü / BİLİNMİYOR) çekirdeğin
puanlayıcısı olarak. Donmuş Arecibo olabilirlik tablosu; kanıtlar adayın parçasından. Kaynak DM aralığı bilinmiyorsa
"kimlik" testi yapılmaz. Bağlı: moduller.rf.tani, moduller.rf.parca_cekirdek.
"""
import numpy as np
import pytest

from cekirdek.modul_arayuzu import Component, Provenance


def _bilesen(**p):
    return Component(params={"dm": 565.0, "snr": 12.0, "dm0_orani": 0.1, "en_parlak_kanal_payi": 0.02, "sinir": False, **p},
                     provenance=Provenance("aday_darbe", 1, 0, None), data=np.zeros((2, 2)))


def test_kimlikte_guclu_darbe_H1():
    from moduller.rf.tani import TaniPuanlayici
    d = TaniPuanlayici(kimlik=(540.0, 600.0)).score(_bilesen(), [])
    assert abs(sum(d.values()) - 1) < 1e-9 and "BILINMIYOR" in d
    assert max(d, key=d.get) == "frb_tek_darbe"


def test_dm0_parlak_tek_kanal_gercek_darbe_sayilmaz():
    from moduller.rf.tani import TaniPuanlayici
    d = TaniPuanlayici(kimlik=(540.0, 600.0)).score(_bilesen(dm=480.0, dm0_orani=0.9, en_parlak_kanal_payi=0.5), [])
    assert max(d, key=d.get) != "frb_tek_darbe"


def test_kimlik_bilinmiyorsa_kimlik_testi_yapilmaz():
    from moduller.rf.tani import tani
    r = tani({"dm": 565.0, "dm0_orani": 0.1, "en_parlak_kanal_payi": 0.02, "sinir": False}, kimlik=None)
    assert "kimlik" not in [y["test"] for y in r["yapilan"]]


def test_zemin_bileseni_arka_plan():
    from moduller.rf.tani import TaniPuanlayici
    c = Component(params={"kip": 3}, provenance=Provenance("svd_zemin", 1, 0, None), data=np.zeros((2, 2)))
    d = TaniPuanlayici().score(c, [])
    assert d["arka_plan"] == 1.0


def test_parca_cekirdek_tani_ile():
    from moduller.rf.parca_cekirdek import parca_cekirdek
    from moduller.rf.tani import TaniPuanlayici
    from testler.rf.test_parca_cekirdek import sentetik_parca
    z, m, geo = sentetik_parca(zemin=0.3)   # güçlü eşfazlı zemin ham DM 0 serisini şişirir (dm0 testi hamda; taramayla aynı)
    s = parca_cekirdek(z, m, geo, esik=6.0, puanlayici=TaniPuanlayici(kimlik=(500.0, 620.0)))
    assert s["adaylar"]
    for a in s["adaylar"]:
        assert {"dm0_orani", "en_parlak_kanal_payi"} <= set(a) and "BILINMIYOR" in a["dagilim"]
        assert set(a["dagilim"]) >= {"frb_tek_darbe", "rfi", "islemsel_kalinti", "gurultu"}
    assert max(s["adaylar"][0]["dagilim"], key=s["adaylar"][0]["dagilim"].get) == "frb_tek_darbe"


def test_kalibre_bayragi_karta_tasinir():
    from moduller.rf.parca_cekirdek import parca_cekirdek
    from moduller.rf.tani import TaniPuanlayici
    from testler.rf.test_parca_cekirdek import sentetik_parca
    z, m, geo = sentetik_parca(zemin=0.3)
    s = parca_cekirdek(z, m, geo, esik=6.0, puanlayici=TaniPuanlayici(kimlik=None, kalibre=False))
    assert all(a["tani"]["kalibre"] is False for a in s["adaylar"])


def test_lovell_tablosu_yuklenir_ve_secilir():
    from moduller.rf.tani import TaniPuanlayici, tablo
    assert set(tablo("lovell")) >= {"kimlik", "sinir", "dm0", "tek_kanal"} and tablo("lovell") != tablo("arecibo")
    p = TaniPuanlayici(kimlik=(540.0, 600.0), kalibre=True, tablo_adi="lovell")
    d = p.score(_bilesen(dm0_orani=0.9), [])       # Lovell'de dm0 = evet gerçek darbelerde de sık (37. dal: G'de 0.40)
    assert max(d, key=d.get) == "frb_tek_darbe"
