# NADİR — an auditable signal-decomposition engine

Code, pre-registrations and result records for the paper
**"Null worlds: measuring the false-alarm rate of a fast radio burst search from the data itself, and where it fails"**
(in preparation).

The engine splits an observation into components plus a residual and checks, at every step, that nothing was lost or
invented (original = components + residual, to floating-point precision). Every interpretation competes with an explicit
UNKNOWN. Every false-alarm rate is measured on *null worlds*: transformed copies of the data in which the signal sought cannot
exist but the instrument survives. Physics enters only through modules.

Modules in this release:
- **Radio**: fast radio bursts; Arecibo and Lovell Telescope data of FRB 20121102A.
- **Particle**: CMS open-data dimuons.
- **Breakthrough Listen**: on–off cadence of Voyager 1.
- **Light curves**: Kepler.

> Code comments and internal records are in Turkish; this README, `docs/ORIGIN_OF_IDEAS.md` and the paper are in English.

## Where the ideas came from

Most methods began as an everyday picture: an apple hidden behind a screen, a prism splitting white light, a detective's
case file, a triage desk, natural killer cells. Each picture was turned into a method and tested in a pre-registered
experiment; failures are kept. See **`docs/ORIGIN_OF_IDEAS.md`** (Turkish: `docs/fikirlerin-kokeni.md`).

## Layout

| Folder | Contents |
|---|---|
| `cekirdek/` | Core: envelope, conservation, decomposition loop, buckets, UNKNOWN, diagnosis, time core, event statistic, symmetric combined P |
| `moduller/` | Modules: `rf` (radio), `parcacik` (particle), `bl` (Breakthrough Listen), `isik` (light curves) |
| `gercek/` | Real-data and synthetic experiments, one runner per pre-registration |
| `colab/` | Google Colab runner (`nadir_colab.py`, `NADIR_Colab.ipynb`) and GPU scripts |
| `matlab/` | Second implementations in MATLAB used for cross-validation (see the AI-use note below) |
| `arayuz/` | NADİR interactive scanner (local web interface) |
| `araclar/` | Tools: number audit, pre-registration counter, downloaders, packaging |
| `makale_sekil/` | Scripts that regenerate the paper figures. From the package alone: paper Figs 1, 2 and 5 and Supplementary Figs S1 and S3 (`sekil_2.py`, `sekil_7.py`, `sekil_1.py`, `sekil_5.py`, `ek_sekil_1.py`). Fig. 3 (`sekil_4.py`), Fig. 4 (`sekil_3.py`) and Supplementary Fig. S2 (`sekil_6.py`) also need the downloaded raw data |
| `testler/` | Automated tests (pytest, 751; all pass with the downloaded raw data; those that need it are skipped without it) |
| `docs/superpowers/specs/` | **Pre-registrations**, committed before the corresponding results were seen |
| `docs/sonuclar/` | Result records for every experiment, failed gates included |
| `docs/makale/on_kayit_kaydi.md` | Pre-registration record (Turkish): 194 gates from 54 pre-registrations, 55 failed |
| `docs/REPRODUCE.md` | How to recompute every result in the paper, stage by stage |
| `docs/PREREGISTRATION_GATES.md` | The same record in English: every gate with criterion, result, verdict and record file |

## Install and test (local)

```bash
python -m venv .venv
.venv/Scripts/pip install -r requirements.txt        # Windows; .venv/bin/pip elsewhere
.venv/Scripts/python -m pytest testler                # full suite about 7 min
```

Python ≥ 3.12. Long runners use six processes by default. Set `NADIR_SUREC=auto` to use every core, or give a number.

## Run the whole engine with one command

```bash
python -I -X utf8 gercek/calistir.py <file or folder> --cikti <output folder> [--isci 6] [--fikirsiz]
```

Every `.fil` file in the input passes through the whole chain in order: type recognition and SHA-256 lock, source link and
DM window, the core decomposition loop with differential diagnosis (forward data and eight risk null worlds), bright-burst
mask, chunk noise classes with the frozen false-alarm thresholds, final label, and for unexplained candidates the promotion
rule and the idea engine (`--fikirsiz` skips the idea engine). Rejected files are listed with their reason, never dropped.
The output folder gets `rapor.json` (every candidate with its label, class and mask flag) and `rapor.md` (a summary table).
Finished jobs are written to disk, so an interrupted run resumes where it stopped.

