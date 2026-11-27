"""svd_siniflandirici karşılaştırma testi: eşleşen kümelerden H3/H4 McNemar ve parazit kesişimi doğru sayılır."""
from gercek.katalog import Darbe
from gercek.svd_siniflandirici import karsilastir


def _s(eslesen, disi):
    o = {"esik": 0.5, "n_ters": 1, "n_ileri": 1, "ters_esigi_asan": 0, "bulunan": len(eslesen), "n_katalog": 6,
         "katalog_disi": len(disi), "eslesen": eslesen, "disi": disi, "egitim": {"secilen": "mlp"}}
    return {"gunler": {"57644": o}, "toplam": {"katalog_disi": len(disi)}}


def test_karsilastir():
    kat = [Darbe(f"B{i}", "57644", 0.0, float(i), 560.0, 10.0, 0) for i in range(6)]
    svd = _s(["B0", "B1", "B2", "B3", "B4"], [(3286.2, 540.0, 60.0, 10.0), (100.0, 565.0, 3.0, 7.0)])
    z = _s(["B0"], [])
    s = karsilastir(kat, svd, z, {"B0", "B1", "B2", "B3", "B4"})
    assert s["H3_p"] == 0.0625 and s["H3"] == "RED"  # 4 uyumsuz çift, hepsi svd lehine: 0.5^4
    assert s["H4_p"] == 1.0
    assert len(s["parazit_tekrar"]) == 1 and s["disi_dm_pencere"] == 1
    assert s["yalniz_svd"] == ["B1", "B2", "B3", "B4"]
