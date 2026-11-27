"""Parçacık modülünün sayısal çekirdeği (17. dal, ikinci alan): iki-müon olaylarından değişmez kütle histogramı (ln m
ızgarası), olay karıştırma ve aynı-yük sıfır dünyaları, kayan medyan zemin ve Gauss çekirdekli tümsek araması.
FRB'deki "dedispersiyon + kutu süzgeci"nin karşılığı: iki müonu görelilik yasasıyla birleştir (kütle), sonra bilinen
genişlikte bir çekirdekle yığılma ara. Bağlı: yalnız numpy (CSV okuma csv modülüyle).
"""
from __future__ import annotations

import csv

import numpy as np

M_ALT, M_UST = 2.0, 110.0
N_KUTU = 800                                    # Δln m ≈ 0.0050 → kutu başına %0.5
KENAR = np.linspace(np.log(M_ALT), np.log(M_UST), N_KUTU + 1)
MERKEZ = 0.5 * (KENAR[1:] + KENAR[:-1])
ZEMIN_PENCERE = 61                              # kutu (~±%15 kütle); tümseklerden (birkaç kutu) çok geniş
ZEMIN_YUMUSAT = 11
GENISLIKLER = (0.005, 0.01, 0.02, 0.04)         # σ(ln m): %0.5–4; dedektör çözünürlüğü ~%1–2 civarı (fiziksel ön bilgi)

# Parçacık Verileri Grubu (PDG) kütleleri, GeV — "bilinen cevap"
PDG = {"J/psi": 3.0969, "psi(2S)": 3.6861, "Upsilon(1S)": 9.4603, "Upsilon(2S)": 10.0233,
       "Upsilon(3S)": 10.3552, "Z": 91.1876}


def oku(yol: str) -> dict[str, np.ndarray]:
    """CMS iki-müon CSV'si → sütun dizileri (müon 1 ve 2 için E, px, py, pz, Q; ayrıca M)."""
    with open(yol, encoding="ascii") as f:
        r = csv.reader(f)
        bas = [h.strip() for h in next(r)]
        satir = list(r)
    a = np.array(satir, dtype=object)
    i = {h: k for k, h in enumerate(bas)}
    al = lambda h, t=float: np.array(a[:, i[h]], dtype=t)
    return {"E1": al("E1"), "px1": al("px1"), "py1": al("py1"), "pz1": al("pz1"), "Q1": al("Q1", int),
            "E2": al("E2"), "px2": al("px2"), "py2": al("py2"), "pz2": al("pz2"), "Q2": al("Q2", int),
            "M": al("M"), "Run": al("Run", int), "Event": al("Event", int)}


def kutle(E1, px1, py1, pz1, E2, px2, py2, pz2) -> np.ndarray:
    """İki parçacığın değişmez kütlesi: m² = (E1+E2)² − |p1+p2|²."""
    m2 = (E1 + E2) ** 2 - (px1 + px2) ** 2 - (py1 + py2) ** 2 - (pz1 + pz2) ** 2
    return np.sqrt(np.clip(m2, 0.0, None))


def histogram(m: np.ndarray) -> np.ndarray:
    m = np.asarray(m, float)
    m = m[(m >= M_ALT) & (m < M_UST)]
    return np.histogram(np.log(m), bins=KENAR)[0].astype(np.float64)


def zit_yuk(d) -> np.ndarray:
    return d["Q1"] * d["Q2"] < 0


def karistir(d, secim: np.ndarray, n: int, tohum: int) -> np.ndarray:
    """Olay karıştırma: seçili olaylardan rastgele (i, j ≠ i) çiftleri; i'nin 1. müonu + j'nin 2. müonu, zıt yük
    şartıyla. Bir parçacığın bozunmasından gelen kütle ilişkisi yok olur; tek müon dağılımları kalır. [2, 110) GeV
    aralığına düşen n çift dönene kadar çekilir."""
    rng = np.random.default_rng(tohum)
    idx = np.flatnonzero(secim)
    out = []
    kalan = n
    while kalan > 0:
        k = int(kalan * 2.5) + 1000
        i, j = rng.choice(idx, k), rng.choice(idx, k)
        ok = (i != j) & (d["Q1"][i] * d["Q2"][j] < 0)
        i, j = i[ok], j[ok]
        m = kutle(d["E1"][i], d["px1"][i], d["py1"][i], d["pz1"][i], d["E2"][j], d["px2"][j], d["py2"][j], d["pz2"][j])
        m = m[(m >= M_ALT) & (m < M_UST)]
        out.append(m[:kalan])
        kalan -= min(kalan, m.size)
    return np.concatenate(out)


