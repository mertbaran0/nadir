# Yeniden üretim

Makaledeki her ana sayı iki düzeyde denetlenir:

1. **Hızlı denetim (saniyeler):** `python araclar/sayi_denetimi.py` — kayıtlı çıktılardan sayıları okur, belgelerle karşılaştırır.
2. **Ham veriden yeniden hesaplama (saatler; bir kısmı Colab):** aşağıdaki tablo. Her betik kaldığı yerden devam eder.

Veri: Arecibo FRB 121102 (Aggarwal ve ark. 2021; `data/gercek/acik/`), Lovell (Rajwade ve ark. 2020, Zenodo 10.5281/zenodo.3974768;
`gercek/lovell.py: guvenli_ac` ile `data/lovell/acik/`), CMS iki-muon (`data/parcacik/indirilen/`). Ham veri git'te değildir.

| Dal | Sonuç | Komut | Çıktı | Nerede / süre |
|---|---|---|---|---|
| 10 | Arecibo tarama zinciri | `python gercek/yeniden_uret.py` | `data/gercek/` | yerel, saatler |
| 15 | Sıfır dünyalar | `python gercek/dunya_deney.py` | `data/gercek/dunya/` | yerel, saatler |
| 17 | CMS tümsekleri | `python parcacik/deney.py` | `data/parcacik/sonuc/` | yerel, dakikalar |
| 18 | Arecibo 119/133 (derin ağ) | `colab/derin_ag.ipynb` → `python gercek/derin_ag_analiz.py` | `data/gercek/derin_ag/sonuc.json` | Colab GPU + yerel |
| 21 | Ayırıcı tanı (Arecibo) | `python gercek/hipotez_frb.py` | `data/gercek/derin_ag/hipotez.json` | yerel |
| 28 | Lovell 19/24 (Ek 1) | `python gercek/lovell_deney.py ek1` (ön ölçüm) → `python gercek/lovell_deney.py ek1_asil` | `data/lovell/sonuc_ek1/sonuc.json` | yerel, ~1 saat |
| 30–32 | Bilinmeyen dedektörü Aşama 1–3 (Arecibo) | `python gercek/pencere_disa.py` → `colab/bilinmeyen_a3_tek_hucre.py` → `python gercek/bilinmeyen_a3_analiz.py` | `data/gercek/pencere/analiz_a3_*.json` | yerel + Colab |
| 33 | Bilinmeyen dedektörü Lovell | `colab/lovell_gpu_tek_hucre.py` → `colab/bilinmeyen_lovell_tek_hucre.py` → `python gercek/bilinmeyen_lovell_analiz.py on` / `sinama` | `data/lovell/pencere/analiz_*.json` | Colab GPU (~25 dk) + yerel |
| 34 | Ayna arama | `python gercek/ayna_kontrol.py` | `data/lovell/pencere/ayna.json` | yerel, ~25 dk |
| 36 | Arecibo tanı tablosu | `python araclar/tani_tablosu.py` | `moduller/rf/tani_olabilirlik.json` | yerel, saniyeler |
| 37 | Lovell tanı kalibrasyonu | `python gercek/lovell_tani.py 3` | `data/lovell/tani/sonuc.json`, `moduller/rf/tani_olabilirlik_lovell.json` | yerel, ~2 saat |
| 40 | Lovell öğrenen ağ 24/24 | `python gercek/lovell_ag.py 6` → `colab/ag_lovell_tek_hucre.py` → `python gercek/lovell_ag_analiz.py` | `data/lovell/ag/sonuc.json` | yerel ~1.5 sa (6 işçi) + Colab GPU |

Çapraz doğrulama (MATLAB): `matlab/` altındaki betikler; girdileri `araclar/*matlab*.py` üretir (ör. 38. dal:
`python araclar/gram_matlab_icin.py` → MATLAB'da `gram_svd_dogrulama`).

Testler: `python -m pytest testler` (tam takım ~15–30 dk; matris kitaplığı iş parçacığını 2 ile sınırlamak önerilir).
