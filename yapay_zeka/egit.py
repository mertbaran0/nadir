"""İmza tarayıcının eğitimi: standartlaştır → lojistik ve MLP eğit → doğrulamada makro-F1 ile seç → sıcaklık (doğrulama NLL)
→ Mahalanobis açık küme (eğitim merkezleri, doğrulama yüzdelikleri) → JSON paket. Sınav ve açık küme hiç görülmez.
Bağlı: cekirdek.ogrenme, yapay_zeka.veri_kumesi.
"""
from __future__ import annotations

import datetime
import os
import sys

if __package__ in (None, ""):
    sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import numpy as np

from cekirdek.ogrenme import MLP, LojistikRegresyon, MahalanobisAcikKume, Standartlastirici, model_kaydet, sicaklik_bul

MODEL_YOLU = os.path.join("moduller", "rf", "model", "imza_tarayici_v2.json")
ADIM = 3000
GIZLI = 32


def makro_f1(y: np.ndarray, t: np.ndarray, k: int) -> float:
    f = []
    for c in range(k):
        tp = np.sum((t == c) & (y == c))
        fp = np.sum((t == c) & (y != c))
        fn = np.sum((t != c) & (y == c))
        f.append(2 * tp / (2 * tp + fp + fn) if tp + fp + fn else 1.0)
    return float(np.mean(f))


def karisiklik(y: np.ndarray, t: np.ndarray, k: int) -> np.ndarray:
    M = np.zeros((k, k), int)
    np.add.at(M, (y, t), 1)
    return M


def bolumle(veri: dict, siniflar: list[str], sutun=None) -> dict:
    """kume → (X, y); y sınıf sırasına göre tamsayı. sutun: kullanılacak özellik indeksleri (ablation)."""
    X = veri["X"] if sutun is None else veri["X"][:, sutun]
    out = {}
    for k in ("egitim", "dogrulama", "sinav"):
        s = veri["kume"] == k
        out[k] = (X[s], np.array([siniflar.index(c) for c in veri["sinif"][s]], int))
    out["acik"] = (X[veri["kume"] == "acik"], veri["sinif"][veri["kume"] == "acik"])
    return out


def egit(veri: dict, siniflar: list[str], sutun=None, adim: int = ADIM, tohum: int = 0) -> tuple[dict, dict]:
    """Eğitilmiş paket ve seçim bilgisi. Model seçimi yalnız doğrulama kümesiyle."""
    b = bolumle(veri, siniflar, sutun)
    (Xe, ye), (Xd, yd) = b["egitim"], b["dogrulama"]
    k = len(siniflar)
    olcek = Standartlastirici().uydur(Xe)
    Ze, Zd = olcek.donustur(Xe), olcek.donustur(Xd)
    adaylar = {"lojistik": LojistikRegresyon(k).egit(Ze, ye, adim=adim),
               "mlp": MLP(k, gizli=GIZLI, tohum=tohum).egit(Ze, ye, adim=adim, oran=0.01)}
    f1 = {a: makro_f1(yd, m.logit(Zd).argmax(1), k) for a, m in adaylar.items()}
    secilen = max(f1, key=f1.get)
    model = adaylar[secilen]
    T = sicaklik_bul(model.logit(Zd), yd)
    acik = MahalanobisAcikKume().uydur(Ze, ye, Zd, yd)
    bilgi = {"tarih": datetime.date.today().isoformat(), "secilen": secilen, "dogrulama_makro_f1": f1,
             "n_egitim": int(len(ye)), "n_dogrulama": int(len(yd)), "sicaklik": T,
             "ozellik_sutunlari": None if sutun is None else list(map(int, sutun))}
    return {"siniflar": list(siniflar), "olcek": olcek, "model": model, "sicaklik": T, "acik_kume": acik,
            "bilgi": bilgi}, adaylar


if __name__ == "__main__":
    from yapay_zeka.veri_kumesi import SINIFLAR, kume_oku
    veri = kume_oku(os.path.join("data", "yapay_zeka", "ornekler.csv"))
    paket, _ = egit(veri, SINIFLAR)
    os.makedirs(os.path.dirname(MODEL_YOLU), exist_ok=True)
    model_kaydet(MODEL_YOLU, paket)
    print(MODEL_YOLU, paket["bilgi"])
