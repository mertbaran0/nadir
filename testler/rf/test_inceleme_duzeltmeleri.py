"""Bağımsız kod incelemesinin (9 Kasım) bulgularına karşı regresyon testleri.
Bağlı: moduller.rf, sentetik.
"""
import numpy as np

from moduller.rf import RFModule
from moduller.rf.modul import RFGeometri
from moduller.rf.ayristiricilar.tek_darbe import TekDarbe
from sentetik.ayar import Olcek

O = Olcek("t", 64, 1.024e-3, 16.384)
GEO = RFGeometri(O.tsamp_s, tuple(O.frekanslar_mhz))


def test_cache_distinguishes_equal_sum_inputs():
    # Bulgu 6: toplamı ve köşeleri BİT DÜZEYİNDE aynı iki farklı girdi aynı önbellek cevabını almamalı.
    # Tamsayı değerler → toplamlar yuvarlamasız eşit.
    rng = np.random.default_rng(0)
    x = np.rint(rng.normal(size=(64, O.n_ornek)) * 4)
    a, b = x.copy(), x.copy()
    idx = rng.choice(np.arange(1, x.size - 1), size=64 * 32, replace=False)
    a.flat[idx] += 8.0                  # dağınık küçük katkılar
    b[:, 8000:8032] += 8.0              # aynı toplam: parlak geniş bant patlama
    assert a.sum() == b.sum() and a[0, 0] == b[0, 0] and a[-1, -1] == b[-1, -1]
    taze = RFModule()
    taze.geometri = GEO
    beklenen = taze.kalinti_gurultu_mu(b)
    m = RFModule()
    m.geometri = GEO
    m.kalinti_gurultu_mu(a)
    assert m.kalinti_gurultu_mu(b) == beklenen
    t = TekDarbe(GEO)
    t._ara(a)
    assert t._ara(b).snr == TekDarbe(GEO)._ara(b).snr


def test_bright_dm0_burst_does_not_protect_neighbours():
    # Bulgu 5: parlak bir DM 0 patlaması, DM>0 dedispersiyonunda yayılıp komşu parazit olaylarının DM>0 skorunu
    # şişiriyordu → onlar "dispers" sanılıp korunuyordu.
    from moduller.rf.ayristiricilar.genis_parazit import GenisParazitKorumali
    from sentetik.ayar import ParazitK1, VektorAyari
    from sentetik.uretec import uret
    x = uret(VektorAyari(O, 21, k1=(ParazitK1("genis", 2.0, 0.05),))).veri[0]
    once = GenisParazitKorumali(GEO)._incele(x)[2]
    y = x.copy()
    y[:, 15000:15060] += 3.0
    sonra = GenisParazitKorumali(GEO)._incele(y)[2]
    assert len(sonra) <= len(once) + 1, (len(once), len(sonra))


def test_background_does_not_eat_wide_pulses():
    # Bulgu 8: 2 s kayan medyan, 0.3–0.5 s'lik darbenin izindeki akının %15–25'ini alıyordu.
    from moduller.rf.ayristiricilar.arka_plan import ArkaPlan
    from sentetik.ayar import DarbeAyari, VektorAyari
    from sentetik.uretec import uret
    for w in (0.3, 0.5):
        d = (DarbeAyari("frb", 300.0, w, 100.0, ilk_varis_s=6.0),)
        a, b = uret(VektorAyari(O, 21, darbeler=d)), uret(VektorAyari(O, 21))
        ca = ArkaPlan(GEO).extract(a.veri[0], {}).materialize()
        cb = ArkaPlan(GEO).extract(b.veri[0], {}).materialize()
        p = a.katmanlar["darbe"][0]
        iz = p != 0
        fark = (ca - cb)[iz]
        # Net (işaretli) sızıntı sistematik kaybı ölçer; pozitif kısım ayrıca maskeli tabanın biraz daha gürültülü
        # olmasından gelen simetrik dalgalanmayı da içerir (düzeltme öncesi pozitif kısım %15–25 idi).
        assert fark.sum() / p.sum() < 0.03, w
        assert fark.clip(min=0).sum() / p.sum() < 0.08, w


def test_background_mask_does_not_swallow_dense_rfi():
    # Bulgu 8 düzeltmesinin yan etkisi olmasın: yoğun tek-örnek geniş bant parazit tüm veriyi maskelememeli
    from moduller.rf.ayristiricilar.arka_plan import ArkaPlan
    from sentetik.ayar import KazancAyari, ParazitK1, VektorAyari
    from sentetik.uretec import uret
    s = uret(VektorAyari(O, 21, k1=(ParazitK1("genis", 2.0, 0.10),), kazanc=KazancAyari()))
    c = ArkaPlan(GEO).extract(s.veri[0], {}).materialize()
    r = s.veri[0] - c
    assert np.abs(np.median(r, axis=1)).max() < 0.1   # taban yine çıkarıldı (kanal ortancaları ≈ 0)


