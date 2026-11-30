# Reproducing the results

Every number in the paper can be checked at two levels.

1. **Quick audit (seconds).** `python araclar/sayi_denetimi.py` re-reads saved outputs in `data/` and compares them with the
   result records in `docs/sonuclar/`. `python araclar/on_kayit_say.py` recounts the pre-registered gates
   (194 gates in 54 pre-registrations at the time of writing).
2. **Recomputation from raw data (hours; some steps on Google Colab).** The table below. Every runner resumes where it
   stopped. Raw data are not in the repository; see the README for sources.

On Windows use `py -I -X utf8 <script>`; elsewhere `python <script>`. Run from the repository root.

| Stage | Result in the paper | Command(s) | Output |
|---|---|---|---|
| 15 | Null worlds and their calibration | `gercek/dunya_deney.py` | `data/gercek/dunya/` |
| 17 | CMS dimuon resonances | `parcacik/deney.py` | `data/parcacik/sonuc/` |
| 18 | Arecibo network, 119/133 | `colab/derin_ag.ipynb` (Colab GPU), then `gercek/derin_ag_analiz.py` | `data/gercek/derin_ag/sonuc.json` |
| 21 | Differential diagnosis (Arecibo) | `gercek/hipotez_frb.py` | `data/gercek/derin_ag/hipotez.json` |
| 28 | Lovell transfer, 19/24 (amendment 1) | `gercek/lovell_deney.py ek1`, then `gercek/lovell_deney.py ek1_asil` | `data/lovell/sonuc_ek1/sonuc.json` |
| 33–34 | Unknown detector on Lovell; mirror search | `colab/lovell_gpu_tek_hucre.py`, `colab/bilinmeyen_lovell_tek_hucre.py`, `gercek/bilinmeyen_lovell_analiz.py sinama`; `gercek/ayna_kontrol.py` | `data/lovell/pencere/` |
| 37 | Lovell diagnosis table | `gercek/lovell_tani.py 3` | `data/lovell/tani/sonuc.json` |
| 40–41 | Frozen network on Lovell, 24/24; certificate | `gercek/lovell_ag.py 6`, `colab/ag_lovell_tek_hucre.py`, `gercek/lovell_ag_analiz.py`; `gercek/oz_kalibrasyon.py` | `data/lovell/ag/` |
| 47–49 | Time core, Breakthrough Listen, event statistic | `gercek/zaman_degisim.py`, `gercek/bl_cadence.py ic`, `gercek/olay_49.py --49b sentetik` | `data/zaman/`, `data/bl_sonuc/`, `data/olay/` |
| 56 | Triage of the false-alarm budget | `gercek/yonetici_frb.py` | `data/yonetici/` |
| 57 | Kepler periodicity, 12/12 | `gercek/periyodiklik_kepler.py` | `data/periyodiklik/` |
| 62 | Network certificate and DM-sideband ruler (Table 1) | `gercek/oz_kalibrasyon_cnn.py` | `data/gercek/oz_kalibrasyon/F1_cnn.json` |
| 63 | Diagnosis against the DM-only baseline | `gercek/yalniz_dm.py` | `data/tani_dm/F6.json` |
| 64 | Leakage on Lovell | `gercek/lovell_sizinti.py` | `data/lovell/sizinti/ozet.json` |
| 65 | Event statistic on 20 control stars | `araclar/f5_kontrol_sec.py`, `gercek/kontrol_yildizlari.py` | `data/f5/sonuc.json` |
| 66 | Block resampling of null worlds | `gercek/blok_yeniden.py` | `data/blok_yeniden/sonuc.json` |
| 68 | Released network weights | `gercek/agirlik_e4.py` | `docs/MODEL_WEIGHTS.md` |
| 70 | Standard tools (FETCH, Heimdall + FETCH) | `gercek/f4_standart.py hazirla`, `colab/f4_standart.py` (Colab GPU), `gercek/f4_standart.py degerlendir` | `data/f4/sonuc.json` |
| 70 (post hoc) | Equal measured false alarms (Appendix Table 4) | `araclar/lovell_esit_yanlis_alarm.py data/f4` | printed table |
| 72 | Standard tools on fresh null worlds (pre-registered) | `gercek/standart_72.py tara`, `topla`, `hazirla`; `colab/standart_72.py`; `gercek/standart_72.py degerlendir` | `data/standart72/sonuc.json` |
| 72 (post hoc) | Threshold sensitivity: random eight-world sets | `gercek/esik_altkume.py` | `data/standart72/esik_altkume.json` |
| 73 | Blind test at 4–8 GHz (pre-registered; alignment gate failed) | `colab/bl_cband.py` (Colab), then `gercek/bl_cband.py` (`esik_dondur`, `degerlendir`) | `data/bl73/esikler.json`, `data/bl73/sonuc.json` |
| 73 (erratum, post hoc) | Day added to the list times; ATel #10675 and Zhang et al. time-since-start alignment | `gercek/bl73_sonradan.py` | `data/bl73/sonradan.json` |
| 74 | Processing ladder (part A, Colab GPU) and negative-DM physical null (part B) | `colab/merdiven_74.py`, then `gercek/merdiven_74.py a`; `gercek/merdiven_74.py b` | `data/merdiven74/a_sonuc.json`, `b_sonuc.json` |
| 74 (post hoc) | Ladder without a classifier (Table 3) | `gercek/merdiven_sonradan.py` | `data/merdiven74/sonradan.json` |

**Second implementations in MATLAB.** Scripts in `matlab/`; their inputs are written by `araclar/*matlab*.py` or by the
runner's `matlab` mode (for example `gercek/f4_standart.py matlab`, then `f4_capraz` in MATLAB). See Appendix Table 3
of the paper for what each check compares.

**Network weights.** `data/model/agirlik_*.npz` (pickle-free; SHA-256 in `docs/MODEL_WEIGHTS.md`). `gercek/ag_numpy.py`
scores images with these weights without PyTorch and reproduces the stored Lovell scores to 1.9 × 10⁻⁶.

**Tests.** `python -m pytest testler` (about 8 minutes with the raw data present; tests that need raw data are skipped
without it).

The Turkish version of this guide (`docs/yeniden-uretim.md`) covers the early stages only.
