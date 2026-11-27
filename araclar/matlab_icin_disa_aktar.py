"""Oyuncak verisini çekirdekle ayrıştırıp sonuçları MATLAB'ın okuyacağı CSV'lere yazar.
Python'un hesapladığı iki doğrulama değerini (yeniden birleştirme hatası, ters iz korelasyonu) basar; MATLAB aynılarını
bağımsız hesaplar. Bağlı: cekirdek, moduller.oyuncak.
"""
from __future__ import annotations

import os
import sys

if __package__ in (None, ""):  # "python araclar/..." ile doğrudan çalıştırılınca proje kökünü yola ekle
    sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import numpy as np

from cekirdek.dongu import LoopConfig, run
from cekirdek.puanlayici import RuleBasedScorer
from moduller.oyuncak import ToyModule


def export(src: str, outdir: str) -> tuple[float, float]:
    m = ToyModule()
    res = run(m, m.read(src), RuleBasedScorer(), LoopConfig(block_size=2048, overlap=128))
    orig = m.as_array(m.read(src).payload)
    comps = np.column_stack([m.as_array(c.materialize()) for c in res.components])
    resid = m.as_array(res.residual)

    os.makedirs(outdir, exist_ok=True)
    for name, arr in (("orijinal", orig), ("bilesenler", comps), ("kalinti", resid)):
        np.savetxt(os.path.join(outdir, f"{name}.csv"), arr, fmt="%.17g", delimiter=",")

    recon = comps.sum(axis=1) + resid
    err = float(np.max(np.abs(orig - recon)) / np.max(np.abs(orig)))
    corr = float(np.corrcoef(resid, comps[:, -1])[0, 1])  # son kabul edilen bileşen (sinüs)
    return err, corr


if __name__ == "__main__":
    src = os.path.join("data", "oyuncak.npz")
    if not os.path.isfile(src):
        raise SystemExit("Önce şunu çalıştırın: python araclar/oyuncak_veri_uret.py")
    err, corr = export(src, os.path.join("data", "matlab"))
    print("CSV'ler yazıldı: data\\matlab\\")
    print("MATLAB betiğine yapıştırılacak iki satır:")
    print(f"py_recombine_hata = {err:.17g};")
    print(f"py_ters_iz_korelasyonu = {corr:.17g};")
