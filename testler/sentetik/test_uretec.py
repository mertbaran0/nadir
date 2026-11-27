"""Üreteç testleri: katmanların toplamı = veri, bir katmanı kapatmak diğerlerini değiştirmez, yalnız gürültü durumu,
gerçekleşen S/N, çoklu hüzme fiziği, hüzmelerden uzak kaynak, örtüşme senaryosu, belirleyicilik.
Bağlı: sentetik.uretec ve tüm katmanlar; cekirdek.zarf (özet).
"""
import dataclasses

import numpy as np
import pytest

from cekirdek.zarf import payload_digest
from sentetik.ayar import (
    DarbeAyari,
    HuzmeAyari,
    KazancAyari,
    KirmiziAyari,
    KirpmaAyari,
    Olcek,
    ParazitK1,
    ParazitK2,
    VektorAyari,
)
from sentetik.uretec import korunum_hatasi, uret

O = Olcek("t", 64, 1.024e-3, 20.0)


def full(**kw):
    a = VektorAyari(
        O, 9,
        darbeler=(DarbeAyari("frb", 300.0, 0.04, 30.0, ilk_varis_s=5.0),),
        k1=(ParazitK1("dar", 2.0, 0.1),),
        k2=(ParazitK2("sebeke", 1.0, 0.1),),
        kirmizi=KirmiziAyari(1.5, 0.3),
        kazanc=KazancAyari(),
        kirpma=KirpmaAyari(-6.0, 6.0),
    )
    return dataclasses.replace(a, **kw)


def test_sum_of_layers_equals_data():
    s = uret(full())
    assert korunum_hatasi(s) <= 1e-10
    assert list(s.katmanlar) == ["gurultu", "darbe", "parazit_k1", "parazit_k2", "kirmizi", "kazanc", "kirpma"]
    assert set(s.uretim["nonlinear"]) == {"kazanc", "kirpma"}


def test_toggling_one_layer_keeps_others_bitwise():
    a, b = uret(full()), uret(full(kirmizi=None))
    for k in ("gurultu", "darbe", "parazit_k1", "parazit_k2"):
        assert np.array_equal(a.katmanlar[k], b.katmanlar[k])
    assert "kirmizi" not in b.katmanlar


def test_only_noise():
    s = uret(VektorAyari(Olcek("t", 16, 1e-3, 2.0), 1))
    assert list(s.katmanlar) == ["gurultu"] and korunum_hatasi(s) <= 1e-10
    assert s.gercek.get("darbeler", []) == []


def test_realized_snr_reported_and_close_when_clean():
    a = VektorAyari(O, 9, darbeler=(DarbeAyari("frb", 100.0, 0.04, 30.0, ilk_varis_s=5.0),))
    d = uret(a).gercek["darbeler"][0]
    assert d["gerceklesen_snr"] == pytest.approx(30.0, rel=0.10)


def test_multibeam_source_and_rfi():
    s = uret(full(huzme=HuzmeAyari(n=3)))
    p = s.katmanlar["darbe"]
    assert np.allclose(p[1], p[0] * np.exp(-0.04 / 0.02))
    m = s.maskeler["maske_k1"]
    for k in range(3):
        assert np.all(s.katmanlar["parazit_k1"][k][m] != 0)


def test_realized_snr_stable_under_red_noise():
    # Kırmızı gürültünün yavaş dalgalanması ölçümü bozmamalı: yerel taban çıkarılınca S/N kararlı kalır
    a = VektorAyari(Olcek("t", 64, 1.024e-3, 60.0), 1, darbeler=(DarbeAyari("dizi", 100.0, 0.04, 42.4),),
                    kirmizi=KirmiziAyari(1.5, 0.3))
    snr = np.array(uret(a).gercek["darbeler"][0]["gerceklesen_snr_her_darbe"])
    assert snr.min() > 0.6 * 42.4 and snr.max() - snr.min() < 12.0


def test_source_far_from_beams_snr_near_zero():
    a = VektorAyari(O, 9, darbeler=(DarbeAyari("frb", 100.0, 0.04, 30.0, ilk_varis_s=5.0, konum_derece=(5.0, 5.0)),))
    d = uret(a).gercek["darbeler"][0]
    assert abs(d["gerceklesen_snr"]) < 3.0


def test_overlap_scenario_marks_truth():
    s = uret(full(ortusme=True, k1=(), k2=()))
    assert s.gercek["ortusme"] is True and "ortusme" in s.katmanlar
    assert s.gercek["darbeler"][0]["parazit_ortusme_orani"] > 0
    assert korunum_hatasi(s) <= 1e-10


def test_no_overlap_ratio_zero_without_rfi():
    s = uret(VektorAyari(O, 9, darbeler=(DarbeAyari("frb", 100.0, 0.04, 30.0, ilk_varis_s=5.0),)))
    assert s.gercek["darbeler"][0]["parazit_ortusme_orani"] == 0.0


def test_deterministic_hash():
    assert payload_digest(uret(full()).veri) == payload_digest(uret(full()).veri)


def test_overlap_layer_truth_not_overwritten():
    s = uret(full(ortusme=True, k1=(), k2=()))
    assert s.gercek["ortusme"] is True
    assert s.gercek["ortusme_katmani"]["kanallar"] and len(s.gercek["ortusme_katmani"]["huzme_kazanclari"]) == 1
