"""Arayüzün veri katmanı (yol haritası 8): kayıtlı sonuç dosyalarından özet, FRB aday tablosu (CNN kararı, katalog,
kimlik bölgesi, yan bant q'su), tüm kayıt genel bakışı (zaman–DM noktaları + katalog), canlı adayın kayıtlı karşılığı
(ağ puanı, ayırıcı tanı), aday resimleri (PNG) ve parçacık modülünün çekirdekle CANLI çalıştırılması.
Yeni analiz yapmaz, eşik değiştirmez; yalnız gösterir. Bağlı: gercek (katalog, kiyas, yan_bant, gorsel), moduller.parcacik,
cekirdek.
"""
from __future__ import annotations

import json
import os

import numpy as np

KOK = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
D = lambda *p: os.path.join(KOK, "data", *p)


def _json(*p):
    yol = D(*p)
    if not os.path.isfile(yol):
        return None
    with open(yol, encoding="utf-8") as f:
        return json.load(f)


def ozet() -> dict:
    """Ana sayfa: yöntemlerin gelişimi ve iki alanın sonuçları (yalnız kayıtlı dosyalardan)."""
    da = _json("gercek", "derin_ag", "sonuc.json") or {}
    yb = _json("gercek", "derin_ag", "yan_bant.json") or {}
    pc = _json("parcacik", "sonuc", "sonuc.json") or {}
    return {
        "frb": {"gelisim": [["ZDMF + classifier", 80], ["SVD prism + classifier", 93],
                            ["null-world MLP (exploratory)", 105], ["CNN frequency–time", da.get("ft", {}).get("cnn")],
                            ["CNN + X-ray", da.get("H12", {}).get("cnn")]],
                "H12": da.get("H12"), "S5": da.get("S5"),
                "yan_bant": {k: yb.get(k) for k in ("N_Y", "mu_K", "ileri_yanlis_saatte", "destekli", "N_K_disi")}},
        "parcacik": {"H10": (pc.get("H10") or {}).get("karar"), "bulunan": (pc.get("H10") or {}).get("bulunan"),
                     "K1": (pc.get("K1") or {}).get("karar"), "K2": (pc.get("K2") or {}).get("karar")},
    }


_TABLO: list | None = None


def frb_tablosu() -> list[dict]:
    """CNN'in (iki kanal) kabul ettiği ileri adaylar: gün, zaman, DM, S/N, puan, katalogda mı, kimlik bölgesi, yan bant q."""
    global _TABLO
    if _TABLO is not None:
        return _TABLO
    from gercek.katalog import katalog_oku
    from gercek.kiyas import Aday, eslestir
    from gercek.yan_bant import bolge
    R = np.load(D("gercek", "derin_ag", "resimler.npz"))
    P = np.nan_to_num(np.load(D("gercek", "derin_ag", "puanlar.npz"))["tam"])
    s = _json("gercek", "derin_ag", "sonuc.json")
    yb = {(a["gun"], round(a["t_s"], 3)): a["q_yb"] for a in (_json("gercek", "derin_ag", "yan_bant.json") or {}).get("adaylar", [])}
    es = {g: o["esik"] for g, o in s["tam"]["gunler"].items()}
    kat = katalog_oku()
    out = []
    for g in sorted(es):
        idx = [i for i in np.flatnonzero((R["gun"] == g) & (R["yon"] == "ileri")) if P[i] >= es[g]]
        ad = [Aday(float(R["t_s"][i]), float(R["dm"][i]), float(R["w_s"][i]), float(R["snr"][i])) for i in idx]
        eid = {id(v) for v in eslestir([d for d in kat if d.gun == g], ad).values()}
        for i, a in zip(idx, ad):
            out.append({"i": int(i), "gun": g, "t_s": round(a.t_s, 3), "dm": round(a.dm, 1), "w_ms": round(a.w_s * 1e3, 2),
                        "snr": round(a.snr, 1), "puan": round(float(P[i]), 4), "katalogda": id(a) in eid,
                        "bolge": bolge(a.dm), "q_yb": yb.get((g, round(a.t_s, 3)))})
    _TABLO = out
    return out


def suz(satir: list[dict], gun: str | None = None, sadece_katalog_disi: bool = False, sirala: str = "t_s") -> list[dict]:
    t = [x for x in satir if (gun is None or x["gun"] == gun) and (not sadece_katalog_disi or not x["katalogda"])]
    if sirala == "q_yb":
        return sorted(t, key=lambda x: (x["q_yb"] is None, x["q_yb"] if x["q_yb"] is not None else 0.0))
    if sirala == "puan":
        return sorted(t, key=lambda x: -x["puan"])
    return sorted(t, key=lambda x: (x["gun"], x["t_s"]))


def resim_png(x: np.ndarray, kat: int = 3) -> bytes:
    """2 × 64 × 64 resmi yan yana (frekans–zaman | DM–zaman), büyütülmüş gri PNG."""
    from gercek.gorsel import _png_bayt
    a = np.clip(np.nan_to_num(np.asarray(x, float)), -6, 6)
    bos = np.full((a.shape[1], 4), np.nan)
    img = np.hstack([a[0], bos, a[1]])
    img = np.nan_to_num(img, nan=float(np.nanmin(a)))
    return _png_bayt(np.kron(img, np.ones((kat, kat))))


def tani(gun: str, t_s: float) -> dict | None:
    """Kayıtlı ayırıcı tanı sonucu (gercek/hipotez_frb.py çıktısı) — keşif niteliğinde."""
    s = _json("gercek", "derin_ag", "hipotez.json")
    if not s:
        return None
    for a in s["adaylar"]:
        if a["gun"] == gun and a["yon"] == "ileri" and abs(a["t_s"] - float(t_s)) < 0.01:
            return {k: a[k] for k in ("karar", "sonsal", "yapilan", "elenen", "kalanlar", "testler",
                                      "dm0_orani", "en_parlak_kanal_payi", "doygun_oran")}
    return None


