"""Arka plan ve dar bant parazit ayrıştırıcıları: darbe akısı korunur (aynı tohumla darbeli/darbesiz fark), dar kanallar
bulunur, saf gürültüde uygulanmazlar.
Bağlı: moduller.rf.ayristiricilar.*, testler.rf.yardimci, sentetik.
"""
import numpy as np

from moduller.rf.ayristiricilar.arka_plan import ArkaPlan
from moduller.rf.ayristiricilar.dar_parazit import DarParazit
from moduller.rf.modul import RFGeometri
from sentetik.ayar import DarbeAyari, KazancAyari, KirmiziAyari, ParazitK1
from sentetik.uretec import uret
from testler.rf.yardimci import O, ayar

GEO = RFGeometri(O.tsamp_s, tuple(O.frekanslar_mhz))
DARBE = (DarbeAyari("frb", 300.0, 0.04, 30.0, ilk_varis_s=5.0),)


def sizinti(dec, **kw):
    """Darbe izinin İÇİNDE bileşene sızan akının, darbenin toplam akısına oranı (spec §7: "darbe izindeki akı payı").
    Kayan medyan darbe yüzünden 2 s boyunca çok az kayar; o yayvan kayma darbeyi bozmaz, ölçüte girmez."""
    a, b = uret(ayar(darbeler=DARBE, **kw)), uret(ayar(**kw))
    ca = dec.extract(a.veri[0], {}).materialize()
    cb = dec.extract(b.veri[0], {}).materialize()
    iz = a.katmanlar["darbe"][0] != 0
    aki = a.katmanlar["darbe"][0].sum()
    return float(abs((ca - cb)[iz].sum()) / aki), a, ca


def test_background_keeps_pulse_and_flattens_channels():
    oran, a, c = sizinti(ArkaPlan(GEO), kazanc=KazancAyari(), kirmizi=KirmiziAyari(1.5, 0.3))
    assert oran < 0.05
    r = a.veri[0] - c
    assert np.abs(r.mean(axis=1)).max() < 0.05


def test_narrowband_found_and_pulse_kept():
    a = uret(ayar(darbeler=DARBE, k1=(ParazitK1("dar", 2.0, 0.1),)))
    gercek = set(a.gercek["parazit_k1"]["k1"][0]["kanallar"])
    c = DarParazit(GEO).extract(a.veri[0], {})
    bulunan = set(c.params["kanallar"])
    assert len(bulunan & gercek) >= 0.9 * len(gercek) and len(bulunan - gercek) <= 2
    r = a.veri[0] - c.materialize()
    assert np.abs(r[sorted(gercek)].mean(axis=1)).max() < 0.1
    oran, _, _ = sizinti(DarParazit(GEO), k1=(ParazitK1("dar", 2.0, 0.1),))
    assert oran < 0.05


def test_not_applicable_on_pure_noise():
    x = uret(ayar()).veri[0]
    assert not ArkaPlan(GEO).applicable(x)[0]
    assert not DarParazit(GEO).applicable(x)[0]
