# Where the methods came from

Most methods in this engine started as an everyday picture: an apple behind a screen, a prism, a detective, a hospital
triage desk, the immune system. Each picture was turned into a technical method, tested in a pre-registered experiment and
kept or dropped on the measured result. Methods that failed are listed here too, with the reason.

Turkish version: `docs/fikirlerin-kokeni.md`. Detailed results are in `docs/sonuclar/`, pre-registrations in
`docs/superpowers/specs/`.

**Authorship and tools.** The project, its ideas and analogies, its design and its research decisions are Mert Baran
Aslan's. Claude (Anthropic) was used for literature search, to write and debug the code under the author's direction and
to help prepare documents. Important algorithms were cross-checked against separate MATLAB implementations run by the
author. Pre-registered results were judged against gates written before the result was seen; post hoc analyses are
labelled as such.

---

## 1. The apple: change the point of view

> "There is a computer in front of me and an apple behind it. From here I cannot see it, but half a metre to the right I
> could. … Not relying on one view, but meeting in the middle of many."

**Adaptation.** Look at the same event from many independent views and let the evidence meet in the middle. Its second half
became the backbone of the engine: not only ways *to see* the apple, but views in which **the apple certainly is not there
while the room stays the same**. These are the null worlds (§9).

**In code.** Signature scanner (six views, 16 features; `moduller/rf/imzalar.py`, `moduller/rf/ozellikler.py`); time reversal
check; injection–recovery tests, the counterpart of "injecting a radioactive tracer into the apple".

## 2. The prism: split the common-mode floor into components

> "Put a prism in front of white light and it splits into all the colours it contains."

**Problem.** In real radio data all channels fluctuated together. Zero-DM filtering removed this but damaged low-DM bursts.

**Adaptation.** The channel × time matrix is split by singular value decomposition into independent modes, as white light is
split into colours. The noise's own theoretical edge (Marchenko–Pastur) decides which modes are floor. Those modes are
removed and the burst stays in the residual.

**Result.** The false-alarm floor dropped about threefold. At equal false-alarm rate 296 of 400 injected bursts were found,
against 51 for zero-DM matched filtering. Cross-checked in MATLAB. **Code:** `moduller/rf/zemin.py`;
`docs/sonuclar/svd_prizma.md`.

**Other ideas from the same session**, all on the same data with the same criterion:

| Idea | Technical form | Result |
|---|---|---|
| "Antibodies" | median floor | kept the burst, kept the false alarms |
| "Fluctuate with the floor" | neighbour-channel difference | removed the burst too |
| "If I were a hunter I would be faster than all of them" | short running median | no better than raw |
| "A filter the lamb passes and the ewe does not" | morphological top-hat | kept the burst, kept the false alarms |
| "Build a known virus that sticks to what I do not want" | mask and tag | no better than raw |
| "Take an X-ray and everything shows" | DM–time image | later became the network's second input (§1, §5) |

## 3. The detective: calling a single candidate real

> "There is no perfect criminal; there is always a clue. … We look for other witnesses, but they must be independent,
> otherwise they can agree among themselves and make us look like liars."

**Adaptation.** A case file per candidate:
- uncut camera footage → S/N in raw data,
- description → bandwidth and width,
- alibi → single-channel share and zero-DM ratio,
- fingerprint → the ν⁻² law,
- voice identification → image similarity.

**Result.** Each piece of evidence was scored (AUC 0.50–0.95). The pre-registered combined criterion missed narrowly in two
versions. The independent-witness warning became a lasting rule: a second program reading the same recording is not an
independent witness, since it sees the same noise. **Code:** `gercek/kanit.py`, `gercek/dava.py`.

## 4. Triage: the manager

> "At triage they measure fever and blood pressure, listen to the complaint and send the patient to green, yellow or red.
> Then doctors test the symptoms themselves."

**Adaptation.** Cheap "fever and pressure" measures per data chunk (common-mode level, number of removed modes, impulsiveness
at zero DM). They set a risk class, and the false-alarm budget is spread by class.

**Result.** We first measured what an all-knowing oracle could gain. For path selection the ceiling was zero: the prism wins
in every chunk. For budget allocation it depends on the day. The manager was deferred on this measured ground.
**Code:** `docs/sonuclar/triyaj_tavan.md`.

## 5. House alarm and identity: more false alarms in real data than null worlds predict

> "If the camera catches you and the alarm goes off, the owner can show an ID and switch it off; a thief cannot, and it keeps
> ringing."

**Adaptation.** A real signal from the target carries an identity, here the source's dispersion measure (DM ≈ 565).
Candidates outside the identity band ("sidebands") are the real data's own false alarms. Transported into the band, they give
a false-alarm rate calibrated on the real data. This is the counterpart of sideband background estimation in particle
physics.

**Result.** On Arecibo the sideband rate was about five times the null-world estimate (Poisson P = 4 × 10⁻⁵). The engine
therefore quotes null-world rates as a lower bound. **Code:** `gercek/yan_bant.py`.

## 6. Radar CFAR: a threshold that follows the surroundings

> "In an earlier project we built a CFAR threshold; it raised the threshold with the surrounding noise and stopped us taking
> false signals."

**Result.** False alarms that passed the network were as isolated in time as real bursts (about three neighbours each), so a
local threshold could not separate them and the layer was not added. The measurement sharpened a principle: the only thing
that makes a burst a burst is the ν⁻² law and the source's DM. The gap closes only with identity sidebands or with a
physical "apple-free room", an off-source observation. That led to the Breakthrough Listen on–off module.

