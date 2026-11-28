# Stage 73 — Blind transfer to the GBT 4–8 GHz Breakthrough Listen data of FRB 121102 (pre-registration DRAFT)

Status: **draft**, 28 November 2026. It becomes binding when committed and uploaded to the public repository; the data and the
burst list are downloaded only after that. Nothing from this dataset has been downloaded or read.

## Why

All radio results of the engine so far are on data analysed repeatedly (reviewer report 3, M5). This is the first test on
data the engine has never seen: a third telescope (Green Bank), another band (4–8 GHz) and another backend, with a burst list
from an independent team's conventional and deep-learning search (Gajjar et al. 2018; Zhang et al. 2018).

## Data

Breakthrough Listen, FRB 121102, 26 August 2017 (MJD 57991), GBT C-band, scans 11–20, Stokes I filterbank files
(≈ 737 GB, CC BY 4.0, https://seti.berkeley.edu/frb-machine/technical.html). Burst list: Zhang et al. 2018 Table 2 (CSV on
the same page). Each file's header is checked (SIGPROC, 8 bit, one IF); a file that is not is reported and skipped.

## Frozen engine and adaptation rules (no tuning on these data)

The engine of Makale 1 (version at the commit that uploads this file), unchanged. Adaptation by the rules already used for
Lovell, applied to each header: decimation to the Arecibo sampling (`gercek.lovell.uyarlama`); channel merging by the
intra-channel smearing rule at DM 650 and the lowest frequency, then to ≤ 64 image rows for the network
(`gercek.lovell.dagilma_kanal_kati`); robust normalization; Gram-SVD cleaning; single-pulse search over DM 450–650,
S/N ≥ 6; 8-s chunks with dispersion overlap. Identity window DM 540–600. Because the files are large, each is reduced
once by the engine's own linear steps (channel merging and decimation, both means; `gercek/bl_cband.py: indirge`) to a
float32 array, and the forward data and every world are searched on that array (`tara`); on a Lovell file this gives the
same candidates as the engine's own path, with S/N differing by less than 10⁻⁴ (test `testler/test_bl_cband.py`).

## Null worlds and thresholds

Same family (five channel blocks, reversed inside each block, order `SIRALAR[k − 1]`). Threshold worlds d9–d16, control
worlds d21–d24 (fresh for this dataset). Bright-burst mask: ±2 s around forward candidates with S/N ≥ 15. Thresholds at one
false alarm per hour on masked threshold-world hours. The burst list is opened only after all thresholds and candidate
tables are frozen and committed.

## Methods

- **S** — engine signal-to-noise rule (primary).
- **N** — frozen image network (two Arecibo day models; numpy forward pass), secondary: its calibration did not transfer
  to Lovell.
- FETCH is not run here: its images need the full-resolution file for every null world (≈ 76 GB each), which is not
  stored. The standard-tool comparison is stage 72 (Lovell).

## Gates

- **K1** S calibration: control-world exceedances consistent with threshold worlds, two-sided binomial P ≥ 0.01.
- **K2** N calibration: same test.
- **B1** S recovers at least 0.25 of the listed bursts at its threshold (±0.05 s, plus half the box width). The bound is
  half the S/N rule's recovery on held-out Lovell bursts (19/24 = 0.79, lower 95% Wilson ≈ 0.60, halved and rounded down
  for a harder, narrow-band, higher-frequency dataset); written before any data are seen.
- **Y1** Off-list excess: the number of forward candidates of S above threshold, outside the mask, not matched to a listed
  burst and inside the identity window, compared with the null-world expectation (Poisson, one-sided). An excess is
  reported as candidate new bursts — a hypothesis, not a finding.
- **Y2** Physical null: the same count outside the identity window (sidebands 450–540, 600–650) is consistent with the
  null-world expectation (two-sided Garwood overlap). If Y2 fails, Y1 is not interpreted.

## Descriptive

Recovery by burst S/N and width; N at its own threshold; finding cards for every off-list candidate (exclusion
report, unknown-detector p); sub-band and DM-curve checks; comparison with the 21 bursts of Gajjar et al. 2018.

## A new burst is claimed only if

it is inside the identity window, Y2 holds, its DM curve peaks within ±10 of 565, its sub-band test is consistent with a
dispersed signal, both S and N place it above their thresholds, and it is not within ±1 s of a listed burst. Even then it is
reported as a candidate for independent confirmation.

## Implementation (to be written before upload)

`colab/bl_cband.py` (written): one file at a time — download (resume; size checked against the server), header check,
reduce, delete the raw file, search forward data and 12 worlds in parallel, write candidates and images to Drive.
`gercek/bl_cband.py`: reduction and search (written, tested); evaluation (to be written before upload); the list is read
only by the evaluation step. MATLAB cross-check of the evaluation.

## Writing rule

Every gate is reported as it falls. The result enters Makale 1 as a blind-test paragraph whatever it is, and Makale 2.
