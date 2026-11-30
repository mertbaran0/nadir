# Pre-registration gates (English record)

English translation of `docs/makale/on_kayit_kaydi.md` (Appendix Table 2 of the paper). Each row is one quantitative
gate from a pre-registration in `docs/superpowers/specs/`, committed before its result was seen. "Commit" is the commit that
first added the pre-registration in the author's development repository (dates are month-day in 2026). That history also
holds private notes and is not public, so for stages up to 71 the order of pre-registration and result cannot be verified
from this package alone. From stage 72 on, each pre-registration was also pushed to the public repository before its run. Results and verdicts are
copied from the record file in `docs/sonuclar/`. The pre-registrations and records themselves are in Turkish; this table is
the English index to them. Counts are reproduced by `python araclar/on_kayit_say.py` (which reads the Turkish file).

Verdict: **held**; **failed**; **margin** = held at the margin (P between 0.01 and 0.02); **partly**; **stopped** = the
development run showed the design was inadequate, the test run was not executed and its held-out data stayed unused.
Descriptive and non-pre-registered analyses are not counted.

**Count (30 November 2026):** 194 gates in 54 pre-registrations; 136 held, 55 failed, 2 held at the margin, 1 partly; 4 further
gates stopped (not counted). Of the 32 pre-registration files, 7 contain no quantitative gate, and 1 (identity–sideband)
declares itself exploratory.

