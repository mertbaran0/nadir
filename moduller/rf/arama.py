"""RF arama araçları: DM ızgarası, tamsayı kaydırmalı dedispersiyon, yerel tabanlı kutu taraması (2^n'den sık genişlikler),
kaba-ince tek darbe araması, bir olay penceresi için DM eğrisi (dispersiyon sınavı) ve periyot bulma.
Bağlı: moduller.rf.ayarlar, sentetik.olcum (dedispersiyon ve kayan medyan tanımları).
"""
from __future__ import annotations

from dataclasses import dataclass

import numpy as np

from moduller.rf.ayarlar import ARKA_PLAN_PENCERE_S, DM_MAX, KABA_KAT, KUTU_IZGARASI, TAYF_KAT
from sentetik.fizik import K_DM, dm_gecikme_s
from sentetik.olcum import dedisperse as _dedisperse
from sentetik.olcum import kayan_medyan


@dataclass(frozen=True)
class Bulgu:
    snr: float
    dm: float
    t0_ornek: int
    w_ornek: int


def dm_izgarasi(geo, dm_max: float = DM_MAX) -> np.ndarray:
    """Bant boyu gecikme farkı ardışık DM'ler arasında 1 örnek olacak adım."""
    ornek_basina = K_DM * (geo.f[-1] ** -2 - geo.f[0] ** -2) / geo.tsamp_s
    adim = 1.0 / ornek_basina
    return np.arange(0.0, dm_max + adim, adim)


def dedisperse(veri2d: np.ndarray, dm: float, geo) -> np.ndarray:
    return _dedisperse(veri2d, dm, geo.f, geo.tsamp_s)


def _hazirla(seri: np.ndarray, tsamp_s: float) -> tuple[np.ndarray, float]:
    """Seriden yerel tabanı (ARKA_PLAN_PENCERE_S) çıkarır, sağlam σ döndürür."""
    pencere = max(int(round(ARKA_PLAN_PENCERE_S / tsamp_s)), 3)
    r = seri - kayan_medyan(seri, pencere)
    sig = 1.4826 * float(np.median(np.abs(r - np.median(r))))
    return r, sig


def kutu_tara(seri: np.ndarray, genislikler=KUTU_IZGARASI, tsamp_s: float = 1e-3) -> tuple[float, int, int]:
    """En yüksek kutu S/N'si, kutunun başlangıç örneği ve genişliği."""
    r, sig = _hazirla(seri, tsamp_s)
    if sig == 0.0:
        return 0.0, 0, int(genislikler[0])
    S = np.concatenate([[0.0], np.cumsum(r)])
    en = (-np.inf, 0, int(genislikler[0]))
    for w in genislikler:
        if w >= r.size:
            break
        top = S[w:] - S[:-w]
        i = int(np.argmax(top))
        snr = float(top[i] / (sig * np.sqrt(w)))
        if snr > en[0]:
            en = (snr, i, int(w))
    return en


def tek_darbe_ara(veri2d: np.ndarray, geo, dm_max: float = DM_MAX) -> Bulgu:
    izgara = dm_izgarasi(geo, dm_max)

    def dene(i: int) -> Bulgu:
        snr, t0, w = kutu_tara(dedisperse(veri2d, izgara[i], geo), tsamp_s=geo.tsamp_s)
        return Bulgu(snr, float(izgara[i]), t0, w)

    kaba = [dene(i) for i in range(0, izgara.size, KABA_KAT)]
    j = int(np.argmax([b.snr for b in kaba])) * KABA_KAT
    ince = [dene(i) for i in range(max(j - KABA_KAT, 0), min(j + KABA_KAT + 1, izgara.size))]
    return max(ince + kaba, key=lambda b: b.snr)


def dm_egrisi(veri2d: np.ndarray, geo, t0_ornek: int, w_ornek: int, dmler) -> np.ndarray:
    """Verilen olay penceresinde [t0, t0+w) her DM için kutu S/N'si (referans: en üst kanal)."""
    out = []
    for dm in dmler:
        r, sig = _hazirla(dedisperse(veri2d, float(dm), geo), geo.tsamp_s)
        kutu = r[t0_ornek:t0_ornek + w_ornek]
        out.append(float(kutu.sum() / (sig * np.sqrt(max(kutu.size, 1)))) if sig > 0 else 0.0)
    return np.array(out)


def en_guclu_periyot(seri: np.ndarray, tsamp_s: float, kat: float = TAYF_KAT,
                     harmonik: int = 5) -> tuple[float, float] | None:
    """Yerel tabanı çıkarılmış serinin tayfında temel + harmonik toplamı en güçlü periyot; yeterince güçlü değilse None."""
    r, _ = _hazirla(seri, tsamp_s)
    p = np.abs(np.fft.rfft(r - r.mean())) ** 2
    p[0] = 0.0
    n = p.size
    toplam = p.copy()
    for h in range(2, harmonik + 1):
        idx = np.arange(n) * h
        ok = idx < n
        toplam[ok] += p[idx[ok]]
    k = int(np.argmax(toplam[1:]) + 1)
    medyan = float(np.median(toplam[1:]))
    if medyan <= 0 or toplam[k] < kat * medyan:
        return None
    f = np.fft.rfftfreq(r.size, tsamp_s)
    return 1.0 / f[k], float(toplam[k] / medyan)