def _sure(gun: str) -> float | None:
    try:
        from gercek.dunya_deney import _yollar
        from moduller.rf.okuyucu import FilDosyasi
        y = _yollar().get(gun)
        return float(FilDosyasi(y).sure_s) if y else None
    except Exception:
        return None


def genel_bakis(gun: str, tablo: list | None = None, katalog: list | None = None, sure_s: float | None = None) -> dict:
    """Bir günün tüm kaydı: ağın kabul ettiği adaylar (zaman, DM, S/N, puan) ve katalog darbeleri (ağ adayıyla eşleşti mi).
    Eşleşme tablodakiyle aynı kural (gercek.kiyas.eslestir); yeni analiz değil."""
    from gercek.kiyas import Aday, eslestir
    if tablo is None:
        tablo = frb_tablosu()
    if katalog is None:
        from gercek.katalog import katalog_oku
        katalog = katalog_oku()
    ad = [x for x in tablo if x["gun"] == gun]
    kat = [k for k in katalog if k.gun == gun]
    es = eslestir(kat, [Aday(x["t_s"], x["dm"], x["w_ms"] / 1e3, x["snr"]) for x in ad])
    if sure_s is None:
        sure_s = _sure(gun) or max([x["t_s"] for x in ad] + [k.t_s for k in kat] + [1.0])
    return {"gun": gun, "sure_s": sure_s, "parca_s": 8.0,
            "adaylar": [{k: x[k] for k in ("t_s", "dm", "snr", "puan", "katalogda", "bolge", "q_yb")} for x in ad],
            "katalog": [{"t_s": round(k.t_s, 3), "dm": k.dm, "snr": k.snr, "bulundu": k.kimlik in es} for k in kat]}


def kayitli_aday(gun: str, t_s: float, tablo: list | None = None, tani_bul=None, tol_s: float = 0.05,
                 dm: float | None = None, tol_dm: float = 20.0) -> dict:
    """Canlı taramadaki bir adayın kayıtlı karşılığı: ağın kabul ettiği satır (puan) ve ayırıcı tanı; yoksa None.
    DM verilirse karşılığın DM'si de en çok tol_dm farklı olmalı (aynı anda başka DM'deki aday eşleşmesin)."""
    tablo = frb_tablosu() if tablo is None else tablo
    tani_bul = tani if tani_bul is None else tani_bul
    aday = [x for x in tablo if x["gun"] == gun and abs(x["t_s"] - float(t_s)) <= tol_s
            and (dm is None or abs(x["dm"] - float(dm)) <= tol_dm)]
    kayit = min(aday, key=lambda x: abs(x["t_s"] - float(t_s))) if aday else None
    return {"kayit": kayit, "tani": tani_bul(gun, kayit["t_s"] if kayit else float(t_s))}


_X: np.ndarray | None = None


def aday_resmi(i: int) -> bytes:
    """Resim dizisi (sıkıştırılmış .npz, ~180 MB) ilk istekte bir kez açılır ve bellekte tutulur."""
    global _X
    if _X is None:
        _X = np.load(D("gercek", "derin_ag", "resimler.npz"))["X"]
    return resim_png(_X[int(i)].astype(np.float32))


def parcacik_calistir(n: np.ndarray | None = None, esik: float | None = None, yol: str | None = None) -> dict:
    """Parçacık modülünü ÇEKİRDEKLE canlı çalıştırır (CMS verisi, verilen CSV yolu ya da verilen histogram)."""
    from cekirdek.dongu import LoopConfig, run
    from cekirdek.puanlayici import UNKNOWN, RuleBasedScorer
    from moduller.parcacik import tumsek as T
    from moduller.parcacik.modul import ParcacikModulu
    if esik is None:
        pc = _json("parcacik", "sonuc", "sonuc.json") or {}
        esik = float(pc.get("kalibrasyon", {}).get("1.0", {}).get("esik", 6.0))
    mod = ParcacikModulu(esik=esik)
    if n is None:
        zarf = mod.read(yol or D("parcacik", "indirilen", "MuRun2010B.csv"))
    else:
        zarf = mod.zarf_histogramdan(np.asarray(n, float), "verilen histogram")
    res = run(mod, zarf, RuleBasedScorer(), LoopConfig(budget=60))
    sayim = np.asarray(zarf.payload, float)
    zemin = sum((c.materialize() for c in res.components if c.params.get("tur") == "zemin"), np.zeros(T.N_KUTU))
    aday = []
    for c in res.store.all():
        comp = res.components[c.component_index]
        if comp.params.get("tur") != "tumsek":
            continue
        en = max(c.distribution, key=c.distribution.get)
        aday.append({"m": round(float(comp.params["m"]), 4), "z": round(float(comp.params["z"]), 1), "imza": en,
                     "sigma_ln": float(comp.params["sigma_ln"]), "A": float(comp.params["A"]),
                     "sira": int(comp.provenance.step) * 1000 + int(comp.provenance.order),
                     "olasilik": round(float(c.distribution[en]), 3), "bilinmiyor": round(float(c.distribution[UNKNOWN]), 3),
                     "kova": c.bucket.value})
    hata = float(np.max(np.abs(mod.combine(res.components, res.residual) - sayim)))
    return {"esik": esik, "kutle": np.exp(T.MERKEZ).round(4).tolist(), "sayim": sayim.tolist(), "zemin": zemin.round(3).tolist(),
            "adaylar": sorted(aday, key=lambda a: a["m"]), "korunum_hata": hata, "pdg": T.PDG}
