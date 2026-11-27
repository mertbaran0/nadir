"""41. dal Görev 8: kalibrasyon sertifikası kova terfisine bağlanır. Sertifika "yok" ise K1/K2 adayı K3'e iner ve
nedeni kaydedilir; sertifika verilmezse davranış aynen kalır. Bağlı: moduller.rf.parca_cekirdek.
"""
import numpy as np

from moduller.rf.modul import RFGeometri


def _parca():
    from sentetik.fizik import dm_gecikme_s
    geo = RFGeometri(7.68e-4, tuple(1732.0 - 4.0 * np.arange(96)))
    rng = np.random.default_rng(7)
    z = rng.normal(size=(96, 6000))
    f = np.asarray(geo.f)
    kay = np.rint(dm_gecikme_s(560.0, f, f[0]) / geo.tsamp_s).astype(int)
    for c in range(96):
        z[c, 1500 + kay[c]:1500 + kay[c] + 4] += 2.0
    return z, np.ones(96, bool), geo


class _HepK1:
    """Her darbeye kesin bilinen imza veren sahte puanlayıcı (K1'e düşürür)."""
    def __init__(self):
        from cekirdek.puanlayici import RuleBasedScorer
        self._r = RuleBasedScorer()

    def __getattr__(self, ad):
        return getattr(self._r, ad)


def test_sertifika_none_davranis_degismez():
    from moduller.rf.parca_cekirdek import parca_cekirdek
    z, m, geo = _parca()
    a = parca_cekirdek(z, m, geo)["adaylar"]
    b = parca_cekirdek(z, m, geo, sertifika=None)["adaylar"]
    assert [(x["snr"], x["kova"]) for x in a] == [(x["snr"], x["kova"]) for x in b] and a


def test_sertifika_yok_terfiyi_kapatir():
    from moduller.rf.parca_cekirdek import parca_cekirdek
    z, m, geo = _parca()
    yok = {"durum": "yok"}
    r = parca_cekirdek(z, m, geo, sertifika=yok)
    assert all(a["kova"] not in ("K1_tanimli", "K2_yorumlandi_sinandi") for a in r["adaylar"])
    assert r["kalibrasyon"]["durum"] == "yok"
    # Bu sentetik parçada aday zaten K3'te (kural ve tanı puanlayıcısı K1/K2 vermiyor); iniş mantığı
    # test_terfi_inis_fonksiyonu ile doğrudan sınanır.


def test_terfi_inis_fonksiyonu():
    from moduller.rf.parca_cekirdek import kova_kisitla
    yok, var = {"durum": "yok"}, {"durum": "gecerli"}
    assert kova_kisitla("K1_tanimli", yok) == ("K3_yorumlandi_sinanmadi", "kalibrasyon yok: K1_tanimli → K3")
    assert kova_kisitla("K2_yorumlandi_sinandi", var) == ("K2_yorumlandi_sinandi", "")
    assert kova_kisitla("K4_aciklanamayan", yok) == ("K4_aciklanamayan", "")
    assert kova_kisitla("K1_tanimli", None) == ("K1_tanimli", "")