KABA_DM_LISTESI = (5.0, 10.0, 20.0, 35.0, 50.0, 75.0, 100.0, 150.0, 200.0, 300.0, 500.0, 750.0, 1000.0, 1500.0,
                   2000.0, 3000.0)  # dispersiyon sınavı için seyrek DM listesi (keyfi)


def dm_egrisi_yerel(veri2d: np.ndarray, geo, olaylar: list[tuple[int, int]], dmler,
                    genislikler=KUTU_IZGARASI) -> np.ndarray:
    """Her olay [t0, t1) için her DM'de en uygun kutu S/N'si — DİĞER OLAYLAR MASKELENEREK.
    Taban seri, tüm olay örnekleri kanal ortancasıyla değiştirilmiş veriden kurulur ("örtücüyü kaldır", G2); olay k'nın
    kendi katkısı dedispersiyon doğrusal olduğundan saçılarak eklenir. Böylece komşu parazitin DM>0'da yayılan izi
    hiçbir olayın skorunu şişiremez (bağımsız inceleme bulgusu 5). Kutu: olayın izinin çevresinde, genişlik ≤ 4 × olay
    uzunluğu (olay başına), tüm DM'lerde aynı kural. Dönüş: (len(olaylar), len(dmler))."""
    x = np.asarray(veri2d, dtype=np.float64)
    n_c, n = x.shape
    out = np.full((len(olaylar), len(dmler)), -np.inf)
    if not olaylar:
        return out
    med = np.median(x, axis=1)
    xm = x.copy()
    T_hepsi = np.concatenate([np.arange(a, b) for a, b in olaylar])
    xm[:, T_hepsi] = med[:, None]
    katki = [(np.arange(a, b), x[:, a:b] - med[:, None]) for a, b in olaylar]
    w_olay = [max(4 * (b - a), 4) for a, b in olaylar]
    for j, dm in enumerate(dmler):
        r, sig = _hazirla(dedisperse(xm, float(dm), geo), geo.tsamp_s)
        if sig == 0.0:
            continue
        kay = np.rint(dm_gecikme_s(float(dm), geo.f, geo.f[0]) / geo.tsamp_s).astype(int)
        for k, (T, v) in enumerate(katki):
            wk = w_olay[k]
            pos = T[None, :] - kay[:, None]
            lo = max(int(pos.min()) - wk, 0)
            hi = min(int(pos.max()) + wk + 1, n)
            L = r[lo:hi].copy()
            ok = (pos >= lo) & (pos < hi)
            np.add.at(L, pos[ok] - lo, v[ok])
            S = np.concatenate([[0.0], np.cumsum(L)])
            en = -np.inf
            for w in genislikler:
                if w > wk or w >= L.size:
                    break
                en = max(en, float((S[w:] - S[:-w]).max() / (sig * np.sqrt(w))))
            out[k, j] = en
    return out


def katla(seri: np.ndarray, periyot_s: float, tsamp_s: float, kayma_s: float = 0.0,
          n_bin: int | None = None) -> tuple[np.ndarray, np.ndarray]:
    """Seriyi periyotla katlar: (profil = kutu başına ortalama, her örneğin kutu indisi)."""
    n_bin = n_bin or max(int(round(periyot_s / tsamp_s)), 2)
    t = np.arange(seri.size) * tsamp_s - kayma_s
    kutu = np.floor(np.mod(t / periyot_s, 1.0) * n_bin).astype(int) % n_bin
    say = np.bincount(kutu, minlength=n_bin)
    prof = np.bincount(kutu, weights=seri, minlength=n_bin) / np.maximum(say, 1)
    return prof, kutu


def katlanmis_snr(seri: np.ndarray, periyot_s: float, tsamp_s: float) -> float:
    """Katlanmış profilde (dairesel) en iyi kutu S/N'si; profil gürültüsü sağlam (MAD) kestirilir."""
    r, sig_r = _hazirla(seri, tsamp_s)
    prof, kutu = katla(r, periyot_s, tsamp_s)
    p = prof - np.median(prof)
    # Kutu gürültüsü VERİDEN: σ_seri / √(kutu başına örnek). Profilin kendi MAD'i, sinüs gibi tüm kutuları kaplayan
    # sinyalde sinyali gürültü sanırdı.
    say = np.bincount(kutu, minlength=p.size)
    # σ, katlanmış ŞABLON ÇIKARILDIKTAN sonraki kalıntıdan: serinin MAD'i yavaş, fark MAD'i hızlı periyodik sinyalle
    # şişer; şablonu çıkarmak periyodik kısmı biçimi ne olursa olsun götürür (bağımsız inceleme bulgusu 2)
    k = r - prof[kutu]
    sig_k = 1.4826 * float(np.median(np.abs(k - np.median(k))))
    sig = (sig_k if sig_k > 0 else sig_r) / np.sqrt(max(float(say.mean()), 1.0))
    if sig == 0.0:
        return 0.0
    iki = np.concatenate([p, p])
    S = np.concatenate([[0.0], np.cumsum(iki)])
    en = -np.inf
    for w in KUTU_IZGARASI:
        if w >= p.size:
            break
        en = max(en, float(((S[w:w + p.size] - S[:p.size]) / (sig * np.sqrt(w))).max()))
    return en


