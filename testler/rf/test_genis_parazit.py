"""Korumalı geniş bant parazit ayrıştırıcısı: DM 0 olayları çıkarır, dispers darbeleri korur; mini kıyas: basit ZDMF
düşük DM'li darbeyi bastırır, bizimki bastırmaz (makale iddiasının küçük ölçekli kanıtı).
Bağlı: moduller.rf.ayristiricilar.genis_parazit, moduller.rf.arama, testler.rf.zdmf_basit, sentetik.
"""
import numpy as np
import pytest

from moduller.rf.ayristiricilar.genis_parazit import GenisParazitKorumali
from moduller.rf.modul import RFGeometri
from sentetik.ayar import DarbeAyari, ParazitK1
from sentetik.uretec import uret
from testler.rf.yardimci import O, ayar, darbe_snr
from testler.rf.zdmf_basit import zdmf

GEO = RFGeometri(O.tsamp_s, tuple(O.frekanslar_mhz))
GENIS = (ParazitK1("genis", 2.0, 0.05),)


def darbe(dm, snr=30.0, w=0.008):
    return (DarbeAyari("frb", dm, w, snr, ilk_varis_s=5.0),)


def test_dm0_events_removed():
    a = uret(ayar(k1=GENIS))
    gercek = set(a.gercek["parazit_k1"]["k1"][0]["ornekler"])
    c = GenisParazitKorumali(GEO).extract(a.veri[0], {})
    kapsanan = {t for t0, t1 in c.params["cikarilan_olaylar"] for t in range(t0, t1)}
    assert len(kapsanan & gercek) >= 0.9 * len(gercek)
    r = a.veri[0] - c.materialize()
    assert abs(r.mean(axis=0)[sorted(gercek)].mean()) < 0.1


@pytest.mark.parametrize("dm", [20.0, 50.0])
def test_dispersed_pulse_protected(dm):
    # Aynı tohumla darbeli/darbesiz: darbe izinde bileşene sızan akı (parazit katkısı iki koşuda ortak, farkta düşer)
    a, b = uret(ayar(darbeler=darbe(dm), k1=GENIS)), uret(ayar(k1=GENIS))
    ca = GenisParazitKorumali(GEO).extract(a.veri[0], {}).materialize()
    cb = GenisParazitKorumali(GEO).extract(b.veri[0], {}).materialize()
    p = a.katmanlar["darbe"][0]
    iz = p != 0
    fark = (ca - cb)[iz]
    # Pozitif kısım = darbe akısının bileşene geçmesi (yenme). Negatif kısım = darbe izine düşen parazitin "dispers
    # olabilir" diye korunup veride bırakılması (örtüşme; ayrıştırılamaz, ilke gereği silinmez) — ayrı ölçülür.
    assert fark.clip(min=0).sum() / p.sum() < 0.05
    assert -fark.clip(max=0).sum() / p.sum() < 0.10


def test_bright_low_dm_pulse_flagged_but_protected():
    a = uret(ayar(darbeler=darbe(20.0, snr=141.4)))
    c = GenisParazitKorumali(GEO).extract(a.veri[0], {})
    korunan = c.params["korunan_olaylar"]
    t_varis = round(5.0 / O.tsamp_s)
    assert any(t0 - 5 <= t_varis <= t1 + 5 for t0, t1, *_ in korunan)
    p = a.katmanlar["darbe"][0]
    assert abs(c.materialize()[p != 0].sum()) / p.sum() < 0.05


@pytest.mark.parametrize("w,dm", [(0.04, 20.0), (0.04, 50.0)])
def test_mini_comparison_zdmf_vs_protected(w, dm, capsys):
    # Hombal ve ark.'nın kayıp gördüğü rejim: darbe genişliği bant kaymasından büyük (darbe neredeyse geniş bant).
    # S/N darbenin BİLİNEN yerinde ölçülür (global en yüksek S/N geride kalan parazit izini bulabilir).
    x = uret(ayar(darbeler=darbe(dm, w=w), k1=GENIS)).veri[0]
    temiz = darbe_snr(uret(ayar(darbeler=darbe(dm, w=w))).veri[0], GEO, dm, 5.0, w)
    biz = darbe_snr(x - GenisParazitKorumali(GEO).extract(x, {}).materialize(), GEO, dm, 5.0, w)
    zd = darbe_snr(zdmf(x), GEO, dm, 5.0, w)
    with capsys.disabled():
        print(f"\n[mini kiyas] W {w*1000:.0f} ms, DM {dm:g}: temiz={temiz:.1f} korumali={biz:.1f} ({biz/temiz:.0%}) "
              f"basit ZDMF={zd:.1f} ({zd/temiz:.0%})")
    assert biz >= 0.8 * temiz
    assert zd <= 0.5 * biz


def test_not_applicable_on_pure_noise():
    assert not GenisParazitKorumali(GEO).applicable(uret(ayar()).veri[0])[0]


def test_nearly_broadband_pulse_protected_256ch():
    # Hombal'in zor bölgesi: W (40 ms) > bant kayması (DM 20'de ~16 ms); 256 kanalda S/N oranı sınavı sınırda kalıyordu.
    from sentetik.ayar import Olcek, VektorAyari
    o = Olcek("t256", 256, 1.024e-3, 12.0)
    geo = RFGeometri(o.tsamp_s, tuple(o.frekanslar_mhz))
    for tohum in (1, 2, 3):
        a = VektorAyari(o, tohum, darbeler=(DarbeAyari("dizi", 20.0, 0.04, 42.4, periyot_s=3.0, sayi=3, ilk_varis_s=1.0),))
        s = uret(a)
        c = GenisParazitKorumali(geo).extract(s.veri[0], {})
        p = s.katmanlar["darbe"][0]
        assert abs(c.materialize()[p != 0].sum()) / p.sum() < 0.05, (tohum, c.params["cikarilan_olaylar"])
