"""Kimlik ekseni ve yan bantlar (19. dal; beyin fırtınası 6, kullanıcının "kimlik" fikri; ön kayıt:
docs/superpowers/specs/2026-11-12-kimlik-yan-bant-design.md). Hedef kaynağın gerçek sinyali bir kimlik taşır (burada
DM ≈ 565); kimlik bölgesi K dışındaki "yan bantlarda" (Y) kabul edilen adaylar ileri verinin KENDİ yanlış alarmlarıdır.
Yanlışların DM'deki biçimi (taşıma oranı) sıfır dünyalardan ölçülür; yan bant sayısı K'ye taşınarak beklenen yanlış ve
aday başına q değeri bulunur. Parçacık fiziğindeki yan bant zemin kestiriminin karşılığı. Bağlı: numpy.
"""
from __future__ import annotations

import json
import os
import sys

if __package__ in (None, ""):
    sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import numpy as np

K = (540.0, 600.0)
Y = ((455.0, 530.0), (610.0, 645.0))


def bolge(dm: float) -> str:
    if K[0] <= dm <= K[1]:
        return "K"
    if any(a <= dm <= b for a, b in Y):
        return "Y"
    if Y[0][0] <= dm <= Y[1][1]:
        return "pay"
    return "dis"


def tasima_orani(dm_yanlis) -> float:
    """r = (K'deki yanlış) / (Y'deki yanlış); sıfır dünya adaylarından."""
    b = [bolge(float(d)) for d in dm_yanlis]
    nk, ny = b.count("K"), b.count("Y")
    return nk / ny if ny else float("nan")


def poisson_sinir(n: int, guven: float = 0.90) -> tuple[float, float]:
    """Poisson ortalaması için merkezi güven aralığı (kesin; ki-kare yerine sayısal ters çevirme, scipy'siz)."""
    a = (1 - guven) / 2

    def cdf(mu, k):  # P(X ≤ k | mu)
        t, s = np.exp(-mu), 0.0
        for i in range(k + 1):
            s += t
            t *= mu / (i + 1)
        return s

    def kok(f, lo, hi):
        for _ in range(200):
            m = (lo + hi) / 2
            lo, hi = (m, hi) if f(m) > 0 else (lo, m)
        return (lo + hi) / 2

    # alt sınır: P(X ≥ n | μ) = a; fonksiyon μ'ya göre azalır, kok() pozitif tarafı sağa iter
    alt = 0.0 if n == 0 else kok(lambda mu: a - (1 - cdf(mu, n - 1)), 0.0, n + 50.0)
    ust = kok(lambda mu: cdf(mu, n) - a, 0.0, n + 50.0 + 10 * np.sqrt(n + 1))
    return float(alt), float(ust)


def yan_bant_q(dm, puan, r: float, aday_mi=None):
    """Kabul edilmiş adaylar (dm, puan) için K'deki her adayın yan bant q değeri; K dışı nan.
    aday_mi: payda için kullanılacak alt küme (ör. yalnız katalog dışı); varsayılan tümü. Döner: (q, μ_K)."""
    dm, puan = np.asarray(dm, float), np.asarray(puan, float)
    b = np.array([bolge(d) for d in dm])
    say = np.ones(dm.size, bool) if aday_mi is None else np.asarray(aday_mi, bool)
    k, y = b == "K", b == "Y"
    q = np.full(dm.size, np.nan)
    idx = np.flatnonzero(k & say)
    ham = np.array([r * np.sum(y & (puan >= puan[i])) / max(np.sum(k & say & (puan >= puan[i])), 1) for i in idx])
    sira = np.argsort(puan[idx])                 # en düşük puandan en yükseğe; q yüksek puana doğru küçülür
    en = np.inf
    for j in sira:
        en = min(en, ham[j])
    # monoton: q(s) = puanı ≤ s olan eşiklerdeki en küçük değer (daha güçlü aday daha zayıfından kötü olamaz)
    sirali = idx[sira]
    qq = np.minimum.accumulate(ham[sira])
    q[sirali] = np.minimum(qq, 1.0)
    return q, float(r * np.sum(y))


