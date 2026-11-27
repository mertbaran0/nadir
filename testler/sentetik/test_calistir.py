"""Izgara ve çalıştırıcı testleri: Hombal ızgarası 3360 vektör, benzersiz kimlik ve tohum, sil/sakla modları,
kaydedilen hash'ler, silinen vektörün ayarlardan birebir yeniden üretilmesi.
Bağlı: sentetik.calistir, sentetik.uretec, cekirdek.zarf.
"""
import hashlib
import json
import os

import numpy as np

from cekirdek.zarf import payload_digest
from sentetik.ayar import ayar_sozlukten
from sentetik.calistir import izgara_ac, izgara_calistir
from sentetik.uretec import uret

KUCUK_IZGARA = {
    "olcek": {"ad": "t", "n_kanal": 16, "tsamp_s": 1.024e-3, "sure_s": 12.0},
    "ana_tohum": 3,
    "darbe": {"tur": "frb", "dm": [50.0], "genislik_s": [0.01], "snr": [20.0], "ilk_varis_s": 2.0},
    "parazit_secenekleri": [[], [{"tur": "dar", "siddet": 2.0, "oran": 0.1}]],
}


def yaz(tmp_path, izgara):
    p = tmp_path / "izgara.json"
    p.write_text(json.dumps(izgara), encoding="utf-8")
    return str(p)


def test_hombal_grid_size():
    with open("ayarlar/hombal2026.json", encoding="utf-8") as f:
        v = izgara_ac(json.load(f))
    assert len(v) == 3360
    assert len(json.load(open("ayarlar/hombal2026.json", encoding="utf-8"))["parazit_secenekleri"]) == 21


def test_ids_unique_and_seeds_distinct():
    v = izgara_ac(json.load(open("ayarlar/hombal2026.json", encoding="utf-8")))
    assert len({k for k, _ in v}) == len(v)
    assert len({a.ana_tohum for _, a in v}) == len(v)


def test_run_delete_mode_keeps_json_only(tmp_path):
    out = tmp_path / "cikti"
    sonuc = izgara_calistir(yaz(tmp_path, KUCUK_IZGARA), str(out), mod="sil",
                            islev=lambda kimlik, dizin, s: {"kimlik": kimlik, "fil_var": os.path.exists(os.path.join(dizin, "huzme_0.fil"))})
    assert len(sonuc) == 2
    for d in out.iterdir():
        dosyalar = sorted(x.name for x in d.iterdir())
        assert dosyalar == ["gercek.json", "sonuc.json", "uretim.json"]
        assert json.loads((d / "sonuc.json").read_text(encoding="utf-8"))["fil_var"] is True


def test_run_keep_selected(tmp_path):
    out = tmp_path / "cikti"
    ilk = izgara_ac(KUCUK_IZGARA)[0][0]
    izgara_calistir(yaz(tmp_path, KUCUK_IZGARA), str(out), mod="sil", secili={ilk})
    assert (out / ilk / "veri.npz").exists() and (out / ilk / "huzme_0.fil").exists()
    diger = [d for d in out.iterdir() if d.name != ilk][0]
    assert not (diger / "veri.npz").exists()


def test_saved_hashes_match(tmp_path):
    out = tmp_path / "cikti"
    izgara_calistir(yaz(tmp_path, KUCUK_IZGARA), str(out), mod="sakla", sinir=1)
    d = next(out.iterdir())
    u = json.loads((d / "uretim.json").read_text(encoding="utf-8"))
    for ad, sha in u["dosyalar"].items():
        assert hashlib.sha256((d / ad).read_bytes()).hexdigest() == sha


def test_regenerate_identical(tmp_path):
    out = tmp_path / "cikti"
    izgara_calistir(yaz(tmp_path, KUCUK_IZGARA), str(out), mod="sil")
    for d in out.iterdir():
        u = json.loads((d / "uretim.json").read_text(encoding="utf-8"))
        assert payload_digest(uret(ayar_sozlukten(u["ayar"])).veri) == u["veri_ozeti"]
