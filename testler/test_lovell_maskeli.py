"""28. dal Ek 1 kalibrasyonunun parlak darbe maskesiyle sonradan yeniden hesabı (hakem raporu 4, Ö4): saf değerlendirme
işlevi. Bağlı: gercek.lovell_maskeli."""
from gercek import lovell_maskeli as M


def _r(rol, dosya, t, snr):
    return {"rol": rol, "dosya": dosya, "t_s": t, "snr": snr}


def test_maskesiz_ve_maskeli():
    sureler = {"a": 3600.0, "b": 3600.0}
    rows = [_r("ileri", "a", 10.0, 100.0),                      # parlak ileri aday → a'da 8–12 s maskeli
            _r("on_dunya", "a", 11.0, 50.0), _r("on_dunya", "a", 30.0, 9.0), _r("on_dunya", "b", 5.0, 7.0),
            _r("C", "b", 20.0, 9.5), _r("C", "a", 9.0, 60.0)]
    m = M.degerlendir(rows, sureler, on_dosya=["a", "b"], sin_dosya=["a", "b"], n_on=1, n_C=1, maskeli=False)
    k = M.degerlendir(rows, sureler, on_dosya=["a", "b"], sin_dosya=["a", "b"], n_on=1, n_C=1, maskeli=True)
    assert m["C_ustu"] == 2 and k["C_ustu"] < m["C_ustu"]      # maske, parlak darbe yakınındaki denetim aşımını atar
    assert k["esik"] <= m["esik"]                               # maskelenen 50'lik dünya adayı eşiği belirlemez
