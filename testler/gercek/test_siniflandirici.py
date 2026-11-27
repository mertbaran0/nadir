"""Gün gün çapraz sınıflandırıcı testi: ayrılabilir oyuncak özelliklerde katalog darbeleri bulunur, eşik tutulan günün
ters adaylarından seçilir (katalog eşik seçiminde yok)."""
import numpy as np

from gercek.aday_ozellik import OZELLIKLER
from gercek.katalog import Darbe
from gercek.siniflandirici import capraz, puan_esigi


def _satir(gun, kaynak, sinif, i, t, x):
    return {"gun": gun, "kaynak": kaynak, "sinif": str(sinif), "anahtar": f"{kaynak[0]}{i}", "t_s": str(t),
            "dm": "560", "w_s": "0.003", "snr": "8", **{k: str(v) for k, v in zip(OZELLIKLER, x)}}


def test_puan_esigi():
    p = np.array([0.1, 0.5, 0.9, 0.95])
    e = puan_esigi(p, sure_saat=2.0, saatte=1.0)   # en çok 2 ters aday eşiği aşabilir → 0.5'in hemen üstü
    assert 0.5 < e < 0.5 + 1e-9 and np.sum(p >= e) == 2
    e0 = puan_esigi(p, sure_saat=0.5, saatte=1.0)  # izin 0 → hiçbiri aşamaz
    assert np.sum(p >= e0) == 0
    assert np.sum(np.array([0.7, 0.7, 0.7]) >= puan_esigi(np.array([0.7, 0.7, 0.7]), 2.0, 1.0)) == 0  # eşitlikte tutucu
    assert puan_esigi(np.array([]), 1.0, 1.0) == 0.0


def test_capraz_oyuncak():
    rng = np.random.default_rng(0)
    d = len(OZELLIKLER)
    rows, kat = [], []
    for gun in ("57644", "57645"):
        for i in range(300):
            rows.append(_satir(gun, "ters_aday", 0, i, 10 + i, rng.normal(0, 1, d)))
            rows.append(_satir(gun, "ekleme", 1, i, 10 + i, rng.normal(3, 1, d)))
        for i in range(20):  # ileri: 10 gerçek darbe (katalogda) + 10 yanlış
            gercek = i < 10
            rows.append(_satir(gun, "ileri_aday", -1, i, 1000 + 10 * i, rng.normal(3 if gercek else 0, 1, d)))
            if gercek:
                kat.append(Darbe(f"B{gun}{i}", gun, float(gun), 1000.0 + 10 * i, 560.0, 8.0, 1))
    s = capraz(rows, kat, {"57644": 3600.0, "57645": 3600.0}, saatte=1.0)
    assert s["toplam"]["bulunan"] >= 18 and s["toplam"]["katalog_disi"] <= 4
    assert set(s["gunler"]) == {"57644", "57645"}
