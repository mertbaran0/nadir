"""76. dal testleri: zincirin başı (A0 tanıma + tür profili + okuyucu geometrisi + A1 SHA kilidi). Gerçek Lovell dosyası
varsa onunla, yoksa yalnız tuzaklarla sınar. Bağlı: gercek.zincir_bas, gercek.lovell_deney."""
import json
import os
import struct
import sys

import pytest

KOK = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, KOK)

from gercek import zincir_bas as Z  # noqa: E402


def _lovell():
    try:
        from gercek.lovell_deney import dosyalar
        D = dosyalar()
        return D[0]["tam"] if D and os.path.isfile(D[0]["tam"]) else None
    except Exception:
        return None


LOVELL = _lovell()
gerek = pytest.mark.skipif(LOVELL is None, reason="Lovell verisi yok")


def test_rastgele_fil_islenmez(tmp_path):
    p = tmp_path / "rastgele.fil"
    p.write_bytes(os.urandom(50000))
    k = Z.kabul(str(p))
    assert k["kabul"] is False and k["neden"].startswith("bilinmiyor")


def test_json_islenmez(tmp_path):
    p = tmp_path / "a.json"
    p.write_text(json.dumps({"a": 1}))
    assert Z.kabul(str(p))["kabul"] is False


@gerek
def test_lovell_kabul_ve_kaynak_adi():
    k = Z.kabul(LOVELL)
    assert k["kabul"] is True, k
    assert k["modul"] == "rf"
    assert not any(v[1] == "celiskili" for v in k["profil"]["alanlar"].values())
    assert k["profil"]["alanlar"]["source_name"][0] == "J0532+3305"
    assert k["profil"]["alanlar"]["source_name"][1] == "belgelenmis"
    assert k["geometri"]["uyumlu"] is True
    assert len(k["sha256"]) == 64


@gerek
def test_nchans_bozuk_kopya_celiskili(tmp_path):
    p = tmp_path / "bozuk.fil"
    Z.tuzak_nchans(LOVELL, str(p), 801)
    k = Z.kabul(str(p))
    assert k["kabul"] is False and "celiskili" in k["neden"], k


@gerek
def test_tuzak_orijinale_dokunmaz(tmp_path):
    from cekirdek.zarf import sha256_file
    once = sha256_file(LOVELL)
    Z.tuzak_nchans(LOVELL, str(tmp_path / "b.fil"), 801)
    assert sha256_file(LOVELL) == once


def test_geometri_karsilastirma():
    alan = {"tsamp": (0.000256, "belgelenmis", ""), "fch1": (1732.0, "belgelenmis", ""),
            "foff": (-0.5, "belgelenmis", ""), "nchans": (800, "dogrulanmis", "")}
    f = [1732.0 - 0.5 * i for i in range(800)]
    assert Z.geometri_uyumu(alan, 0.000256, f)["uyumlu"] is True
    assert Z.geometri_uyumu(alan, 0.000512, f)["uyumlu"] is False
    assert Z.geometri_uyumu(alan, 0.000256, f[:799])["uyumlu"] is False


def test_kilit_degisirse_yakalar(tmp_path):
    p = tmp_path / "x.bin"
    p.write_bytes(b"abc")
    k = Z.kilit(str(p))
    assert Z.kilit_ayni(str(p), k) is True
    p.write_bytes(b"abd")
    assert Z.kilit_ayni(str(p), k) is False


def test_karsilastir_aday_listesi():
    a = [{"t_s": 1.0, "dm": 557.0, "snr": 8.0, "karar": "H1", "kova": "K3"}]
    assert Z.ayni_adaylar(a, [dict(a[0])]) is True
    assert Z.ayni_adaylar(a, [dict(a[0], snr=8.1)]) is False
    assert Z.ayni_adaylar(a, []) is False