| Stage | Pre-registration (commit, date) | Gate | Result | Verdict | Record |
|---|---|---|---|---|---|
| 11 | floor race (9e8678b, 11-09) | criteria 1 and 2 together (choice of cleaning method) | no method passed both; low-rank cleaning passed criterion 1 | failed | zemin_yarisi.md |
| 7 | signature scanner (5823869, 11-09) | macro-F1 ≥ 0.90 | 0.998 | held | imza_tarayici.md |
| 7 | signature scanner | ECE ≤ 0.05 | 0.003 | held | imza_tarayici.md |
| 7 | signature scanner | open-set AUROC ≥ 0.85 | 0.976 | held | imza_tarayici.md |
| 7 | signature scanner | in the pipeline close to or better than the rule-based scorer | 119/166 vs 128/166 | partly | imza_tarayici.md |
| 12 | low-rank cleaning (058e70c, 11-10) | H1 low-rank cleaning > zero-DM matched filter (P < 0.01) | 296 vs 51 of 400; P = 1.8e-74 | held | svd_prizma.md |
| 12 | low-rank cleaning | H2 low-rank + zero-DM > low-rank alone | P = 1.0 | failed | svd_prizma.md |
| 12 | low-rank cleaning + classifier (ea675f9, 11-10) | H3 low-rank + classifier > zero-DM + classifier (P < 0.05) | P = 0.005 | held | svd_siniflandirici.md |
| 12 | low-rank cleaning + classifier | H4 low-rank + classifier > low-rank with S/N only | P = 2.4e-4 | held | svd_siniflandirici.md |
| 13 | candidate validation (a1542e8, 11-10) | D1 number of consistent candidates, P < 1e-3 | P ≈ 7e-15 | held | svd_dogrulama.md |
| 8 | first real data (1fb80ef, 11-09) | recovery ≥ 80% at ≤ 1 false alarm/h, above raw and zero-DM | 2–5% | failed | frb121102.md |
| 8 | candidate classifier (c6332fc, 11-09) | recovery ≥ 50% and clearly above 5% | 80/133 = 60% | held | frb121102.md |
| 14 | case file (878e04d, 11-10) | H5 precision of 'real' ≥ 0.95 | 0.852 | failed | dava_dosyasi.md |
| 14 | case file | H5 fraction 'real' among catalogued bursts ≥ 0.30 | 0.78 | held | dava_dosyasi.md |
| 14 | case file v2 (700f945, 11-10) | H6 balanced precision ≥ 0.95 | 0.948 | failed | dava_dosyasi_v2_yorum.md |
| 14 | case file v2 | H6 TPR ≥ 0.30 | 0.15 | failed | dava_dosyasi_v2_yorum.md |
| 15 | triage ceiling (cb9b89b, 11-10) | decision rule: oracle gain ≥ 5 bursts → design a manager experiment | +5 | held | triyaj_tavan.md |
| 15 | null worlds (2ea2fcd, 11-10) | S1 leakage ≤ 4/80 | 2 | held | sifir_dunyalar.md |
| 15 | null worlds | S2a time-reversal ratio 0.85–1.18 and P ≥ 0.01 | ratio 1.19 | failed | sifir_dunyalar.md |
| 15 | null worlds, amendment 1 | T1 leakage at S/N 15 in the first control ≥ 50% (prediction) | 15/40 | failed | sifir_dunyalar.md |
| 15 | null worlds, amendment 1 | S1′ leakage ≤ 4/80 | 3 | held | sifir_dunyalar.md |
| 15 | null worlds, amendment 1 | S2a′ ratio 0.85–1.18 and P ≥ 0.01 | 1.04; P = 1.0 | held | sifir_dunyalar.md |
| 15 | null worlds | S3 calibration threshold/control worlds (P ≥ 0.01) | 0.97 vs 0.94 per h; P = 1.0 | held | sifir_dunyalar.md |
| 15 | null worlds | S4 q ≤ 0.05 in control worlds ≤ 1 | 0 | held | sifir_dunyalar.md |
| 15 | null worlds | H7 new > previous classifier (same world threshold) | P = 0.0037 (not claimed under the amendment's rule) | failed | sifir_dunyalar.md |
| 15 | null worlds | H9 previous classifier has a blind spot | none | failed | sifir_dunyalar_yorum.md |
| 16 | independent list (f4826e5, 11-11) | time-alignment residual MAD ≤ 10 ms | ~22 ms | failed | bagimsiz_liste.md |
| 17 | particle (df7b5a4, 11-11) | H10 J/ψ, Υ(1S), Z found and correctly matched | 5 resonances, ≤ 0.4% | held | parcacik.md |
| 17 | particle | K1 fresh event-mixing worlds (binomial) | 5/40; P = 0.048 | held | parcacik.md |
| 17 | particle | K2 bumps in same-sign pairs ≤ 1 | 0 | held | parcacik.md |
| 18 | deep network (718aa5b, 11-11) | H12 CNN > MLP (McNemar, one-sided) | 119 vs 105; P = 7e-4 | held | derin_ag.md |
| 18 | deep network | S5 calibration threshold/control worlds | 0.97 vs 1.34 per h; P = 0.27 | held | derin_ag.md |
| 21 | hypothesis generator (a0e5dfe, 11-12) | V1 real → H1 ≥ 80% | 93% (111/119) | held | hipotez.md |
| 21 | hypothesis generator | V2 null world → H1 ≤ 20% | 30% | failed | hipotez.md |
| 21 | hypothesis generator | V3 known artefact → H3 | H2 | failed | hipotez.md |
| 23 | learned scorer (bea3309, 11-12) | K1 learned > rule; ratio ≥ R_min | 91 vs 65; P = 2e-5 | held | ogrenen_puanlayici.md |
| 23 | learned scorer | K2 ECE ≤ 0.030 | 0.012 | held | ogrenen_puanlayici.md |
| 23 | learned scorer | K3 UNKNOWN in control ≤ 0.016 | 0.002 | held | ogrenen_puanlayici.md |
| 23 | learned scorer | K4 false-alarm rate threshold/control | P = 0.87 | held | ogrenen_puanlayici.md |
| 23 | learned scorer, amendment | E1 safety in control ≤ 1 | 0/1391 | held | ogrenen_puanlayici.md |
| 23 | learned scorer, amendment | E2 no loss (≥ 91) | 91 | held | ogrenen_puanlayici.md |
| 23 | learned scorer, amendment | E3 K3 and K4 preserved | both | held | ogrenen_puanlayici.md |
| 28 | Lovell validation (d4bd00c, 11-12) | L1 recovery ≥ 0.306 | 13/24 | held | lovell.md |
| 28 | Lovell validation | L2 calibration transfers (P ≥ 0.01) | P = 0.014 | margin | lovell.md |
| 28 | Lovell validation, amendment 1 | E1 new rule > first (McNemar, one-sided) | 19 vs 13; P = 0.016 | held | lovell.md |
| 28 | Lovell validation, amendment 1 | E2 recovery ≥ 0.409 | 19/24 | held | lovell.md |
| 28 | Lovell validation, amendment 1 | E3 calibration transfers | P = 0.36 | held | lovell.md |
| 30 | unknown detector, stage 1 (c33f357, 11-12) | N1 calibration | P = 0.82 | held | bilinmeyen_asama1.md |
| 30 | unknown detector, stage 1 | N2 catalogue ≥ 0.020 | 0.027 | held | bilinmeyen_asama1.md |
| 30 | unknown detector, stage 1 | N3a unknown types ≥ 0.212 | 0.269 | held | bilinmeyen_asama1.md |
| 30 | unknown detector, stage 1 | N3b catches what the search misses | 3 vs 17 | failed | bilinmeyen_asama1.md |
| 30 | unknown detector, stage 2 (79272f3, 11-12) | N1 calibration | test run not executed (design inadequate in development) | stopped | stage-2 pre-registration |
| 30 | unknown detector, stage 2 | N2 catalogue windows | not executed (development 0/56) | stopped | stage-2 pre-registration |
| 30 | unknown detector, stage 2 | N3a unknown types | not executed (development autoencoder 3/160) | stopped | stage-2 pre-registration |
| 30 | unknown detector, stage 2 | N3b what the search misses | not executed | stopped | stage-2 pre-registration |
| 30 | unknown detector, stage 3 (c1ed40b, 11-13) | N1 calibration | P = 0.016 | margin | bilinmeyen_asama3.md |
| 30 | unknown detector, stage 3 | N3a ≥ 0.523 | 0.34 | failed | bilinmeyen_asama3.md |
| 30 | unknown detector, stage 3 | N3b | 28 vs 78 | failed | bilinmeyen_asama3.md |
| 33 | unknown detector, Lovell (086965e, 11-13) | N1 calibration | P = 1.0 | held | bilinmeyen_lovell.md |
| 33 | unknown detector, Lovell | N3a ≥ 0.858 | 0.756 | failed | bilinmeyen_lovell.md |
| 33 | unknown detector, Lovell | N3b | 39 vs 39; P = 0.55 | failed | bilinmeyen_lovell.md |
| 33 | unknown detector, Lovell | N3c reversed sweep | 40 vs 1; P = 1.8e-12 | held | bilinmeyen_lovell.md |
| 34 | mirror search (bb16254, 11-18) | A1 mirror search ≥ 36/40 | 40/40 | held | ayna_arama.md |
| 37 | Lovell diagnosis (b5b6dc9, 11-18) | T1 real → H1 ≥ 0.80 | 25/25 | held | lovell_tani.md |
| 37 | Lovell diagnosis | T2 null world → H1 ≤ 0.20 | 0.165 | held | lovell_tani.md |
| 37 | Lovell diagnosis | safety valve: difference in zero-DM 'yes' fraction ≥ 0.10 (otherwise the test is redefined) | 0.40 vs 0.91 | held | lovell_tani.md |
| 40 | network on Lovell (6bddde0, 11-19) | K1 (frozen) ≥ 19/24 | 24/24 | held | lovell_ag.md |
| 40 | network on Lovell | K2 (frozen) calibration | P = 0.009 | failed | lovell_ag.md |
| 40 | network on Lovell | K3 (retrained) K1 | 8/24 | failed | lovell_ag.md |
| 40 | network on Lovell | K3 (retrained) K2 | P = 0.23 | held | lovell_ag.md |
| 41 | self-calibration (14b0269, 11-19) | S1 Arecibo: the system flags the problem without P and the ruler intersects the interval (retrospective) | certificate valid; ruler consistent | failed | oz_kalibrasyon.md |
| 41 | self-calibration | S2 Lovell: interval covers the rate in worlds d25–d32 | interval; 0–7.93 contains 2.01 per h (low power) | held | oz_kalibrasyon.md |
| 41 | self-calibration | S3 synthetic: valid, no family dropped, intervals cover 1 per h | valid; C 0–3.5, R 0.28–62.7 (low power) | held | oz_kalibrasyon.md |
| 41 | self-calibration | S4 corrupted family dropped by the leakage test, others kept | corrupted family dropped | held | oz_kalibrasyon.md |
| 42 | residual inspection (6047fcb, 11-19) | M1 null against null: KS P ≥ 0.01 and flagged tiles ≤ 3/20 | KS P 0.078; 0/20 | held | kalinti_muayenesi.md |
| 42 | residual inspection | M2 power: sky pool ≥ 0.5 and interference localisation ≥ 0.8 (each) | 0.72; narrow tone 0.70, broadband 1.00 | failed | kalinti_muayenesi.md |
| 42 | residual inspection | M3 diagnosis accuracy ≥ 0.6 | 19/94 = 0.20 | failed | kalinti_muayenesi.md |
| 42 | residual inspection | M4 reversed type: wrongly confident ≤ 0.2 and UNKNOWN reversed > library | 0/14; 0.024 > 0.021 (weak) | held | kalinti_muayenesi.md |
| 43 | periodicity (e0374f1, 11-20) | P1 null series: fraction with P < 0.05 ≤ 0.08 and KS P ≥ 0.01 | 0.09; KS 2e-8 | failed | periyodiklik.md |
| 43 | periodicity | P2 train detection ≥ 0.8 | 0.50 | failed | periyodiklik.md |
| 43 | periodicity | P3 'periodic' for a single pulse ≤ 0.1 and 'single pulse' for a train ≤ 0.1 | 0.14; 0.00 | failed | periyodiklik.md |
| 43 | periodicity | P4 conservation ≤ 1e-9 | 1.8e-15 | held | periyodiklik.md |
| 43 | periodicity | P5 null-world leakage (≥ 0.9) and instrument preservation (KS P ≥ 0.01) | 0.18; KS 2e-8 | failed | periyodiklik.md |
| 43 | periodicity | P6 Lovell: Crab period in ≥ 3/4 files | 0/4 (50-Hz mains harmonics found); the files do not point at the Crab | failed | periyodiklik.md |
| 43b | periodicity, second version (e967523, 11-20) | P1 null: fraction with P < 0.05 ≤ 0.08 and KS P ≥ 0.01 | 0.175; KS 4e-6 | failed | periyodiklik.md |
| 43b | periodicity, second version | P2 train detection ≥ 0.8 | 0.57 | failed | periyodiklik.md |
| 43b | periodicity, second version | P3 'periodic' for a single pulse ≤ 0.1 and 'single pulse' for a train ≤ 0.1 | 0.16; 0.00 | failed | periyodiklik.md |
| 43b | periodicity, second version | P4 conservation ≤ 1e-9 | 1.8e-15 | held | periyodiklik.md |
| 43b | periodicity, second version | P5 null-world leakage (≥ 0.9) and instrument preservation (KS P ≥ 0.01) | 0.58; KS 1.00 | failed | periyodiklik.md |
| 43b | periodicity, second version | P6b Lovell blind 8 files: Crab ≥ 6/8 | 0/8 (the Crab is absent from the input even at its known period and DM) | failed | periyodiklik.md |
| 44 | idea engine (da6e094, 11-20) | F1 acceptance in null regions ≤ 0.10 | 0.04 | held | fikir_motoru.md |
| 44 | idea engine | F2 blinded rediscovery (rule engine) ≥ 0.6 | 0.50 | failed | fikir_motoru.md |
| 44 | idea engine | F3 rule − random ≥ 0.15 | 0.50 − 0.49 | failed | fikir_motoru.md |
| 44 | idea engine | F4 acceptance of sky templates in interference ≤ 0.10 | 0.20 | failed | fikir_motoru.md |
| 44 | idea engine | F5 conservation ≤ 1e-9 | 8.9e-16 | held | fikir_motoru.md |
| 44c | idea engine, full test (ec389e1, 11-21) | G1 any acceptance in null regions ≤ 0.10 | 0.04 | held | fikir_motoru.md |
| 44c | idea engine, full test | G2 correct template in the full test ≥ 0.8 | 0.95 | held | fikir_motoru.md |
| 44c | idea engine, full test | G3 acceptance in interference ≤ 0.10 | 0.025 | held | fikir_motoru.md |
| 44c | idea engine, full test | G4 conservation ≤ 1e-9 | 8.9e-16 | held | fikir_motoru.md |
| 44b | idea engine, budget (b5d9879, 11-23) | B1 gain ranking ≥ 0.8 and gain ranking − random ≥ 0.15 | 0.9875 − 0.498 | held | fikir_motoru.md |
| 44b | idea engine, budget | B2 acceptance in null ≤ 0.10 | 0.06 | held | fikir_motoru.md |
| 44b | idea engine, budget | B3 acceptance in interference ≤ 0.10 | 0.05 | held | fikir_motoru.md |
| 44b | idea engine, budget | B4 language model − random ≥ 0.15 | 0.9625 − 0.498 | held | fikir_motoru.md |
| 44b | idea engine, budget | B5 valid answers ≥ 0.9 | 1.00 | held | fikir_motoru.md |
| 44b | idea engine, budget | B6 conservation ≤ 1e-9 | 8.9e-16 | held | fikir_motoru.md |
| 45 | catalogue profile (e7aa5c0, 11-23) | K1 radio binding equals the reference matcher | 20/20 | held | katalog_profil.md |
| 45 | catalogue profile | K2 particle binding equals the reference matcher | 4/4 | held | katalog_profil.md |
| 45 | catalogue profile | K3 chance expectation / matches ≤ 0.05 | 0.051 | failed | katalog_profil.md |
| 45 | catalogue profile | K4 provenance hashes and file immutability | 100% | held | katalog_profil.md |
| 45 | catalogue profile | T1 no conflict in real data, CMS masses verified | 4/4 | held | katalog_profil.md |
| 45 | catalogue profile | T2 conflict detection ≥ 0.95, false ≤ 0.05 | 1.00 / 0.00 | held | katalog_profil.md |
| 45 | catalogue profile | T3 unrecognised input → unknown | 50/50 | held | katalog_profil.md |
| 46a | buckets and FDR (0bb1fa7, 11-23) | Q1 family-wise null rejection ≤ 0.10 | 0.00 | held | kovalar_terfi.md |
| 46a | buckets and FDR | Q2 FDR ≤ 0.10 | 0.00 | held | kovalar_terfi.md |
| 46a | buckets and FDR | Q3 power ≥ 0.80 | 0.873 | held | kovalar_terfi.md |
| 46a | buckets and FDR | Q4 correct template ≥ 0.80 | 0.989 | held | kovalar_terfi.md |
| 46b | promotion (ddcca47, 11-23) | P1 proposals in null campaigns ≤ 0.10 | 0.00 | held | kovalar_terfi.md |
| 46b | promotion | P2 proposal purity ≥ 0.8, ≥ 0.5 of new-type sweeps | 1.00, 26/27 | held | kovalar_terfi.md |
| 46b | promotion | P3 promoted template recovers new type ≥ 0.8, null ≤ 0.10 | 0.75, 0.05 | failed | kovalar_terfi.md |
| 46b | promotion | P4 earlier decisions preserved ≥ 0.9 | 1.00 | held | kovalar_terfi.md |
| 46b | promotion | P5 conservation ≤ 1e-9 | 8.9e-16 | held | kovalar_terfi.md |
| 47a | time core (84c2b84, 11-24) | Z1 family-wise null rejection ≤ 0.13 | 0.100 | held | zaman_degisim.md |
| 47a | time core | Z2 FDR ≤ 0.12 | 0.076 | held | zaman_degisim.md |
| 47a | time core | Z3 step power ≥ 0.8, change epoch ≥ 0.8 | 0.888, 0.956 | held | zaman_degisim.md |
| 47a | time core | Z4 correct shape ≥ 0.80 | 0.554 | failed | zaman_degisim.md |
| 47a | time core | Z5 injections into real Lovell data ≥ 0.8 | appearing 0.76/0.74, level 0.53/0.57 | failed | zaman_degisim.md |
| 47a | time core | Z6 conservation ≤ 1e-9 | 5.6e-17 | held | zaman_degisim.md |
| 47c | light curve (9b18138, 11-24) | C1 two highest quarters ⊂ {Q8, Q16, Q17} | Q17, Q1 | failed | zaman_degisim.md |
| 47c | light curve | C2 dip occupancy P ≤ 0.05 | 0.387 | failed | zaman_degisim.md |
| 47c | light curve | C3 centroid control P > 0.05, peak differs | 1.0 (uninformative) | held | zaman_degisim.md |
| 47c | light curve | C4 conservation ≤ 1e-9 | 5.8e-11 | held | zaman_degisim.md |
| 47b | on–off cadence (73a5e00, 11-24) | V1 Voyager carrier rejected and attributed to the target | bands 1288–1289, z ≈ 26 | held | zaman_degisim.md |
| 47b | on–off cadence | V2 rejections outside window/DC ≤ 2 | 0 | held | zaman_degisim.md |
| 47b | on–off cadence | V3 detection of on-source injections ≥ 0.80 | 0.00 | failed | zaman_degisim.md |
| 47b | on–off cadence | V4 injections in every scan attributed to target ≤ 0.10, not DC | 0.00 (uninformative) | held | zaman_degisim.md |
| 47b | on–off cadence | V5 conservation ≤ 1e-9 | 0 | held | zaman_degisim.md |
| 57 | periodicity, Kepler (7606339, 11-25) | K1 correct period for ≥ 10 of 12 Kepler planets | 12/12 | held | periyodiklik.md |
| 57 | periodicity, Kepler | K2 conservation ≤ 1e-9 | 3.5e-18 | held | periyodiklik.md |
| 56 | triage manager (0a934c5, 11-25) | Y1 calibration in control worlds, Poisson P ≥ 0.01 | 15 / 12.7; P = 0.30 | held | yonetici.md |
| 56 | triage manager | Y2 catalogue gain ≥ +3 | +5 (110 / 105) | held | yonetici.md |
| 56 | triage manager | Y3 lost bursts ≤ 1 | 0 | held | yonetici.md |
| 43c | periodicity, symmetric P (a823055, 11-25) | P1 fraction with P < 0.05 ≤ 0.08 and KS P ≥ 0.01 | 0.050; 0.24 | held | periyodiklik.md |
| 43c | periodicity, symmetric P | P2 periodic found ≥ 0.8 | 0.50 | failed | periyodiklik.md |
| 43c | periodicity, symmetric P | P3 'periodic' for a single pulse ≤ 0.1, 'single pulse' for a train ≤ 0.1 | 0.06; 0.00 | held | periyodiklik.md |
| 43c | periodicity, symmetric P | P4 conservation ≤ 1e-9 | 1.8e-15 | held | periyodiklik.md |
| 48 | within-group scatter (6121a95, 11-24) | D1 family-wise null rejection ≤ 0.13 | 0.080 | held | zaman_degisim.md |
| 48 | within-group scatter | D2 FDR ≤ 0.12 | 0.085 | held | zaman_degisim.md |
| 48 | within-group scatter | D3 step power ≥ 0.8, change epoch ≥ 0.8 | 0.911, 0.956 | held | zaman_degisim.md |
| 48 | within-group scatter | D4 injections into real Lovell data ≥ 0.8 | appearing 0.95/1.00, level 0.71/0.79 | failed | zaman_degisim.md |
| 48 | within-group scatter | D5 on–off V1–V4 | held, 0, 1.00, 0.00 | held | zaman_degisim.md |
| 48 | within-group scatter | D6 conservation ≤ 1e-9 | 5.6e-17 | held | zaman_degisim.md |
| 48b | level quantization (99c9614, 11-25) | H1 level detection ≥ 0.8, class ≥ 0.8 | 0.71, 0.93 | failed | zaman_degisim.md |
| 48b | level quantization | H2 appearing detection ≥ 0.8, class ≥ 0.8 | 0.92, 1.00 | held | zaman_degisim.md |
| 48b | level quantization | H3 conservation ≤ 1e-9 | 1.7e-18 | held | zaman_degisim.md |
| 48c | random walk → unknown (e8f031e, 11-25) | Y1 increase in UNKNOWN for random walks ≥ 0.15 | +0.308 | held | zaman_degisim.md |
| 48c | random walk → unknown | Y2 drop in correct class for real shapes ≤ 0.06 | 0.030 | held | zaman_degisim.md |
| 48c | random walk → unknown | Y3 fraction with serial-correlation P < 0.05 under the correct model ≤ 0.07 | 0.039 | held | zaman_degisim.md |
| 48c | random walk → unknown | Y4 conservation ≤ 1e-9 | 5.6e-17 | held | zaman_degisim.md |
| 49 | event statistic (74562f3, 11-24) | E1 null: fraction with overall P ≤ 0.05 ≤ 0.07 | 0.097 | failed | zaman_degisim.md |
| 49 | event statistic | E2 one-epoch detection ≥ 0.8, location ≥ 0.9 | 0.99, 1.00 | held | zaman_degisim.md |
| 49 | event statistic | E3 two-epoch detection ≥ 0.8, location ≥ 0.8 | 0.992, 1.00 | held | zaman_degisim.md |
| 49 | event statistic | E4 three events: detection ≥ 0.8, flagged ≥ 0.6, false ≤ 0.5 | 0.998, 0.998, 0.466 | held | zaman_degisim.md |
| 49 | event statistic | E5 conservation ≤ 1e-9 | 0 | held | zaman_degisim.md |
| 49 | event statistic | R1 blind KIC 3542116 overall P ≤ 0.05 | 0.001 | held | zaman_degisim.md |
| 49 | event statistic | R2 ≥ 3 of the flagged quarters in the known set | 5/5 | held | zaman_degisim.md |
| 49 | event statistic | R3 flags outside the known set ≤ 1 | 0 | held | zaman_degisim.md |
| 49b | event statistic, recalibrated (0cec0ab, 11-25) | F1 null: fraction P ≤ 0.05 ≤ 0.07 and P ≤ 0.01 ≤ 0.02 | 0.033, 0.009 | held | zaman_degisim.md |
| 49b | event statistic, recalibrated | F2 one-epoch detection ≥ 0.8, location ≥ 0.9 | 0.972, 1.00 | held | zaman_degisim.md |
| 49b | event statistic, recalibrated | F3 two-epoch detection ≥ 0.8, location ≥ 0.8 | 0.974, 1.00 | held | zaman_degisim.md |
| 49b | event statistic, recalibrated | F4 three events: detection ≥ 0.8, flagged ≥ 0.6, false ≤ 0.5 | 0.950, 0.950, 0.434 | held | zaman_degisim.md |
| 49b | event statistic, recalibrated | F5 conservation ≤ 1e-9 | 0 | held | zaman_degisim.md |
| 62 | CNN certificate with sideband ruler (4c46e91, 11-26) | G0 reproduces the network's day thresholds and threshold/control counts | within 1e-12; 19/8, 18/9 | held | oz_kalibrasyon.md |
| 62 | CNN certificate with sideband ruler | G1 with all candidates the sideband ruler is inconsistent with the certificate (not blind) | 4.65 (2.01–9.17) vs 0.80–1.38 per h | held | oz_kalibrasyon.md |
| 63 | diagnosis vs DM-only baseline (154b3bb, 11-26) | L1 Lovell: diagnosis calls fewer null-world candidates real than the DM cut alone (McNemar P < 0.05) with real-burst loss ≤ 1 | identical on all 110 candidates; P = 1.0 | failed | lovell_tani.md |
| 64 | Lovell leakage (e550a81, 11-26) | K1 channel-permutation worlds: leakage at S/N 8 + 15 ≤ 4/80 | 0/80 | held | oz_kalibrasyon.md |
| 64 | Lovell leakage | K2 time-reversal worlds: leakage at S/N 8 + 15 ≤ 4/80 | 0/80 | held | oz_kalibrasyon.md |
| 65 | event statistic on control stars (02f3c88, 11-26) | Y1 at most 3 of 20 event-free control stars with overall P ≤ 0.05 | 2/20 | held | zaman_degisim.md |
| 66 | block resampling of null worlds (8f34989, 11-26) | C3a Arecibo network: with 60-s block resampling the control share interval contains 0.25 | 0.19–0.45 | held | sifir_dunyalar.md |
| 66 | block resampling of null worlds | C3b Lovell: with file resampling the control share interval excludes 1/3 | 0.67–1.00 (11 candidates; weak) | held | sifir_dunyalar.md |
| 70 | standard tools (8ff3694, 11-26) | S1 Lovell held-out: engine b − c ≥ 0 against FETCH on the engine's candidates, 1 false alarm/h | 24 vs 17; b 7, c 0 | held | standart_araclar.md |
| 70 | standard tools | S2 Lovell held-out: engine b − c ≥ 0 against Heimdall + FETCH, 1 false alarm/h | 24 vs 13; b 11, c 0 | held | standart_araclar.md |
| 72 | standard tools at equal false alarms (e8bac6e, 11-28) | K1 network calibration: threshold on d33–d40 at 1/h, control d41–d44, two-sided binomial P ≥ 0.01 | T 3, C 1; P = 1.00 | held | standart_araclar.md |
| 72 | standard tools at equal false alarms | K2 S/N rule calibration, same test | T 3, C 3; P = 0.41 | held | standart_araclar.md |
| 72 | standard tools at equal false alarms | K3 FETCH a (engine candidates) calibration, same test | T 3, C 0; P = 0.56 | held | standart_araclar.md |
| 72 | standard tools at equal false alarms | K4 Heimdall (engine cleaning) + FETCH a calibration, same test | T 3, C 3; P = 0.41 | held | standart_araclar.md |
| 72 | standard tools at equal false alarms | G1 network finds more than the S/N rule (one-sided McNemar P < 0.05) | 19 vs 22; b 0, c 3; P = 1.00 | failed | standart_araclar.md |
| 72 | standard tools at equal false alarms | G2 network finds more than FETCH a | 19 vs 16; b 3, c 0; P = 0.125 | failed | standart_araclar.md |
| 72 | standard tools at equal false alarms | G3 network finds more than Heimdall + FETCH a | 19 vs 23; b 0, c 4; P = 1.00 | failed | standart_araclar.md |
| 74 | processing ladder and physical null (c701e4d, 11-28) | P1 negative-DM physical null, S/N rule (7.69): Garwood intervals of forward and threshold-world rates overlap | 0 / 0.50 h vs 3 / 3.97 h | held | merdiven.md |
| 74 | processing ladder and physical null | P2 same, network (0.982) | 1 / 0.50 h vs 3 / 3.97 h | held | merdiven.md |
| 73 | GBT 4–8 GHz blind test, two scans (cdf58fd, 11-28) | K1 S/N rule calibration: threshold on masked d9–d16 at 1/h, control d21–d24, two-sided binomial P ≥ 0.01 | threshold 6.10; T 7, C 3; P = 1.00 | held | bl_cband.md |
| 73 | GBT 4–8 GHz blind test, two scans | K2 network calibration, same test | threshold 0.0032; T 7, C 4; P = 1.00 | held | bl_cband.md |
| 73 | GBT 4–8 GHz blind test, two scans | A0 alignment: one MJD column, and at least half of the listed bursts in the scans have a forward candidate within ±0.2 s | column Bary_TOA(MJD) found; 0 listed bursts fall in the scans (values 0.41–0.60, a day fraction with no stated reference day) | failed | bl_cband.md |
| 74 | processing ladder and physical null | R0 reproduction: L3 finds the same held-out bursts as stage 72's Heimdall + FETCH a | 23 and 23, same set | held | merdiven.md |
| 74 | processing ladder and physical null | M1 L1 (channel mask) finds more than L0 (raw), one-sided exact McNemar P < 0.05 | 14 vs 13; b 1, c 0; P = 0.50 | failed | merdiven.md |
| 74 | processing ladder and physical null | M2 L2 (normalization) finds more than L1 | 11 vs 14; b 0, c 3; P = 1.00 | failed | merdiven.md |
| 74 | processing ladder and physical null | M3 L3 (normalization + Gram-SVD) finds more than L2 | 23 vs 11; b 12, c 0; P = 2.4e-4 | held | merdiven.md |
| 74 | processing ladder and physical null | M4 Ft (cleaned images) finds more than F (uncleaned images, stage 72) | 18 vs 16; b 3, c 1; P = 0.31 | failed | merdiven.md |

## Notes

- All 32 pre-registration files were read. Those without quantitative gates are engineering definitions and completion
  criteria (core skeleton, synthetic generator, radio module, comparison, multi-beam, calibration, unknown-detector framework).
- The identity–sideband pre-registration declares itself exploratory on these two days; the Arecibo sideband excess
  (P = 4 × 10⁻⁵) is therefore not counted as a gate.
- Stage 15, H7: P = 0.0037 but failed, because amendment 1 stated in advance that H7 would not be claimed if T1 failed.
- Amendments (stage 15 S1′/S2a′, stage 23 E1–E3, stage 28 E1–E3) were committed after the original gate's result was seen but
  before the new measurement was run; the original rows are kept.
- Stage 74, P2: ERRATUM (30 November 2026). The negative-DM candidates were compared with the bright mask at their
  time-reversed times; converted to forward time (as the pre-registration says) the network count is 0, not 1, in 0.50 h; P1 is
  unchanged (0); both gates still hold. The one candidate lies inside the mask of a bright burst (`merdiven.md`, erratum). The
  scores of these candidates had been used before (stages 62/64), so the gates are not blind.
- Stage 73: A0 failed, so B1, Y1 and Y2 were not evaluated (as the pre-registration states) and are not counted.
  ERRATUM (30 November 2026): the A0 row's explanation is wrong. The evaluation code did not add the day (MJD 57991) to the
  list's day fractions, and the list does give its reference day. With the day added, 6 listed bursts fall in the scans and none
  has a candidate, because the list's MJD column differs from the data's barycentric time by a constant 4 h 1.34 s (cause unknown).
  The decision stands as run. Post hoc (not blind): all 15 ATel #10675 bursts in the two scans match a forward candidate above
  the frozen S/N threshold (`docs/sonuclar/bl_cband.md`, erratum). The reader
  fix ce222ac (an empty `rawdatafile` header string) was made during the Colab run, before any result; it changes no
  engine setting.
- Stage 72: FETCH models g–j could not be loaded on Colab (the pre-registration named a–k); the gates use model a only, so no decision is affected.
- Stage 70 S1 and S2 (b − c ≥ 0) were written knowing that the engine had found all 24 bursts and would be used unchanged,
  so c = 0 and the gates could not fail; they carry no information. The rows are kept.
- Stage 43 P6 and 43b P6b asked for the Crab pulsar in Lovell files that all point at FRB 20121102A, about 11° away; the gate
  design was wrong. The rows are kept.