def kayan_medyan(x: np.ndarray, w: int) -> np.ndarray:
    h = w // 2
    p = np.pad(x, h, mode="edge")
    from numpy.lib.stride_tricks import sliding_window_view
    return np.median(sliding_window_view(p, w), axis=-1)


def zemin(n: np.ndarray) -> np.ndarray:
    """Pürüzsüz zemin: geniş kayan medyan + kısa hareketli ortalama (tümsekler birkaç kutu; medyanı oynatmaz)."""
    b = kayan_medyan(np.asarray(n, float), ZEMIN_PENCERE)
    k = np.ones(ZEMIN_YUMUSAT) / ZEMIN_YUMUSAT
    return np.convolve(np.pad(b, ZEMIN_YUMUSAT // 2, mode="edge"), k, mode="valid")


def _cekirdek(s: float) -> np.ndarray:
    dx = KENAR[1] - KENAR[0]
    h = int(np.ceil(4 * s / dx))
    u = np.arange(-h, h + 1) * dx
    return np.exp(-0.5 * (u / s) ** 2)


def tara(n: np.ndarray, b: np.ndarray, genislikler=GENISLIKLER) -> np.ndarray:
    """Her kutu ve genişlik için z = Σ k·(n − b) / sqrt(Σ k²·b) (Poisson). Döner: (genişlik, kutu) z dizisi.
    Kenarlarda (çekirdeğin ±3σ'sı aralığın dışına taşan kutular) z = −inf."""
    r = np.asarray(n, float) - b
    z = np.full((len(genislikler), r.size), -np.inf)
    for g, s in enumerate(genislikler):
        k = _cekirdek(s)
        pay = np.convolve(r, k[::-1], mode="same")
        # Poisson varyansı için kutu başına en az 1 sayım tabanı: zeminin sıfıra indiği seyrek kuyrukta z patlamasın
        # (temkinli; eşik zaten sıfır dünyalardan ampirik seçilir)
        payda = np.sqrt(np.convolve(np.clip(b, 1.0, None), (k ** 2)[::-1], mode="same"))
        kenar = int(np.ceil(3 * s / (KENAR[1] - KENAR[0])))
        zz = pay / payda
        zz[:kenar] = -np.inf
        zz[r.size - kenar:] = -np.inf
        z[g] = zz
    return z


def tumsekler(z: np.ndarray, esik: float, genislikler=GENISLIKLER) -> list[dict]:
    """Eşiği aşan yerel tepeler; bir tümsek, en büyük z'yi veren genişlikte raporlanır. Aynı yere düşen (2σ'dan yakın)
    tepeler birleştirilir (en büyük z kalır)."""
    en = z.max(0)
    g = z.argmax(0)
    adaylar = [(float(en[i]), i) for i in range(1, en.size - 1)
               if en[i] >= esik and en[i] >= en[i - 1] and en[i] >= en[i + 1]]
    adaylar.sort(reverse=True)
    secilen: list[dict] = []
    for zz, i in adaylar:
        s = genislikler[g[i]]
        if all(abs(MERKEZ[i] - np.log(t["m"])) > 2 * max(s, t["sigma_ln"]) for t in secilen):
            secilen.append({"m": float(np.exp(MERKEZ[i])), "z": zz, "sigma_ln": float(s), "kutu": int(i)})
    return sorted(secilen, key=lambda t: t["m"])


def en_buyuk_z(n: np.ndarray) -> float:
    """Bir spektrumun (sıfır dünya) taramadaki en büyük z'si — kalibrasyon istatistiği."""
    return float(tara(n, zemin(n)).max())


def eslestir(tumsek: list[dict], pdg=PDG) -> list[dict]:
    """Her tümsek için en yakın PDG kütlesi; |Δln m| ≤ 2·σ_ln ise eşleşmiş, yoksa BİLİNMİYOR."""
    out = []
    for t in tumsek:
        ad, m0 = min(pdg.items(), key=lambda kv: abs(np.log(kv[1]) - np.log(t["m"])))
        d = abs(np.log(m0) - np.log(t["m"]))
        out.append({**t, "pdg": ad if d <= 2 * t["sigma_ln"] else "BILINMIYOR", "pdg_m": m0, "dlnm": float(d)})
    return out
