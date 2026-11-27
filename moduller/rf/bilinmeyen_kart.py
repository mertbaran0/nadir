"""Bulgu kartı için bilinmeyen dedektörü ("doğal katil hücre"; beyin fırtınası 10): her temsil (X ham çok ölçekli, Y DM–zaman)
için PCA "normal sözlük" YALNIZ sıfır dünya A pencereleriyle öğrenilir, B pencereleriyle kalibre edilir
(cekirdek.bilinmeyen.Kalibrasyon). İki temsil varsa p = min(1, 2·min(p_X, p_Y)) (Bonferroni, tutucu). Model data/model/
altında .npz (pickle yok). Kartta aday penceresi eğitimdekiyle aynı zincirle çıkarılır (gercek.pencere_lovell.odak,
gercek.pencere_disa._odak). Bağlı: numpy, cekirdek.bilinmeyen.
"""
from __future__ import annotations

import os

import numpy as np

from cekirdek.bilinmeyen import Kalibrasyon, PCANormal

KOK = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
MODEL_KLASOR = os.path.join(KOK, "data", "model")
KAYNAK = {"lovell": ("data/lovell/pencere/pencere_lovell.npz", {"X": "X", "Y": "Y"}),
          "arecibo_57644": ("data/gercek/pencere/pencere_57644_a3.npz", {"X": "X", "Y": "Y"}),
          "arecibo_57645": ("data/gercek/pencere/pencere_57645_a3.npz", {"X": "X", "Y": "Y"})}


def _duz(X) -> np.ndarray:
    X = np.asarray(X, np.float32)
    return X.reshape(len(X), -1)


def egit(temsiller: dict, saat: float, yol: str, aciklanan: float = 0.95, en_cok_k: int = 300, pencere: int = 4) -> str:
    """temsiller: {ad: (A pencereleri, B pencereleri)}; saat: B'nin kapsadığı süre (FAR için). Kaydeder, yolu döner."""
    d = {"temsiller": np.array(sorted(temsiller)), "saat": np.float64(saat)}
    for ad, (XA, XB) in temsiller.items():
        sekil = tuple(np.asarray(XA).shape[1:])
        m = PCANormal(aciklanan=aciklanan, en_cok_k=en_cok_k).uydur(_duz(XA))
        m.yerel_ayarla(_duz(XA), sekil=sekil, pencere=pencere)
        k = Kalibrasyon().uydur(m, _duz(XB), saat=saat)
        d.update({f"{ad}_mu": m.mu, f"{ad}_W": m.W, f"{ad}_lam": m.lam, f"{ad}_sd": m.sd, f"{ad}_k": np.int64(m.k),
                  f"{ad}_sekil": np.array(sekil), f"{ad}_pencere": np.int64(pencere),
                  f"{ad}_e_b": k.e_b, f"{ad}_d_b": k.d_b, f"{ad}_l_b": k.l_b, f"{ad}_s_b": k.s_b})
    os.makedirs(os.path.dirname(os.path.abspath(yol)), exist_ok=True)
    np.savez_compressed(yol, **d)
    return yol


def yukle(yol: str) -> dict:
    z = np.load(yol, allow_pickle=False)
    M = {"saat": float(z["saat"]), "temsil": {}}
    for ad in [str(a) for a in z["temsiller"]]:
        m = PCANormal()
        m.mu, m.W, m.lam, m.sd, m.k = z[f"{ad}_mu"], z[f"{ad}_W"], z[f"{ad}_lam"], z[f"{ad}_sd"], int(z[f"{ad}_k"])
        m.sekil, m.pencere = tuple(int(v) for v in z[f"{ad}_sekil"]), int(z[f"{ad}_pencere"])
        k = Kalibrasyon()
        k.e_b, k.d_b, k.l_b, k.s_b, k.saat = z[f"{ad}_e_b"], z[f"{ad}_d_b"], z[f"{ad}_l_b"], z[f"{ad}_s_b"], M["saat"]
        M["temsil"][ad] = (m, k)
    return M


def puanla(M: dict, pencereler: dict) -> dict:
    """pencereler: {temsil adı: (n, ...)}. Döner: p (birleşik), p_<ad>, far_saatte (birleşik p'ye en yakın temsil)."""
    out, ps, fars = {}, [], []
    for ad, (m, k) in M["temsil"].items():
        X = _duz(pencereler[ad])
        out[f"p_{ad}"] = k.p(m, X)
        ps.append(out[f"p_{ad}"])
        fars.append(k.far_saatte(m, X))
    P = np.vstack(ps)
    out["p"] = np.minimum(1.0, len(ps) * P.min(0)) if len(ps) > 1 else P[0]
    out["far_saatte"] = np.vstack(fars)[P.argmin(0), np.arange(P.shape[1])]
    return out