def test_weak_high_dm_pulsar_not_called_noise():
    # Bulgu 1: tekil darbeleri < 7σ olan, DM 0'da yayılmış pulsar "gürültü" sayılıp Pulsar hiç çalışmıyordu
    from sentetik.ayar import DarbeAyari, VektorAyari
    from sentetik.uretec import uret
    x = uret(VektorAyari(O, 21, darbeler=(DarbeAyari("pulsar", 500.0, 0.01, 4.0, periyot_s=0.3, ilk_varis_s=0.2),))).veri[0]
    m = RFModule()
    m.geometri = GEO
    assert m.kalinti_gurultu_mu(x) is False


def test_broadband_powerline_treated_as_rfi():
    # Bulgu 2: tüm kanallarda 50 Hz şebeke "pulsar olabilir" denip bırakılıyordu (σ periyodik sinyalden kestiriliyordu)
    from moduller.rf.ayristiricilar.periyodik_parazit import PeriyodikParazit
    from sentetik.ayar import ParazitK2, VektorAyari
    from sentetik.uretec import uret
    x = uret(VektorAyari(O, 21, k2=(ParazitK2("sebeke", 3.0, 1.0),))).veri[0]
    ok, neden = PeriyodikParazit(GEO).applicable(x)
    assert ok, neden


def test_periodic_rfi_channels_selected_at_high_coverage():
    # Bulgu 3: kanalların ≳ %30'unu kaplayan periyodik parazitte IQR seçimi hiç kanal seçmiyordu
    from moduller.rf.ayristiricilar.periyodik_parazit import PeriyodikParazit
    from sentetik.ayar import ParazitK2, VektorAyari
    from sentetik.uretec import uret
    for oran in (0.3, 0.6):
        s = uret(VektorAyari(O, 21, k2=(ParazitK2("sebeke", 1.0, oran),)))
        gercek = set(s.gercek["parazit_k2"]["k2"][0]["parametreler"]["kanallar"])
        c = PeriyodikParazit(GEO).extract(s.veri[0], {})
        bulunan = set(c.params["kanallar"])
        assert len(bulunan & gercek) >= 0.8 * len(gercek), (oran, len(bulunan), len(gercek))


def test_dm0_single_pulse_not_full_confidence_frb():
    # Bulgu 4: DM ≈ 0 tek darbe tam güvenle FRB etiketi alıyordu; BİLİNMİYOR yarışmalı
    from cekirdek.puanlayici import UNKNOWN, RuleBasedScorer
    from cekirdek.kovalar import Band, band_of
    rng = np.random.default_rng(3)
    x = rng.normal(size=(64, O.n_ornek))
    x[:25, 9000:9030] += 1.5
    c = TekDarbe(GEO).extract(x, {})
    assert c.params["dm"] < 2.0
    m = RFModule()
    m.geometri = GEO
    d = RuleBasedScorer().score(c, m.signatures())
    assert band_of(d) != Band.HIGH and d[UNKNOWN] > 0


def test_fil_ascending_and_bad_nbits(tmp_path):
    # Bulgu 7: foff > 0 dosyada gecikmeler negatif oluyordu; nbits ≠ 8 sessizce uint8 okunuyordu
    from sentetik.sigproc import fil_yaz
    u = np.random.default_rng(0).integers(100, 156, (8, 50), dtype=np.uint8)
    h = {"telescope_id": 0, "machine_id": 0, "data_type": 1, "source_name": "X", "src_raj": 0.0, "src_dej": 0.0,
         "tstart": 60000.0, "tsamp": 1e-3, "nbits": 8, "fch1": 1350.0, "foff": 40.0, "nchans": 8, "nifs": 1}
    p = str(tmp_path / "artan.fil")
    fil_yaz(p, u, h)
    m = RFModule()
    env = m.read(p)
    f = np.array(m.geometri.f_mhz)
    assert np.all(np.diff(f) < 0) and f[0] == 1350.0 + 7 * 40.0
    assert np.allclose(env.payload[0], (u[-1].astype(float) - 128) / 16)
    h2 = dict(h, foff=-40.0, fch1=1670.0, nbits=32)
    p2 = str(tmp_path / "bit32.fil")
    fil_yaz(p2, u, h2)
    assert RFModule().recognize(p2).score == 0.0
