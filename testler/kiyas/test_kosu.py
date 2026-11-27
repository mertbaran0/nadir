"""Kıyas koşusu: küçük ızgarada CSV satır sayısı doğru, ikinci çağrı hiçbir şeyi yeniden koşmaz, filtreler çalışır.
Bağlı: kiyas.kosu.
"""
import csv
import json

from kiyas.kosu import izgara_kos

IZGARA = {
    "olcek": {"ad": "t", "n_kanal": 16, "tsamp_s": 1.024e-3, "sure_s": 8.0},
    "ana_tohum": 5,
    "darbe": {"tur": "dizi", "dm": [50.0, 300.0], "genislik_s": [0.02], "snr": [20.0],
              "periyot_s": 3.0, "sayi": 2, "ilk_varis_s": 1.0},
    "parazit_secenekleri": [[{"tur": "genis", "siddet": 2.0, "oran": 0.05}]],
}
Y = ["ham", "zdmf", "rf_korumali"]


def test_rows_and_resume(tmp_path):
    p = tmp_path / "iz.json"
    p.write_text(json.dumps(IZGARA), encoding="utf-8")
    csv_yol = tmp_path / "sonuclar.csv"
    n = izgara_kos(str(p), str(csv_yol), yontemler=Y, isci=1)
    assert n == 2
    satirlar = list(csv.DictReader(open(csv_yol, encoding="utf-8")))
    assert len(satirlar) == 2 * 2 * len(Y)
    assert {"kimlik", "dm", "w_ms", "snr_istenen", "parazit", "yontem", "darbe", "snr_ref", "snr",
            "sure_s", "kalan_parazit"} <= set(satirlar[0])
    assert izgara_kos(str(p), str(csv_yol), yontemler=Y, isci=1) == 0
    assert len(list(csv.DictReader(open(csv_yol, encoding="utf-8")))) == len(satirlar)


def test_filter(tmp_path):
    p = tmp_path / "iz.json"
    p.write_text(json.dumps(IZGARA), encoding="utf-8")
    assert izgara_kos(str(p), str(tmp_path / "s.csv"), yontemler=["ham"], isci=1, dm=[50.0]) == 1


def test_adding_method_later_runs_only_missing(tmp_path):
    p = tmp_path / "iz.json"
    p.write_text(json.dumps(IZGARA), encoding="utf-8")
    c = tmp_path / "s.csv"
    izgara_kos(str(p), str(c), yontemler=["ham"], isci=1)
    assert izgara_kos(str(p), str(c), yontemler=["ham", "zdmf"], isci=1) == 2
    r = list(csv.DictReader(open(c, encoding="utf-8")))
    assert sorted({x["yontem"] for x in r}) == ["ham", "zdmf"] and len(r) == 2 * 2 * 2
