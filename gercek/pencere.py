"""Türden bağımsız çok ölçekli pencere temsili (30. dal, bilinmeyen dedektörü Aşama 2; Aşama 1'in darboğazı FRB'ye özgü
görüntülerdi): bir anın etrafında dağıtılmamış (dedisperse edilmemiş) ham dinamik tayfın 0.1, 0.5 ve 2 s'lik pencereleri,
her biri 64 kanal × 64 zaman kutusuna indirilir ve pencere içinde sağlam (medyan/MAD) ölçeklenir. DM, darbe biçimi ya da süre
varsaymaz; uzun ton, periyodik dizi ve ters süpürme de görünür. Kanal sayısı farklı aletler 64 satıra ortalanır.
Bağlı: numpy.
"""
from __future__ import annotations

import numpy as np

OLCEKLER = (0.1, 0.5, 2.0)      # saniye
KUTU = 64
SATIR = 64


def _satir64(x: np.ndarray, m: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """Kanal ekseni 64 satıra: kanal sayısı 64 ise aynen; değilse bitişik gruplar ortalanır (aktif kanal sayısıyla ağırlıklı)."""
    if x.shape[0] == SATIR:
        return x, m
    gruplar = np.array_split(np.arange(x.shape[0]), SATIR)
    y = np.zeros((SATIR, x.shape[1]))
    ym = np.zeros(SATIR, bool)
    for i, g in enumerate(gruplar):
        a = g[m[g]]
        if a.size:
            y[i] = x[a].mean(0)
            ym[i] = True
    return y, ym


def cok_olcekli(z: np.ndarray, m: np.ndarray, geo, merkez: int, olcekler=OLCEKLER) -> np.ndarray:
    """z: normalleştirilmiş (isteğe bağlı temizlenmiş) kanal × örnek; merkez: pencerenin orta örneği. Dönüş (ölçek, 64, 64)."""
    z = np.asarray(z, np.float64)
    m = np.asarray(m, bool)
    out = np.zeros((len(olcekler), SATIR, KUTU), np.float32)
    for k, L in enumerate(olcekler):
        bw = max(int(round(L / geo.tsamp_s / KUTU)), 1)
        bas = int(merkez) - (KUTU // 2) * bw
        a0, a1 = max(bas, 0), min(bas + KUTU * bw, z.shape[1])
        if a1 <= a0:
            continue
        parca = np.zeros((z.shape[0], KUTU * bw))
        parca[:, a0 - bas:a1 - bas] = z[:, a0:a1]
        gecerli = np.zeros(KUTU * bw, bool)
        gecerli[a0 - bas:a1 - bas] = True
        y = parca.reshape(z.shape[0], KUTU, bw).mean(-1) * np.sqrt(bw)       # σ = 1 ölçeğini korur
        y, ym = _satir64(y, m)
        kutu_gecerli = gecerli.reshape(KUTU, bw).all(-1)
        akt = y[ym][:, kutu_gecerli]
        if akt.size:
            med = float(np.median(akt))
            mad = 1.4826 * float(np.median(np.abs(akt - med)))
            y = (y - med) / (mad if mad > 0 else 1.0)
        y[~ym] = 0.0
        y[:, ~kutu_gecerli] = 0.0
        out[k] = y
    return out


def merkezler(n_ornek: int, tsamp_s: float, adim_s: float = 2.0, kenar_s: float = 1.0) -> list[int]:
    """Parça içinde örtüşmeyen pencere merkezleri: kenardan kenar_s içeride, adim_s aralıkla."""
    a, d = int(round(kenar_s / tsamp_s)), int(round(adim_s / tsamp_s))
    return list(range(a, n_ornek - a + 1, d))


# ---------------------------------------------------------------- Aşama 3: DM–zaman kademesi (duyarlı, yönden bağımsız)

DMT_DM = np.linspace(-1000.0, 1000.0, 64)      # negatif DM: ters süpürme; ~0: dağılmasız; pozitif: gök kaynaklı


def dm_serileri(z: np.ndarray, m: np.ndarray, geo, dmler=DMT_DM) -> np.ndarray:
    """Her DM için kanal toplamı (taramadaki kaydir_topla; negatif DM de olur). Dönüş (DM, örnek)."""
    from gercek.kanit import kaydir_topla
    return np.stack([kaydir_topla(np.asarray(z, np.float64), m, geo, float(d))[0] for d in dmler])


def dmt_cok_olcekli(seriler: np.ndarray, geo, merkez: int, olcekler=OLCEKLER) -> np.ndarray:
    """DM–zaman penceresi (ölçek, 64 DM, 64 kutu); üst satır en büyük DM. Ham kademeyle aynı kutulama ve sağlam ölçek."""
    return cok_olcekli(np.asarray(seriler)[::-1], np.ones(len(seriler), bool), geo, merkez, olcekler)


def dmt_merkezi(desen: np.ndarray, m: np.ndarray, geo, dmler=DMT_DM) -> int:
    """Gürültüsüz desenin hizalanmış enerjisinin tepe yaptığı zaman (DM ızgarasında en iyi DM): DM–zaman kademesinin
    döşemeli taramadaki doğal pencere merkezi (ön kayıt Aşama 3)."""
    s = dm_serileri(desen, m, geo, dmler)
    return int(np.unravel_index(np.argmax(s), s.shape)[1])

