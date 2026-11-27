"""Dispersiyon sınavı ROC: elle kurulmuş özelliklerde TPR/FPR doğru; çalışma noktası FPR sınırını sağlar.
Bağlı: kalibrasyon.dispersiyon_roc.
"""
from kalibrasyon.dispersiyon_roc import calisma_noktasi, roc


def ozellik(s0, sdm, gec, etiket):
    return {"s0": s0, "sdm": sdm, "gecikme": gec, "etiket": etiket}


OZ = [ozellik(10, 12, 0, "darbe"), ozellik(10, 10.5, 5, "darbe"), ozellik(10, 10.2, 0, "darbe"),
      ozellik(10, 9, 0, "parazit"), ozellik(10, 10.3, 0, "parazit"), ozellik(10, 5, 4, "parazit")]


def test_roc_rates():
    t = roc(OZ, ustunluk=[0.1], gecikme=[2.0])
    r = t[(0.1, 2.0)]
    assert r["tpr"] == 2 / 3 and r["fpr"] == 0.0


def test_operating_point_respects_fpr():
    t = roc(OZ, ustunluk=[0.0, 0.1], gecikme=[2.0])
    (u, d), r = calisma_noktasi(t, fpr_max=0.01)
    assert r["fpr"] <= 0.01 and (u, d) == (0.1, 2.0)


def test_tie_prefers_lower_false_protection():
    t = {(0.3, 0.5): {"tpr": 0.91, "fpr": 0.0048}, (0.35, 0.5): {"tpr": 0.91, "fpr": 0.0081}}
    (u, d), r = calisma_noktasi(t, fpr_max=0.01)
    assert (u, d) == (0.3, 0.5)


def test_per_pulse_weighting_and_absolute_cost():
    from kalibrasyon.dispersiyon_roc import calisma_noktasi_v2, roc_v2
    # Darbe A: 1 olay (korunur), darbe B: 9 olay (hiçbiri korunmaz) → olay başına 0.1, darbe başına 0.5
    oz = [dict(s0=10, sdm=20, gecikme=0, etiket="darbe", darbe_id="A", vektor="d1")]
    oz += [dict(s0=10, sdm=10, gecikme=0, etiket="darbe", darbe_id="B", vektor="d1") for _ in range(9)]
    # Parazit: iki vektör; birinde 3 olay korunur (sdm büyük), diğerinde 0
    oz += [dict(s0=10, sdm=20, gecikme=0, etiket="parazit", darbe_id="", vektor="p1") for _ in range(3)]
    oz += [dict(s0=10, sdm=5, gecikme=0, etiket="parazit", darbe_id="", vektor="p2") for _ in range(50)]
    t = roc_v2(oz, ustunluk=[0.1], gecikme=[2.0])
    r = t[(0.1, 2.0)]
    assert r["tpr_darbe"] == 0.5 and r["korunan_parazit_vektor_basina"] == 1.5
    (u, d), r2 = calisma_noktasi_v2(t, butce=2.0)
    assert (u, d) == (0.1, 2.0)