The thresholds and the diagnosis table were calibrated on Lovell data of FRB 20121102A; on any other source or telescope the
report says so, and the thresholds must not be taken as calibrated there. Heimdall and FETCH are not part of the chain; they
were run separately on Colab only for the method comparison. On the 31 Lovell files the command takes about 1.5 h with six
processes and reproduces the chain exam exactly (`docs/sonuclar/calistir.md`; its report is shipped in `data/calistir_lovell/`).

## Interactive interface (local)

```bash
.venv/Scripts/python arayuz/sunucu.py 8765
```

Then open http://127.0.0.1:8765 in a browser. The server listens only on this computer. Three pages:

- `/` — Discovery Engine: load a SIGPROC `.fil` or dimuon `.csv` file (your file is only read), check how the engine
  recognized it, pick a catalogue, set parameters and watch a live scan with per-candidate tests and explanations.
- `/studyo` — Discovery Studio: the same engine with a data library, a findings map and step-by-step explanations.
- `/eski` — the earlier panel for the FRB 20121102A Arecibo days and the CMS dimuon spectrum (needs the downloaded data).

Code identifiers and comments are in Turkish (the language of development); the interface, README, paper and
pre-registration table (`docs/PREREGISTRATION_GATES.md`) are in English.

## Run on Google Colab

1. Put `nadir-<version>.zip` and `colab/nadir_colab.py` in `MyDrive/nadir/` on Google Drive.
2. Open `colab/NADIR_Colab.ipynb` in Colab, choose the jobs and run all cells.
3. Each job uses every available core and writes its outputs to `MyDrive/nadir/cikti/` and its logs to
   `MyDrive/nadir/gunluk/`. Finished jobs are marked in `MyDrive/nadir/bitti/`, so a rerun after a disconnect continues
   where it stopped.

List of jobs: `python colab/nadir_colab.py --liste`.

## Data

Raw data are not included. All datasets are public:

- Arecibo PUPPI observations of FRB 20121102A (Aggarwal et al. 2021).
- Lovell Telescope observations of FRB 20121102A (Rajwade et al. 2020), Zenodo doi:10.5281/zenodo.3974768.
- CMS Run2010B dimuon events, CERN Open Data doi:10.7483/OPENDATA.CMS.CB8H.MFFA.
- Breakthrough Listen Voyager 1 on–off cadence (BL public data archive).
- Kepler long-cadence light curves of KIC 8462852 and KIC 3542116 (MAST).

Downloaders are in `araclar/` (e.g. `araclar/indir_47bc.py`). Downloaded files are treated as untrusted: they are read with
`python -I`, never unpickled, and never modified.

## Reproducing the paper

- `python araclar/sayi_denetimi.py` re-reads headline numbers from the small result files shipped under `data/` and compares them with the values the paper states, which are written into the script (it does not open the documents). It does not recompute them from raw data; for that see `docs/yeniden-uretim.md` and the download scripts.
- `python araclar/on_kayit_say.py` recounts the pre-registered gates.
- `docs/yeniden-uretim.md` lists, for each result, the command, output, place (local or Colab) and run time.
- `python makale_sekil/hepsi.py` regenerates all figures when the raw data have been downloaded; from the package alone paper Figs 1, 2 and 5 and Supplementary Figs S1 and S3 can be made (see the `makale_sekil/` row above for the file names).

## Authorship, tools and licence

Mert Baran Aslan (m.baranaslan0@gmail.com), Department of Electrical and Electronics Engineering, Fırat University,
Elazığ, Türkiye. The author conceived the project and its ideas, designed the approach and directed the
work. Claude (Anthropic) was used for literature search, to write and debug the code under the author's direction and to
help draft documents. The author ran the MATLAB checks and Colab runs, checked the results and takes responsibility for
the content.
The development history, which also holds private notes, is not public; pre-registration dates are listed in
`docs/PREREGISTRATION_GATES.md`. In this public copy, short quoted approval messages from the author are replaced by
"[onay]" (approval); criteria, numbers and results are unchanged.

Released under the MIT licence (`LICENSE`). Archived at Zenodo: [doi:10.5281/zenodo.24607191](https://doi.org/10.5281/zenodo.24607191) (all versions; the first submission of the paper used release v1.0.5, doi:10.5281/zenodo.24683168; v1.1.0 adds the whole-engine chain and the one-command entry point). To cite, see `CITATION.cff`.
