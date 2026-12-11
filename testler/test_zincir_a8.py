"""77. dal testleri: SIGPROC konum dönüşümü, açısal ayrım, kaynak bağlama (eşleşme / bağlanmaz), DM pencere kuralı,
kimlik testinin yeniden hesabı ve tuzak kopyası. Bağlı: moduller.rf.kaynaklar, gercek.zincir_a8."""
import os
import sys

import numpy as np
import pytest

KOK = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, KOK)

from moduller.rf import kaynaklar as K  # noqa: E402
from gercek import zincir_a8 as Z  # noqa: E402


def test_sigproc_konum():
    assert K.sigproc_derece(53158.0, saat=True) == pytest.approx((5 + 31 / 60 + 58.0 / 3600) * 15)
    assert K.sigproc_derece(330804.0) == pytest.approx(33 + 8 / 60 + 4 / 3600)
    assert K.sigproc_derece(-330804.0) == pytest.approx(-(33 + 8 / 60 + 4 / 3600))
    assert K.sigproc_derece(-804.5) == pytest.approx(-(8 / 60 + 4.5 / 3600))


def test_ayrim():
    assert K.ayrim_yay_dk(10.0, 20.0, 10.0, 20.0) == pytest.approx(0.0, abs=1e-9)
    assert K.ayrim_yay_dk(10.0, 20.0, 10.0, 21.0) == pytest.approx(60.0, rel=1e-9)
    assert K.ayrim_yay_dk(0.0, 0.0, 1.0, 0.0) == pytest.approx(60.0, rel=1e-9)


def test_bagla_frb121102():
    r = K.bagla_konum(K.sigproc_derece(53158.0, saat=True), K.sigproc_derece(330804.0))
    assert r["durum"] == "eslesme" and r["kaynak"] == "FRB 121102"
    assert r["ayrim_yay_dk"] < 6.0
    assert len(r["koken"]["sha256"]) == 64


def test_uzak_konum_baglanmaz():
    r = K.bagla_konum(K.sigproc_derece(53158.0, saat=True), K.sigproc_derece(330804.0) + 1.0)
    assert r["durum"] == "yeni" and r["kaynak"] is None


def test_pencere_kurali():
    dm = np.arange(1, 101, dtype=float)          # P2.5 = 3.475, P97.5 = 97.525 (doğrusal ara değer)
    hata = np.array([0.0] * 39 + [10.0])         # P97.5 = 6.1
    lo, hi, d = Z.pencere(dm, hata)
    assert d == pytest.approx(np.percentile(hata, 97.5))
    assert lo == pytest.approx(np.percentile(dm, 2.5) - d)
    assert hi == pytest.approx(np.percentile(dm, 97.5) + d)


def test_kimlik_yeniden():
    t = {"sinir": "hayir", "dm0": "hayir", "tek_kanal": "hayir", "kimlik": "evet"}
    assert Z.kimlik_yeniden(t, 530.0, (540.0, 600.0))["kimlik"] == "hayir"
    assert Z.kimlik_yeniden(t, 560.0, (540.0, 600.0))["kimlik"] == "evet"
    assert Z.kimlik_yeniden(t, 560.0, None) == {k: v for k, v in t.items() if k != "kimlik"}
    assert t["kimlik"] == "evet"                 # girdi değişmez


def _lovell():
    try:
        from gercek.lovell_deney import dosyalar
        D = dosyalar()
        return D[0]["tam"] if os.path.isfile(D[0]["tam"]) else None
    except Exception:
        return None


@pytest.mark.skipif(_lovell() is None, reason="Lovell verisi yok")
def test_tuzak_dej_kaydir(tmp_path):
    from cekirdek.zarf import sha256_file
    L = _lovell()
    once = sha256_file(L)
    p = Z.tuzak_dej(L, str(tmp_path / "kay.fil"), 1.0)
    assert sha256_file(L) == once
    b = Z.dosya_bagla(p)
    assert b["durum"] == "yeni" and b["pencere"] is None
    b0 = Z.dosya_bagla(L)
    assert b0["durum"] == "eslesme" and b0["pencere"] is not None