def egit_kaynaktan(alet: str) -> str:
    """Kaydedilmiş sıfır dünya pencerelerinden (rol A eğitim, B kalibrasyon) alet modelini kurar."""
    dosya, eslem = KAYNAK[alet]
    z = np.load(os.path.join(KOK, dosya), allow_pickle=False)
    rol = z["rol"].astype(str)
    A, B = rol == "A", rol == "B"
    saat = float(B.sum() * float(z["pencere_s"]) / 3600.0)
    tem = {ad: (z[k][A], z[k][B]) for ad, k in eslem.items() if k in z.files}
    return egit(tem, saat, os.path.join(MODEL_KLASOR, f"bilinmeyen_{alet}.npz"))


def dogrula(alet: str) -> dict:
    """C sıfır dünya pencerelerinde (eğitim ve kalibrasyonda kullanılmadı) p dağılımı ve N3 türlerinde saptama (betimleyici)."""
    dosya, eslem = KAYNAK[alet]
    z = np.load(os.path.join(KOK, dosya), allow_pickle=False)
    rol = z["rol"].astype(str)
    M = yukle(os.path.join(MODEL_KLASOR, f"bilinmeyen_{alet}.npz"))
    pc = puanla(M, {ad: z[k][rol == "C"] for ad, k in eslem.items() if k in z.files})["p"]
    tur = {}
    for r in sorted(set(rol)):
        if r.startswith("n3_") and r.endswith("_ekli"):
            p = puanla(M, {ad: z[k][rol == r] for ad, k in eslem.items() if k in z.files})["p"]
            tur[r[3:-5]] = float(np.mean(p < 0.01))
    return {"alet": alet, "n_C": int(pc.size), "C_p_lt_0.05": float(np.mean(pc < 0.05)),
            "C_p_lt_0.01": float(np.mean(pc < 0.01)), "C_ortalama_p": float(pc.mean()), "N3_saptama_p_lt_0.01": tur}


_ONBELLEK: dict = {}
ESIK_P = 0.01            # kartta "olağan dışı" işareti (kalibre p; FAR ayrıca gösterilir)


def model_al(yol: str) -> dict:
    if yol not in _ONBELLEK:
        _ONBELLEK[yol] = yukle(yol)
    return _ONBELLEK[yol]


def alet_penceresi(alet: str, yol: str):
    """Eğitimdekiyle aynı zincir: Lovell → gercek.pencere_lovell.odak; Arecibo → gercek.pencere_disa._odak (gün)."""
    if alet == "lovell":
        from gercek.pencere_lovell import odak
        return lambda t_s: dict(zip(("X", "Y"), (np.asarray(v)[None] for v in odak(yol, t_s)["ekli"])))
    if alet.startswith("arecibo_"):
        from gercek.pencere_disa import _odak
        gun = alet.split("_")[1]
        return lambda t_s: dict(zip(("X", "Y"), (np.asarray(v)[None] for v in _odak(gun, t_s)["ekli"])))
    raise ValueError(f"bu alet için dedektör modeli yok: {alet}")


def bilinmeyen_kart_ekle(adaylar: list[dict], model_yolu: str, pencere_fn, n: int = 8, alet: str = "") -> None:
    """S/N'si en yüksek n adaya kalibre bilinmeyen puanı ekler (yerinde). Pencere çıkarılamazsa (dosya kenarı) not düşer."""
    M = model_al(model_yolu)
    for a in sorted(adaylar, key=lambda a: -a["snr"])[:n]:
        try:
            o = puanla(M, pencere_fn(a["t_s"]))
        except Exception as e:                # kenar ya da okuma: aday silinmez, nedeni yazılır
            a["bilinmeyen"] = {"p": None, "not": f"pencere çıkarılamadı: {type(e).__name__}", "model": alet}
            continue
        p = float(o["p"][0])
        a["bilinmeyen"] = {"p": p, "far_saatte": float(o["far_saatte"][0]), "olagan_disi": p < ESIK_P, "model": alet,
                           **{k: float(v[0]) for k, v in o.items() if k.startswith("p_")}}
