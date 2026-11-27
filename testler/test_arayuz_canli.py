"""Canlı tarama ve renkli görüntü testleri: RGB PNG geçerli ve renk tablosu monoton parlaklıkta; bir parça işlenince
ham/temiz/bileşen/DM–zaman resimleri, aday listesi ve korunum farkı (ham = temiz + bileşen) döner; sıfır dünya kopyasında
(gercek.dunya permütasyonu) dispers darbe toplanamaz; SSE biçimi."""
import json
import zlib

import numpy as np
import pytest

from arayuz import canli
from arayuz.renk import LUT, rgb_png


def test_rgb_png():
    b = rgb_png(np.random.default_rng(0).normal(size=(20, 30)))
    assert b[:8] == b"\x89PNG\r\n\x1a\n" and b[12:16] == b"IHDR" and b[25] == 2     # renk türü 2 = RGB
    ham = zlib.decompress(b[b.index(b"IDAT") + 4:b.index(b"IEND") - 8])
    assert len(ham) == 20 * (1 + 30 * 3)
    lum = LUT @ np.array([0.2126, 0.7152, 0.0722])
    assert lum.shape == (256,) and np.all(np.diff(lum) > -1.0)                    # karanlıktan aydınlığa


def test_parca_isle_sentetik(tmp_path):
    from gercek.kesit import EklenenDarbe, darbe_ekle
    from moduller.rf.modul import RFGeometri
    from sentetik.ayar import Olcek, VektorAyari
    from sentetik.sigproc import fil_yaz, nicemle
    from sentetik.uretec import uret
    o = Olcek("a", 64, 8.192e-05, 20.0, f_ust_mhz=1780.78125, f_alt_mhz=980.78125)
    u8, _ = nicemle(uret(VektorAyari(o, 8)).veri[0])
    u8[53:] = 0
    yol = str(tmp_path / "puppi_57644_x.fil")
    fil_yaz(yol, u8, {"nchans": 64, "nbits": 8, "nifs": 1, "tsamp": o.tsamp_s, "fch1": o.fch1_mhz,
                      "foff": o.foff_mhz, "tstart": 57644.0})
    from moduller.rf.okuyucu import FilDosyasi
    d = FilDosyasi(yol)
    s = canli.parca_isle(d, 0, esik=6.0)
    for k in ("ham_png", "temiz_png", "dmt_png"):
        assert s[k].startswith("data:image/png;base64,")
    assert s["t0"] == 0.0 and s["t1"] > 7.9 and isinstance(s["adaylar"], list)
    assert s["bilesen_png"].startswith("data:image/png;base64,")
    assert s["korunum_hata"] < 1e-9 and s["dunya"] is None                          # ham = temiz + bileşen


def _darbeli_fil(tmp_path, dm=565.0, t_s=2.0):
    """Gürültü + güçlü dispers darbe (t ≈ 2 s, bandın tepesinde) içeren küçük .fil dosyası."""
    from sentetik.fizik import dm_gecikme_s
    from sentetik.sigproc import fil_yaz
    from moduller.rf.okuyucu import FilDosyasi
    n_k, ts, n = 64, 8.192e-05, int(10.0 / 8.192e-05)
    fch1, foff = 1780.78125, -12.5
    f = fch1 + foff * np.arange(n_k)
    rng = np.random.default_rng(1)
    x = rng.normal(100.0, 10.0, size=(n_k, n))
    gec = dm_gecikme_s(dm, f, f[0])
    for c in range(53):
        b = int((t_s + gec[c]) / ts)
        x[c, b:b + 40] += 45.0
    u8 = np.clip(np.round(x), 0, 255).astype(np.uint8)
    u8[53:] = 0
    yol = str(tmp_path / "puppi_57645_d.fil")
    fil_yaz(yol, u8, {"nchans": n_k, "nbits": 8, "nifs": 1, "tsamp": ts, "fch1": fch1, "foff": foff, "tstart": 57645.0})
    return FilDosyasi(yol)


