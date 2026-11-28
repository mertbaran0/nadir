# Stage 74 — Which processing step helps the standard tools, and do null worlds match a physical null? (pre-registration)

Date: 28 November 2026. Written before any of the analyses below is run. Responds to reviewer report 4 (Ö3, Ö6, B1).

## Why

Stage 72 found that Heimdall followed by FETCH recovered 23 of 24 held-out Lovell bursts when run on the engine's cleaned
data, against 13 on uncleaned data in stage 70. But between those two runs the worlds, the threshold, the box limit, the
sampling, the normalization, the low-rank cleaning, the 8-bit rewriting and the channel zeroing all changed at once, so no
step can be credited. Stage 72 also gave FETCH on the engine's candidates images made from uncleaned data, while the
network saw cleaned data. Separately, the null worlds have so far been compared only with another rearrangement (time
reversal), not with a physical null.

## What has been seen already

Stage 72 (same files, same worlds d33–d44, same threshold rule): Heimdall + FETCH (model a) on fully cleaned data found 23
of 24; FETCH on the engine's candidates with uncleaned images found 16; the S/N rule 22; the network 19. Thresholds: S/N rule
7.69, network 0.982. The forward-data negative-DM candidates (below) are stored (17 candidates in 0.50 h over 31 files, from
stage 41); only their number has been looked at in this stage; their S/N and network scores were used in stage 62/64 at the
network's old threshold 0.712 (0 above it). No other number below is known.

## Part A — processing ladder (Colab GPU)

Same 31 Lovell files, held-out group (23 files, 24 listed bursts), forward data and worlds d33–d44 (all 44 world orders
have been used before, so the stage-72 worlds are reused: threshold worlds d33–d40, control worlds d41–d44), the same
bright-burst mask, threshold rule (one false alarm per hour on masked threshold-world hours), matching (±0.05 s plus half
the box width), Heimdall settings (`-dm 450 650 -detect_thresh 6 -boxcar_max 128`) and sampling (decimation by three,
0.768 ms) for every rung. Each rung writes an 8-bit filterbank per file and world (`gercek.standart_72.temiz_dosya`,
argument `basamak`):

- **L0 raw**: decimated data, world permutation of the active channels, values rounded to 8 bits; nothing else.
- **L1 channel mask**: L0 with inactive channels (zero variance in the chunk) set to the median of the active values.
- **L2 normalization**: robust per-channel normalization (the engine's), inactive channels zero, written as
  clip(round(96 + 16x), 0, 255).
- **L3 normalization + low-rank cleaning**: the stage-72 cleaned file (Gram-SVD, Marchenko–Pastur edge).

Heimdall runs on each rung; FETCH model a scores images made from the same file. Models b–f and k are not run (time).

- **Ft — FETCH with cleaned images**: FETCH model a on the engine's candidates (the stage-72 candidate table), with images
  made from the L3 file of the same world instead of the uncleaned world file.

### Gates (A)

- **R0** Reproduction: L3 recovers the same held-out bursts as stage 72's Heimdall + FETCH arm (23, same set); otherwise
  the ladder is reported but not interpreted.
- **M1** L1 finds more held-out bursts than L0 (one-sided exact McNemar P < 0.05).
- **M2** L2 finds more than L1 (same test).
- **M3** L3 finds more than L2 (same test).
- **M4** Ft finds more than stage 72's FETCH on uncleaned images (16) (same test).
- Calibration of each rung and of Ft: control-world exceedances consistent with threshold worlds (two-sided binomial
  P ≥ 0.01); a rung that fails is reported and its comparisons are marked uncalibrated.

No prediction is made. With 24 bursts, a step that helps by fewer than about five bursts cannot pass its gate; a failed
gate therefore means "not shown", not "no effect".

## Part B — physical null: negative DM (local)

Real bursts cannot appear at negative DM. A search at DM −650 to −450 pc cm⁻³ is the same as the engine's search at
positive DM on time-reversed data (no channel permutation); these candidates exist for the forward data of all 31 files
(0.50 h; `gercek.lovell_ag._is`, world "R"; times mapped back to forward time). Their rate above threshold, outside the
mask, is compared with the rate in threshold worlds d33–d40 at the stage-72 thresholds.

- **P1** S/N rule (threshold 7.69): the 95% Garwood intervals of the negative-DM rate and the threshold-world rate overlap.
- **P2** network (threshold 0.982): same test.

With 0.50 h of forward data the test can only detect a large excess; that is stated with the result.

## Implementation

Local: `gercek/standart_72.py` (`temiz_dosya(..., basamak)`, tests), `gercek/merdiven_74.py` (Part B now; Part A
evaluation, tests). Colab: `colab/merdiven_74.py` (rungs L0–L3 and Ft; each world written to Drive when done; resumes).
MATLAB cross-check of the evaluation.

## Openness

This file is committed and uploaded to the public repository before Part B is computed and before the Colab run.

## Writing rule

Every gate is reported as it falls, in Results and Methods. If M1–M3 all fail, the paper says that no single processing
step was shown to help.
