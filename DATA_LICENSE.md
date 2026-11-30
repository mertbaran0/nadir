# Data licences

The code in this repository is released under the MIT licence (`LICENSE`). Some files under `data/` are derived from
third-party data and keep the licence of their source:

| Files | Derived from | Licence | Changes |
|---|---|---|---|
| `data/lovell/**`, `data/f4/**`, `data/standart72/**` (candidate tables, scores, image arrays such as `resimler_lovell.npz`) | Lovell Telescope observations of FRB 20121102A, Rajwade et al. 2020, Zenodo doi:10.5281/zenodo.3974768 | CC BY 4.0 | Channel-permuted null worlds, cleaning, dedispersion, candidate search and 64 × 64 image cut-outs made by this code |
| `data/gercek/**`, `data/model/**` (scores and weights trained on candidates) | Arecibo observations of FRB 20121102A, Aggarwal et al. 2021, doi:10.5281/zenodo.5029530 | as stated by the source | Candidates, null worlds and network weights made by this code |
| `data/bl73/**`, `data/bl73_liste/zhang2018_tablo2.csv` | Breakthrough Listen GBT 4–8 GHz observation of FRB 20121102A; burst list of Zhang et al. 2018 (ApJ 866, 149), table 2, from seti.berkeley.edu/frb-machine | CC BY 4.0 | Candidate tables and scores made by this code; the list CSV is unchanged |
| `data/bl73_liste/gajjar2018_zhang_satir.csv` | Burst labels of Gajjar et al. 2018 (ApJ 863, 2), table 1, matched to rows of the Zhang et al. list | made by this project | Only labels and row numbers; the table itself is not redistributed (its times equal the Zhang list within 0.07 ms) |
| `data/bl73_liste/atel10675.csv` | Burst times of ATel #10675 (Gajjar et al. 2017) | quoted with attribution | Copied by hand from the ATel table |
| `data/parcacik/**` | CMS 2010 dimuon open data, doi:10.7483/OPENDATA.CMS.CB8H.MFFA | CC0 | Histograms and fit results |
| `data/bl/**`, `data/kepler/**` summaries | Breakthrough Listen public archive; Kepler light curves at MAST | as stated by the source | Summary statistics |

Raw data files are not included; download scripts are in `araclar/`.
