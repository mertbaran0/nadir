"""45. dal: RF üst veri alanlarının veriyle denetimi (A0 tür profili). Her alan için (geçti | kaldı | denetlenemez,
gerekçe) döner; çekirdek bunu doğrulanmış / çelişkili / belgelenmiş durumuna çevirir. Bağlı: yalnız numpy.
Sınır: frekans sırasının (foff işareti) fiziksel doğrulaması dağılmış darbe ister; burada yapılmaz.
"""
from __future__ import annotations

import os
import struct

import numpy as np


def rf_denetimleri(baslik: dict, veri: np.ndarray) -> dict:
    """baslik: nchans, tsamp, isteğe bağlı sure_s, nbits, frekanslar (+ fch1, foff). veri: (kanal, zaman)."""
    n_c, n_t = veri.shape
    out = {}
    if "nchans" in baslik:
        ok = int(baslik["nchans"]) == n_c
        out["nchans"] = (ok, f"veri {n_c} kanal, başlık {baslik['nchans']}")
    if "tsamp" in baslik:
        ts = float(baslik["tsamp"])
        if not (np.isfinite(ts) and ts > 0):
            out["tsamp"] = (False, f"tsamp {ts} pozitif değil")
        elif "sure_s" in baslik:
            fark = abs(n_t * ts - float(baslik["sure_s"]))
            ok = fark <= ts
            gerekce = f"nsamp·tsamp = {n_t * ts:.6g} s, bildirilen süre {float(baslik['sure_s']):.6g} s"
            out["tsamp"] = (ok, gerekce)
            out["sure_s"] = (ok, gerekce)
        else:
            out["tsamp"] = (None, "bağımsız süre yok; yalnız pozitiflik denetlendi")
    if "nbits" in baslik:
        if int(baslik["nbits"]) == 8:
            tam = veri.dtype == np.uint8 or (np.all(veri == np.round(veri)) and veri.min() >= 0 and veri.max() <= 255)
            out["nbits"] = (bool(tam), "8 bit: değerler 0–255 tamsayı" if tam else "8 bit bildirildi, değerler aralık dışı")
        else:
            out["nbits"] = (None, f"nbits {baslik['nbits']} için denetim yok")
    if "frekanslar" in baslik:
        f = np.asarray(baslik["frekanslar"], float)
        ok = f.size == n_c
        if ok and "foff" in baslik and f.size > 1:
            ok = bool(np.allclose(np.diff(f), float(baslik["foff"]), rtol=1e-6, atol=1e-9))
        if ok and "fch1" in baslik:
            ok = bool(np.isclose(f[0], float(baslik["fch1"])))
        out["frekanslar"] = (ok, "frekans tablosu kanal sayısı, fch1 ve foff ile " + ("uyumlu" if ok else "uyumsuz"))
    return out


KATLAMA_ORANI, KATLAMA_BAYT = 10.0, 1 << 22


def kanal_periyodu(ham: np.ndarray, n: int) -> tuple:
    """.fil için bağımsız kanal sayısı denetimi: dosyadaki bayt akışı (zaman sıralı, örnek başına n kanal) n ile katlanınca
    kanal ortalamaları (bant geçiren şekli) belirir; n ± 1'de tam bulanır (n ± k'da, ebob(k, n) > 1 ise kısmen). En güçlü periyot n ± 8 penceresinde aranır. İstatistik: konum ortalamalarının
    varyansı / gürültüden beklenen varyans. En güçlü periyot n ve oran (n) / en büyük (n ± 1) ≥ KATLAMA_ORANI → geçti;
    en güçlü periyot başka → kaldı; pencerede hiç yapı yoksa (düz bant) denetlenemez."""
    x = np.asarray(ham, float).ravel()[:KATLAMA_BAYT]

    def ist(p):
        k = x.size // p
        if k < 8:
            return 0.0
        y = x[:k * p].reshape(k, p)
        return float(np.var(y.mean(0)) / max(np.var(y) / k, 1e-300))

    pencere = [p for p in range(n - 8, n + 9) if p > 1]
    st = {p: ist(p) for p in pencere}
    eniyi = max(st, key=st.get)
    if st[eniyi] < 10.0:
        return (None, f"n ± 8 penceresinde katlamada yapı yok (en büyük {st[eniyi]:.3g}); bant düz")
    kom = max(st[p] for p in (n - 1, n + 1) if p in st)   # ±1: ebob(1, n) = 1, kanallar tam karışır
    oran = st[n] / max(kom, 1e-300)
    if eniyi == n and oran >= KATLAMA_ORANI:
        return (True, f"bayt akışı {n} ile katlanınca yapı/komşu oranı {oran:.3g}")
    return (False, f"en güçlü katlama periyodu {eniyi} (başlık {n}); oran {oran:.3g}")


# SIGPROC standart başlık alanları (s = metin, i = int32, d = float64)
TIPLER = {**{k: "s" for k in ("rawdatafile", "source_name")},
          **{k: "i" for k in ("telescope_id", "machine_id", "data_type", "barycentric", "pulsarcentric", "nbits",
                              "nsamples", "nchans", "nifs", "ibeam", "nbeams")},
          **{k: "d" for k in ("az_start", "za_start", "src_raj", "src_dej", "tstart", "tsamp", "fch1", "foff",
                              "refdm", "period")}}


def fil_bas_oku(yol: str, n_bayt: int = KATLAMA_BAYT) -> tuple[dict, np.ndarray, int]:
    """SIGPROC başlığı + verinin ilk n_bayt'ı (büyük dosyayı belleğe almadan). Döner: (başlık, ilk baytlar, veri bayt sayısı)."""
    with open(yol, "rb") as f:
        def oku_str():
            (n,) = struct.unpack("<i", f.read(4))
            return f.read(n).decode("ascii")
        if oku_str() != "HEADER_START":
            raise ValueError("SIGPROC başlığı yok")
        b: dict = {}
        while True:
            ad = oku_str()
            if ad == "HEADER_END":
                break
            tip = TIPLER.get(ad)
            if tip is None:
                raise ValueError(f"bilinmeyen başlık alanı: {ad}")
            b[ad] = oku_str() if tip == "s" else struct.unpack("<i" if tip == "i" else "<d", f.read(4 if tip == "i" else 8))[0]
        bas = f.tell()
        ham = np.frombuffer(f.read(n_bayt), dtype=np.uint8)
    return b, ham, os.path.getsize(yol) - bas