def ince_frekans(seri: np.ndarray, f0: float, tsamp_s: float, n: int = 81) -> float:
    """FFT çözünürlüğü (1/T) içinde frekansı, katlanmış profil varyansını en büyük yapan değere inceltir."""
    T = seri.size * tsamp_s
    adaylar = f0 + np.linspace(-1.0, 1.0, n) / T
    adaylar = adaylar[adaylar >= 1.0 / T]  # en az bir tam tur; aksi hâlde f ≤ 0 → sonsuz periyot
    if adaylar.size == 0:
        return float(max(f0, 1.0 / T))
    r, _ = _hazirla(seri, tsamp_s)
    var = [float(np.var(katla(r, 1.0 / f, tsamp_s)[0])) for f in adaylar]
    return float(adaylar[int(np.argmax(var))])


def periyot_duzelt(seri: np.ndarray, periyot_s: float, tsamp_s: float, kat_max: int = 4) -> float:
    """Harmonik tuzağı: dar darbede harmonik toplamı P/2'yi seçebilir. m·P (m = 1..kat_max) içinde katlanmış S/N'si
    en yüksek olanı döndürür (eşitlikte küçük m)."""
    adaylar = [m * periyot_s for m in range(1, kat_max + 1)]
    snr = [katlanmis_snr(seri, P, tsamp_s) for P in adaylar]
    en = int(np.argmax(snr))
    return adaylar[en] if snr[en] > 1.05 * snr[0] else periyot_s


ADAY_KUTULARI = (1, 2, 3, 4, 6, 9, 14, 20, 30, 45, 68, 100, 128)  # örnek; gerçek veri taraması (keyfi)


def aday_ara(veri2d: np.ndarray, geo, dmler, genislikler=ADAY_KUTULARI, esik: float = 7.0,
             kanal_maske: np.ndarray | None = None) -> list[Bulgu]:
    """Çok adaylı tek darbe araması: her DM'de yerel tabanlı kutu S/N serisi; her örnek için DM ve genişlik boyunca en
    büyük; eşik üstü örnekler zamanda kümelenir (aralarındaki boşluk en geniş kutudan küçükse aynı olay), küme başına
    en güçlü olan aday olur. Maskeli (False) kanallar toplamaya girmez. t0_ornek: kutunun başı, en üst kanala göre.
    Taban ve σ yalnız tüm aktif kanalların katkı verdiği bölgeden; kuyrukta aday üretilmez."""
    x = np.asarray(veri2d, dtype=np.float64)
    aktif = np.ones(x.shape[0], bool) if kanal_maske is None else np.asarray(kanal_maske, bool)
    if kanal_maske is not None:
        x = np.where(aktif[:, None], x, 0.0)
    n = x.shape[1]
    en = np.full(n, -np.inf)
    en_dm = np.zeros(n)
    en_w = np.ones(n, dtype=int)
    for dm in dmler:
        # yalnız tüm aktif kanalların katkı verdiği bölge: kuyrukta eksik kanal → küçük σ → şişmiş S/N (10. dal düzeltmesi)
        kay = np.rint(dm_gecikme_s(float(dm), geo.f, geo.f[0]) / geo.tsamp_s).astype(int)
        gecerli = n - int(kay[aktif].max()) if aktif.any() else n
        if gecerli <= max(genislikler[0], 3):
            continue
        r, sig = _hazirla(dedisperse(x, float(dm), geo)[:gecerli], geo.tsamp_s)
        if sig <= 0:
            continue
        S = np.concatenate([[0.0], np.cumsum(r)])
        for w in genislikler:
            if w >= r.size:
                break
            snr = (S[w:] - S[:-w]) / (sig * np.sqrt(w))
            daha = snr > en[: snr.size]
            if daha.any():
                idx = np.flatnonzero(daha)
                en[idx] = snr[idx]
                en_dm[idx] = dm
                en_w[idx] = w
    ust = np.flatnonzero(en >= esik)
    if ust.size == 0:
        return []
    bosluk = max(genislikler)
    kumeler = np.split(ust, np.flatnonzero(np.diff(ust) > bosluk) + 1)
    out = []
    for k in kumeler:
        i = int(k[np.argmax(en[k])])
        out.append(Bulgu(float(en[i]), float(en_dm[i]), i, int(en_w[i])))
    return out