def calistir() -> dict:
    """Keşif: 18. dalın CNN'inin kabul ettiği ileri adaylar ve aynı eşikteki sıfır dünya adayları."""
    kok = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    D = lambda *p: os.path.join(kok, "data", "gercek", *p)
    R = np.load(D("derin_ag", "resimler.npz"))
    P = np.nan_to_num(np.load(D("derin_ag", "puanlar.npz"))["tam"])
    M = np.load(D("derin_ag", "meta.npz"))["maskeli"]
    s = json.load(open(D("derin_ag", "sonuc.json"), encoding="utf-8"))
    es = {g: o["esik"] for g, o in s["tam"]["gunler"].items()}
    ust = np.array([P[i] >= es[g] for i, g in enumerate(R["gun"])])
    bc = np.isin(R["yon"], [f"d{i}" for i in range(9, 25)]) & (R["kaynak"] == "dunya_aday") & ~M & ust
    il = (R["yon"] == "ileri") & ust
    r = tasima_orani(R["dm"][bc])
    from gercek.katalog import katalog_oku
    from gercek.kiyas import Aday, eslestir
    kat = katalog_oku()
    katalogda = np.zeros(len(P), bool)
    for g in es:
        i = np.flatnonzero(il & (R["gun"] == g))
        ad = [Aday(float(R["t_s"][k]), float(R["dm"][k]), float(R["w_s"][k]), float(R["snr"][k])) for k in i]
        es_id = {id(v) for v in eslestir([d for d in kat if d.gun == g], ad).values()}
        for k, a in zip(i, ad):
            katalogda[k] = id(a) in es_id
    i = np.flatnonzero(il)
    dm, p, kd = R["dm"][i], P[i], katalogda[i]
    b = np.array([bolge(d) for d in dm])
    # puan ölçeği güne göre değişir (iki günün modeli ayrı); q her günde ayrı hesaplanır, r ortak
    gi = R["gun"][i]
    q_disi = np.full(dm.size, np.nan)
    mu = 0.0
    for g in es:
        m = gi == g
        qq, mm = yan_bant_q(dm[m], p[m], r, aday_mi=~kd[m])
        q_disi[m] = qq
        mu += mm
    T = (5967.1 + 5545.3) / 3600
    n_y = int(np.sum(b == "Y"))
    alt, ustb = poisson_sinir(n_y)
    nb = np.array([bolge(d) for d in R["dm"][bc]])
    sifir_saatte = 1.0
    ileri_saatte = (n_y + mu) / T
    return {"r": r, "sifir_K": int(np.sum(nb == "K")), "sifir_Y": int(np.sum(nb == "Y")),
            "N_Y": n_y, "N_Y_90": [alt, ustb], "N_K": int(np.sum(b == "K")), "N_K_disi": int(np.sum((b == "K") & ~kd)),
            "katalog_Y": int(np.sum((b == "Y") & kd)), "mu_K": mu, "mu_K_90": [r * alt, r * ustb],
            "ileri_yanlis_saatte": ileri_saatte, "sifir_yanlis_saatte": sifir_saatte,
            "destekli": int(np.sum((q_disi <= 0.05) & ~kd & (b == "K"))),
            "adaylar": sorted([{"gun": str(R["gun"][j]), "t_s": float(R["t_s"][j]), "dm": float(R["dm"][j]),
                                "snr": float(R["snr"][j]), "puan": float(P[j]), "q_yb": float(q_disi[n])}
                               for n, j in enumerate(i) if (b[n] == "K") and not kd[n]], key=lambda a: a["q_yb"])}


if __name__ == "__main__":
    s = calistir()
    kok = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    with open(os.path.join(kok, "data", "gercek", "derin_ag", "yan_bant.json"), "w", encoding="utf-8") as f:
        json.dump(s, f, ensure_ascii=False, indent=1)
    print(json.dumps({k: v for k, v in s.items() if k != "adaylar"}, ensure_ascii=False, indent=1))
