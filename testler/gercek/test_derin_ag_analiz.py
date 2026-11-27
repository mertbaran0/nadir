"""18. dal analiz testleri: B'den seçilen eşik C'de kalibre (S5 tutar); iyi ayıran puan katalog darbelerini bulur;
McNemar karşılaştırması ve maske bayrakları doğru."""
import numpy as np

from gercek.derin_ag_analiz import degerlendir, karsilastir, meta_uret
from gercek.katalog import Darbe


def _R(rng, sure=4000.0):
    gunler, gun, kaynak, yon, t, puan = ("57644", "57645"), [], [], [], [], []
    kat = []
    for g in gunler:
        for k in range(9, 25):
            for _ in range(60):
                gun.append(g); kaynak.append("dunya_aday"); yon.append(f"d{k}"); t.append(rng.uniform(5, sure - 5))
                puan.append(rng.uniform(0, 0.9))
        gt = np.linspace(200, sure - 200, 30)
        for i, x in enumerate(gt):
            gun.append(g); kaynak.append("ileri_aday"); yon.append("ileri"); t.append(x); puan.append(0.99)
            kat.append(Darbe(f"{g}_{i}", g, 0.0, float(x), 565.0, 8.0, 0))
        for _ in range(50):
            gun.append(g); kaynak.append("ileri_aday"); yon.append("ileri"); t.append(rng.uniform(5, sure - 5))
            puan.append(rng.uniform(0, 0.9))
    n = len(gun)
    R = {"gun": np.array(gun), "kaynak": np.array(kaynak), "yon": np.array(yon), "t_s": np.array(t),
         "dm": np.full(n, 565.0), "w_s": np.full(n, 0.003), "snr": np.full(n, 7.0)}
    return R, np.array(puan), kat, {g: sure for g in gunler}


def test_degerlendir_ve_karsilastir():
    rng = np.random.default_rng(0)
    R, p, kat, sure = _R(rng)
    mk = {g: [] for g in sure}
    s = degerlendir(R, np.zeros(len(p), bool), p, kat, sure, mk)
    assert s["S5"]["karar"] == "TUTTU"
    assert len(s["bulunan"]) == 60 and all(o["katalog_disi"] <= 3 for o in s["gunler"].values())
    k = karsilastir(set(s["bulunan"]), set(list(s["bulunan"])[:40]), kat)
    assert k["yalniz_cnn"] == 20 and k["yalniz_mlp"] == 0 and k["karar"] == "KABUL"


def test_meta_maske():
    R = {"gun": np.array(["57644", "57644", "57644"]), "kaynak": np.array(["dunya_aday", "dunya_aday", "ekleme"]),
         "t_s": np.array([100.5, 900.0, 100.5])}
    eski = [{"gun": "57644", "kaynak": "ileri_aday", "t_s": "100.0", "snr": "20.0"}]
    m = meta_uret(R, eski, {"57644": 1000.0})
    assert m.tolist() == [True, False, False]
