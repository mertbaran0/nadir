# Stage 72 — Standard tools at equal false alarms on fresh null worlds (pre-registration)

Date: 28 November 2026. Written in English so that it can be public before the result. **No method has been scored on the
worlds named below (d33–d44), and Heimdall has not been run on cleaned data.** One exception, for timing only: the engine's
search was run once on world d33 of one file (57473_72564_J0532+3305_000009, 3 candidates, 22 s); their network, S/N and
FETCH scores were not computed or looked at. Responds to reviewer report 3 (K1, K3, M1).

## Why

Stage 70 (F4) compared methods with thresholds set on the same worlds but did not equalize false alarms on the control
worlds: there the network had 8, the signal-to-noise rule 1, FETCH 0 and Heimdall + FETCH 1. Its two gates could not fail
(the engine's 24/24 was known). A post hoc check at equal measured false alarms (Extended Data Table 4) showed no advantage
of the network over the signal-to-noise rule or FETCH. Here thresholds are set on worlds that no method has seen, the
comparison is fixed in advance, and the gates can fail.

## What has been seen already

The forward (real) data of all 31 Lovell files have been searched by the engine, scored by the network (pA) and by FETCH
model a (F4), and searched by Heimdall without cleaning (F4). So each method's scores for the 24 held-out listed bursts are
known. Unknown, and decisive here: every method's scores on worlds d33–d44, and Heimdall's candidates after the engine's
cleaning. This is therefore not a blind test of the forward data; it is a pre-registered test of where each method's
threshold falls when it is set on fresh null worlds.

## Data and worlds

- Lovell, 31 files (Zenodo 10.5281/zenodo.3974768); held-out group: 23 files, 24 listed bursts (as in stages 40 and 70).
- Null worlds at the engine's resolution (stage 28 amendment 1: full channel resolution, decimation by three), the same
  family as before: active channels split into five contiguous blocks, reversed inside each block, blocks in order
  `gercek.dunya.SIRALAR[k − 1]`, none left in place.
- **Threshold worlds T: d33–d40** (8 worlds). **Control worlds C: d41–d44** (4 worlds). Never used before in any analysis.
- Bright-burst mask: ±2 s around engine forward candidates with S/N ≥ 15 (stage 40), for every method.

## Methods

- **N — network.** The frozen image network of stage 40 (two Arecibo day models, mean probability; weights
  `data/model/agirlik_arecibo_5764{4,5}.npz`) on the engine's candidates (`gercek.lovell_ag`: Gram-SVD cleaning, single-pulse
  search, S/N ≥ 6, DM 450–650). Scored with a numpy forward pass (`gercek/ag_numpy.py`) that reproduces the stored scores
  to 1.9 × 10⁻⁶.
- **S — signal-to-noise rule.** The same engine candidates, scored by their S/N.
- **F — FETCH on the engine's candidates.** FETCH (all released models a–k) on the engine's candidates, images made from
  the world file as in stage 70.
- **H — Heimdall after the engine's cleaning, then FETCH.** For each file and world the engine's own chain (decimation by
  three, robust normalization, world permutation, Gram-SVD cleaning, inactive channels zeroed) is written as an 8-bit
  filterbank (value = clip(round(96 + 16·x), 0, 255), sampling 0.768 ms). Heimdall: DM 450–650 pc cm⁻³, detection S/N 6,
  `-boxcar_max 128` (0.098 s, the engine's widest candidate), other settings default. FETCH (all models a–k) scores
  images made from the same cleaned file with the stage 70 procedure.
- **Primary FETCH model: a** (as in stage 70). Models b–k are descriptive.

## Threshold rule (fixed now)

For each method, the threshold is set on the masked candidates of T at one false alarm per hour
(`gercek.siniflandirici.puan_esigi`, masked T hours). A listed burst is found if a forward candidate of that method scores
at or above the threshold within ±0.05 s (for H, plus half the box width, as in stage 70 amendment 3).

## Gates

Calibration (one per method; same test as stage 40 K2): with the threshold from T, the number above threshold in C is
consistent with T, two-sided binomial test of the C share against C hours / (T + C hours), **P ≥ 0.01**.

- **K1** N, **K2** S, **K3** F (model a), **K4** H (model a).

Comparison on the 24 held-out bursts (exact McNemar, one-sided, b = found only by N, c = found only by the other):

- **G1** N finds more than S: **P < 0.05**.
- **G2** N finds more than F (model a): **P < 0.05**.
- **G3** N finds more than H (model a): **P < 0.05**.

No prediction is made. Stage 70's post hoc table suggests G1 and G2 may fail.

## Descriptive

- Bursts found and false alarms on T and C for every method; FETCH models b–k for F and H.
- Physical null on the forward data (sideband ruler, as stage 62 but for Lovell): forward candidates above threshold,
  outside the mask, not within ±0.05 s of a listed burst, with DM outside the identity window 540–600 (sidebands 450–540,
  600–650); compared with the rate expected from T (Garwood intervals). Descriptive only: 0.5 h of forward data.
- The same comparison with thresholds set on T ∪ C (12 worlds, 5.96 h).
- Two-sided McNemar P values for all pairs.

## Writing rule

Whatever the gates give is written in Results and Discussion and replaces the post hoc Extended Data Table 4 as the main
comparison (that table stays, labelled post hoc). If G1 fails, the abstract keeps saying that the network did not
outperform the signal-to-noise rule.

## Implementation

`gercek/standart_72.py` (local: engine scan of d33–d44, network scores, evaluation), `colab/standart_72.py` (Colab GPU:
cleaned files, Heimdall, FETCH models a–k, world files for F). Before the Colab run, its CPU parts are checked locally on a
real Lovell file, and the GPU image steps are checked against the Your library as in stage 70 (largest relative difference
below 10⁻⁴). Software versions (Heimdall, dedisp, psrdada, FETCH, Your commits; FETCH weights SHA-256) are recorded in the
output.

## Openness

This file is committed and uploaded to the public repository (https://github.com/mertbaran0/nadir) before any of the
methods above is run on d33–d44. The upload commit and its date are recorded with the result.

## Limits

- Forward scores were known (see above); the test is of thresholds set on fresh worlds.
- The comparison is on one source, one telescope and 24 bursts; C is 1.99 h.
- FETCH and Heimdall are not retrained or tuned for Lovell beyond the cleaning and box limit stated here.