## 7. Differential diagnosis

> "Someone vomits and goes to hospital. The doctor checks the fever and the abdomen and orders blood tests. No fever, CRP not
> raised, no infection: most likely food poisoning."

**Adaptation.** Competing explanations:
- H1 physical event,
- H2 instrumental illusion,
- H3 processing artefact,
- H4 statistical fluctuation,
- always UNKNOWN.

Each is defined by "if this were true, what else should I see?". At each step the cheapest test with the largest expected
information gain is chosen, beliefs are updated by Bayes' rule, and coincidence is penalized (Occam). The verdict is "the
others did not survive", not "this one won".

**Rule added for the second telescope: "diagnostic logic is universal, background calibration is local."** On Lovell the
tests were kept and only the likelihood table was relearned from that instrument's own null worlds: real bursts 25/25 real,
null-world candidates 0.165 (bound 0.20). **Code:** `cekirdek/hipotez.py`, `moduller/rf/tani.py`.

## 8. Asymmetric strangeness: very bright bursts came out UNKNOWN

The problem: a doctor who has only seen 38–39 °C fevers says "cannot diagnose" at 41 °C. The learned scorer put the brightest
bursts into UNKNOWN.

**The fix.** Retraining or changing a feature after seeing the result leaks information. Freeze the model and correct only
the decision layer: deviation toward "brighter" does not count as strangeness, but the label is not silently overwritten.
The reasoning: noise does not burst at high S/N across many channels at once, and this must be checked on null copies.

**Result.** All three pre-registered gates held and the rule was adopted. **Code:** `gercek/ogrenen_puanlayici.py`;
`docs/sonuclar/ogrenen_puanlayici.md`.

## 9. Natural killer cells: catching the unknown

> The immune system separates "self" from "non-self". Antibodies recognise known diseases. Natural killer cells do not look
> for a particular virus; if a cell's "I belong to this body" tag is missing or broken, they raise the alarm without asking
> what it is.

**Adaptation.**
- Antibodies = the classifier for known types.
- The NK cell = a model that has learned only "normal". Its two mechanisms became methods:
  1. **Reconstruction error:** what the normal dictionary cannot redraw is foreign.
  2. **Probability desert:** what falls outside the dense centre of the latent space is suspect.
- The way of showing it became three pieces of evidence:
  - rarity calibrated on null worlds,
  - a residual heat map,
  - an exclusion report ("not A because …, not B because …").
- A key adaptation: "normal" is taught with **null worlds**, not real data, so that real anomalies hidden in the data are not
  learned as normal.

**Result (honest).** Calibration held, but the detector did not beat a targeted hand-written search overall. It caught
reversed sweeps 40/40, and so did a mirror search spanning negative DM. Reading this as a positive control (the detector
finds, without knowing about negative DM, what a physicist's hand-made filter finds) became the paper's framing. A general
"catches the unknown" claim is not made. **Code:** `cekirdek/bilinmeyen.py`, `gercek/bilinmeyen_*.py`;
`docs/sonuclar/bilinmeyen_lovell.md`, `ayna_arama.md`.

## 10. Quarks: a second domain

> "We could do something with quarks."

**Adaptation.** In CERN's open CMS data the invariant mass of two muons is computed. Short-lived quark–antiquark states (J/ψ,
Υ) make bumps above a smooth floor. The correspondences are:
- dedispersion ↔ invariant mass,
- DM trial ↔ mass trial,
- channel shuffling ↔ event mixing.

**Result.** The unchanged core recovered five resonances within 0.4% of tabulated masses. It found Υ(2S) only on a second
pass, and put the poorly modelled J/ψ tail into UNKNOWN rather than misnaming it. **Code:** `moduller/parcacik/`;
`docs/sonuclar/parcacik.md`.

## 11. A science loop: let the system correct itself

> "The system should calibrate itself; if it calibrated wrongly it should notice, delete it and correct it. … There was a
> planet here and now it is gone: did it explode, did its orbit change, did something pass in front of it?"

This became seven sub-projects (branches 41–49):
- a per-run certificate in which null worlds audit themselves,
- residual inspection,
- periodicity,
- an idea engine,
- catalogue matching,
- false-discovery control across buckets and promotion from "unknown" to a signature,
- a time core that asks "it was there, now it is not".

The time core isolated Voyager 1 among 2 047 bands in a Breakthrough Listen cadence and recovered, blind, exactly the five
known quarters of a Kepler star.

The same principle worked on the engine's own errors:
- change counted as scatter (48),
- 8-bit quantization (48b),
- data ranked asymmetrically against null worlds (43c).

Each was noticed when a gate failed and corrected under a new pre-registration.

## 12. The hospital, for residual inspection

> "It shows a picture of the residual: here such events happened at this rate; here the timing shifted; here the periodicity
> broke; the possible causes are these."

**Adaptation.** Residual tile maps, transformation fingerprints and differential diagnosis.

**Result (honest).** The map is calibrated and powerful. Fingerprint-based diagnosis does not work (19/94). A later
development test showed the weakness lies in the findings, not in how the tables were built. **Code:**
`cekirdek/kalinti_muayene.py`; `docs/sonuclar/kalinti_muayenesi.md`.