def test_sifir_dunya_darbeyi_dagitir(tmp_path):
    d = _darbeli_fil(tmp_path)
    g = canli.parca_isle(d, 0, esik=6.0)
    s = canli.parca_isle(d, 0, esik=6.0, dunya=21)
    yakin = lambda r: max([a["snr"] for a in r["adaylar"] if abs(a["t_s"] - 2.0) < 0.1 and 540 <= a["dm"] <= 600] or [0.0])
    assert yakin(g) > 15.0                         # gerçek parçada darbe doğru DM'de bulunur
    assert yakin(s) < 0.5 * yakin(g)               # sıfır dünyada (d21) toplanamaz
    assert s["dunya"] == 21 and s["korunum_hata"] < 1e-9
    assert s["ham_png"] != g["ham_png"]            # kanallar gerçekten yer değiştirdi


def test_sifir_dunya_gecersiz_kimlik(tmp_path):
    d = _darbeli_fil(tmp_path)
    with pytest.raises(ValueError):
        canli.parca_isle(d, 0, dunya=999)


def test_sse():
    m = canli.sse("parca", {"a": 1})
    assert m.startswith(b"event: parca\ndata: ") and m.endswith(b"\n\n")
    assert json.loads(m.split(b"data: ")[1]) == {"a": 1}


def test_parca_isle_canli_puan(tmp_path):
    """Öğrenen puanlayıcı verilirse en güçlü 'puanla' aday puanlanır; kalanlar açıkça puanlanmadı (None) olur."""
    from testler.test_ogrenen_gercek import _canli_pk
    d = _darbeli_fil(tmp_path, t_s=4.0)          # 5 s'lik özellik kesiti dosyaya sığsın
    s = canli.parca_isle(d, 0, esik=5.0, puanlayici=_canli_pk(), puanla=1)
    assert s["adaylar"], "darbe aday olmalı"
    en = s["adaylar"][0]
    assert en["kova"] in ("aday", "bilinen", "BILINMIYOR") and 0.0 <= en["p_gercek"] <= 1.0
    assert all(a["kova"] is None for a in s["adaylar"][1:])
    assert s["puanlayici"]["model"] == "test"
    d2 = _darbeli_fil(tmp_path / "k", t_s=1.0) if (tmp_path / "k").mkdir() is None else None
    k = canli.parca_isle(d2, 0, esik=5.0, puanlayici=_canli_pk(), puanla=1)
    assert k["adaylar"][0]["kova"] == "kenar"        # kesit sığmıyorsa açıkça "kenar" (sessizce atılmaz)
    s0 = canli.parca_isle(d, 0, esik=5.0)
    assert all("kova" not in a for a in s0["adaylar"]) and s0["puanlayici"] is None


def test_canli_varsayilan_asimetrik():
    import os
    from gercek import ogrenen_puanlayici as op
    if not os.path.isfile(os.path.join(op.CIKTI, "model_sina_57645.json")):
        pytest.skip("kayıtlı model yok")
    pk = op.canli_puanlayici("57645")
    assert pk["asimetrik"] is True and pk["paket"]["acik_kume"].tavan is not None


def test_tani_ingilizce_gorunum():
    """Arayüz, çekirdeğin Türkçe tanı çıktısını değiştirmeden İngilizce bir kopyasını gösterir."""
    from arayuz.canli import tani_en
    d = {"karar": "H4", "testler": {"dm0": "evet", "kimlik": "hayir"},
         "dislama": [{"hipotez": "H1", "ad": "gerçek darbe", "sonsal": 0.01,
                      "neden": "dm0 = evet (olabilirlik 0.41, en yüksek 0.90); kimlik = hayir (olabilirlik 0.04, en yüksek 0.83)"}]}
    e = tani_en(d)
    assert e["testler"] == {"dm0": "yes", "kimlik": "no"}
    assert e["dislama"][0]["ad"] == "real burst"
    assert e["dislama"][0]["neden"] == "dm0 = yes (likelihood 0.41, highest 0.90); kimlik = no (likelihood 0.04, highest 0.83)"
    assert d["testler"]["dm0"] == "evet"                     # özgün sözlük değişmez
    assert tani_en(None) is None
