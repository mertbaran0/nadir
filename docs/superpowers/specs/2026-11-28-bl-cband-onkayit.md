# Stage 73 — Blind test on unseen GBT 4–8 GHz Breakthrough Listen data of FRB 121102 (pre-registration)

Status: **final**, 28 November 2026. Binding from the commit that uploads it to the public repository
(https://github.com/mertbaran0/nadir); the data and the burst list are downloaded only after that upload. Nothing from this
dataset has been downloaded or read, and the burst list has not been opened.

## Why

All radio results of the engine so far are on data analysed repeatedly (reviewer reports 3 and 4). This is a small blind
test for the method paper on data the engine has never seen: a third telescope (Green Bank), another band (4–8 GHz) and
another backend, with a burst list from an independent team's conventional and deep-learning search (Gajjar et al. 2018;
Zhang et al. 2018). A full search of the archive is not part of this stage.

## Data (scope fixed now)

Breakthrough Listen, FRB 121102, 26 August 2017 (MJD 57991), GBT C-band, Stokes I filterbank files
(https://seti.berkeley.edu/frb-machine/technical.html, CC BY 4.0). **Only the first two scans in time order, 0011 and 0012**
(`gercek.bl_cband.KOR_TARAMALAR`), chosen by this rule without any knowledge of where the bursts fall. How many listed
bursts they contain is unknown; if they contain few, the test is weak, and that is reported as it is. Each file's header
is checked (SIGPROC, 8 bit, one IF); a file that is not is reported and skipped. Burst list: Zhang et al. 2018 Table 2 (CSV
on the same page), downloaded only after the thresholds are frozen (below).

## Frozen engine and adaptation rules (no tuning on these data)

The engine at the commit that uploads this file, unchanged. Adaptation by the rules used for Lovell, applied to each
header: decimation to the Arecibo sampling (`gercek.lovell.uyarlama`); channel merging by the intra-channel smearing rule at
DM 650 and the lowest frequency (`gercek.lovell.dagilma_kanal_kati`); robust normalization; Gram-SVD cleaning; single-pulse
search over DM 450–650 pc cm⁻³, S/N ≥ 6; 8-s chunks with dispersion overlap. Each file is reduced once by the engine's own
linear steps (channel merging and decimation, both means; `gercek/bl_cband.py: indirge`) to a float32 array, and the
forward data and every world are searched on it (`tara`); on a Lovell file this gives the same candidates as the engine's
own path, with S/N differing by less than 10⁻⁴ (test `testler/test_bl_cband.py`).

## Null worlds and thresholds

Same family (five channel blocks, reversed inside each block, order `SIRALAR[k − 1]`). Threshold worlds d9–d16, control
worlds d21–d24. Bright-burst mask: ±2 s around forward candidates with S/N ≥ 15. Threshold of the signal-to-noise rule (S)
and of the network (N) at one false alarm per hour on masked threshold-world hours (`gercek.bl_cband.esik_dondur`, which
does not read the list). The thresholds and candidate tables (`data/bl73/esikler.json`) are committed and uploaded before
the burst list is downloaded.

## Methods

- **S** — engine signal-to-noise rule (primary).
- **N** — frozen image network (two Arecibo day models; numpy forward pass), secondary; its threshold did not transfer on
  Lovell, so it enters only K2 and the descriptive results.

## Evaluation (code written now: `gercek/bl_cband.py: degerlendir`, tests in `testler/test_bl_cband.py`)

The list is read only by `degerlendir`. Listed times are taken from the single column whose name contains "MJD" and
converted to file time with each file's header start; a listed burst belongs to a scan if its time falls inside the file.
A forward candidate matches a listed burst within ±0.2 s plus half its width (the reference frequency of the listed times is
not known; the dispersion delay across 4–8 GHz at DM 565 is about 0.11 s).

## Gates

- **K1** S calibration: control-world exceedances consistent with threshold worlds, two-sided binomial P ≥ 0.01.
- **K2** N calibration: same test.
- **A0** Alignment: exactly one MJD column, and at least half of the listed bursts that fall in the two scans have some
  forward candidate (any S/N) within the matching tolerance. If A0 fails, B1, Y1 and Y2 are not evaluated, and the failure
  is reported (as in stage 16).
- **B1** S recovers at least 0.25 of the listed bursts in the two scans at its threshold. The bound is half the S/N rule's
  recovery on held-out Lovell bursts (19/24 = 0.79, lower 95% Wilson ≈ 0.60, halved and rounded down for a harder,
  narrow-band, higher-frequency dataset).
- **Y1** Off-list excess: forward candidates of S above threshold, outside the mask, not matched to a listed burst and
  inside the identity window DM 540–600, against the threshold-world expectation (one-sided Poisson). An excess (P < 0.05)
  is reported as candidate new bursts — a hypothesis, not a finding. Y1 has no pass/fail.
- **Y2** Physical null: the same count outside the identity window (450–540, 600–650) is consistent with the threshold
  worlds (95% Garwood intervals of the two rates overlap). If Y2 fails, Y1 is not interpreted.

## Descriptive

Recovery by listed S/N and width where the list gives them; N at its own threshold; finding cards for off-list candidates in
the identity window; comparison with the bursts of Gajjar et al. 2018 that fall in the two scans.

## A new burst is claimed only if

it is inside the identity window, Y2 holds, its DM curve peaks within ±10 of 565, its sub-band test is consistent with a
dispersed signal, both S and N place it above their thresholds, and it is not within ±1 s of a listed burst. Even then it is
reported as a candidate for independent confirmation.

## Implementation

`colab/bl_cband.py` (BL73-2): for each of the two scans — download to Colab's local disk (resume; size checked against the
server; free disk checked), header check, reduce, delete the raw file, search forward data and 12 worlds in parallel,
write candidates and images to Drive (`Makale/bl73`, small files only). Then locally: `esik_dondur` → commit and upload →
download the list → `degerlendir` → MATLAB cross-check of the evaluation.

## Writing rule

Every gate is reported as it falls. The result enters Makale 1 as a blind-test paragraph whatever it is.
