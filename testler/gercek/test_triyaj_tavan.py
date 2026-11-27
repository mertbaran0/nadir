"""Triyaj tavan ölçümü testleri: sınıf oranları %5/%15/%80; kâhin hiçbir zaman tabandan kötü değil; yanlış alarmlar
birkaç parçada yığılmışsa kâhin kazanır, hiç yanlış alarm yığılması yoksa kazanç küçük kalır."""
import numpy as np

from gercek.aday_ozellik import OZELLIKLER
from gercek.katalog import Darbe
from gercek.triyaj_tavan import en_iyi_dagitim, siniflar, triyaj_tavani


def test_siniflar():
    r = np.r_[np.zeros(80), np.ones(15), np.full(5, 9)]
    s = siniflar(r)
    assert (s == 2).sum() == 5 and (s == 1).sum() == 15 and (s == 0).sum() == 80
    assert np.all(s[-5:] == 2)


def test_en_iyi_dagitim():
    # sınıf 0: arka plan puanları düşük, gerçekler orta; sınıf 2: arka plan çok yüksek
    arka = [np.array([0.2, 0.1]), np.array([]), np.array([0.99, 0.98, 0.97])]
    gercek = [np.array([0.5, 0.6, 0.3]), np.array([0.4]), np.array([0.95])]
    # bütçe 0: sınıf 0 eşiği 0.2'nin hemen üstü → 3; sınıf 1'de arka plan yok → eşik 0 → 1; sınıf 2: 0.99 üstü → 0
    assert en_iyi_dagitim(arka, gercek, izin=0) == 4
    assert en_iyi_dagitim(arka, gercek, izin=3) == 5      # üç aşımı sınıf 2'ye ver: 0.95 de bulunur


def _satir(rng, gun, kaynak, yon, sinif, ort, t):
    r = {"gun": gun, "kaynak": kaynak, "yon": yon, "sinif": str(sinif), "anahtar": "", "t_s": repr(float(t)),
         "dm": "565.0", "w_s": "0.003", "snr": "7.0"}
    r.update({k: repr(float(v)) for k, v in zip(OZELLIKLER, rng.normal(ort, 1.0, len(OZELLIKLER)))})
    return r


def _veri(yigin: bool, tohum=0):
    rng = np.random.default_rng(tohum)
    gunler, sure = ("57644", "57645"), 4000.0
    eski, dunya, kat = [], [], []
    for g in gunler:
        gt = np.linspace(300, sure - 100, 40)
        eski += [_satir(rng, g, "ileri_aday", "", -1, 0.9, t) for t in gt]          # zayıf gerçek darbeler
        eski += [_satir(rng, g, "ileri_aday", "", -1, 0.0, rng.uniform(5, sure - 5)) for _ in range(60)]
        kat += [Darbe(f"{g}_{i}", g, 0.0, float(t), 565.0, 7.0, 0) for i, t in enumerate(gt)]
        for k in range(1, 25):
            dunya += [_satir(rng, g, "dunya_aday", f"d{k}", 0, 0.0, rng.uniform(205, sure - 5)) for _ in range(40)]
            if yigin:  # ilk 200 s'de (parçaların %5'i) darbeye benzeyen güçlü yanlışlar
                dunya += [_satir(rng, g, "dunya_aday", f"d{k}", 0, 1.0, rng.uniform(5, 200)) for _ in range(40)]
        dunya += [_satir(rng, g, "ekleme", f"d{1 + i % 8}", 1, 1.5, rng.uniform(5, sure - 5)) for i in range(200)]
    return dunya, eski, kat, {g: sure for g in gunler}


def test_kahin_yiginda_kazanir():
    s = triyaj_tavani(*_veri(yigin=True))
    assert s["kahin"] >= s["taban"] and s["kazanc"] == s["kahin"] - s["taban"]
    assert s["kazanc"] >= 5 and s["karar"] == "DENEY TASARLA"
    g = s["gunler"]["57644"]
    assert g["parca"][2] == int(np.ceil(0.05 * sum(g["parca"]))) and g["ya_payi"][2] > 0.5


def test_yigin_yoksa_kazanc_kucuk():
    s = triyaj_tavani(*_veri(yigin=False, tohum=1))
    assert 0 <= s["kazanc"] < 8
