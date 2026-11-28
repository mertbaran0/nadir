# Network weights (released)

The convolutional network of the paper (two-channel image, three convolutional blocks; architecture in `colab/agirlik_e4.py`
and the Methods). Weights are stored without pickle as NumPy `.npz` (parameter names with `.` replaced by `__`; `T` is the
temperature). Load with `np.load(path, allow_pickle=False)`.

| File | Model | SHA-256 |
|---|---|---|
| `data/model/agirlik_arecibo_57644.npz` | Arecibo day model trained on MJD 57644 (seed 18); scores 57645; frozen for Lovell | 3d97ffd4013d1253c2126f1fab579185fa0c49fd552e58c09bd268f269a0f544 |
| `data/model/agirlik_arecibo_57645.npz` | Arecibo day model trained on MJD 57645 (seed 18); scores 57644; frozen for Lovell | 7787c48ae5cd9c59237d566bb05e3303ed85f1a7b989dbf11f4b730433973a92 |
| `data/model/agirlik_lovell_B.npz` | Same recipe retrained on Lovell worlds (the failed variant, 8/24) | 5fab43add260ab6c27fb38c027ccd64592c4bea4e5c2eab0f8527e2153601f1e |

With these weights, cross-scored by day, the engine recovers 120 of 133 catalogued Arecibo bursts at one false alarm per hour of
null worlds (`docs/sonuclar/derin_ag.md`, E4). The paper's headline (119) is from the pre-registered training run, whose weights
were not saved; the two runs share 117 bursts.

**Scoring without PyTorch.** `gercek/ag_numpy.py` runs the same network (three convolution blocks with batch normalisation,
global average pooling, two dense layers, temperature-scaled softmax) in NumPy from these files. Averaged over the two Arecibo
day models it reproduces the stored Lovell scores (`data/lovell/ag/puanlar_lovell_s2.npz`, PyTorch on Colab) for all 1 330
candidates with a largest difference of 1.9 × 10⁻⁶ (test `testler/test_ag_numpy.py`).
