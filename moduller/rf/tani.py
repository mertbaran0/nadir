"""B2: ayırıcı tanı (21. dal, cekirdek.hipotez) çekirdek puanlayıcısı olarak. Her aday bileşeni için hipotezler H1 gerçek
darbe / H2 parazit-alet / H3 işlemsel kalıntı / H4 gürültü dalgalanması ve BİLİNMİYOR yarışır; testler: kimlik (kaynağın DM
aralığı biliniyorsa), sınır, dm0, tek_kanal. Olabilirlikler DONMUŞ Arecibo tablosundan (tani_olabilirlik.json; H2/H3 kısmen
ön bilgi). Başka aletlerde yeniden kalibre edilmedi: çıktı sınanmış tahmindir, kanıt değil. Bağlı: cekirdek (hipotez,
puanlayici), gercek.kanit (snr_dm, _kanal_enerji), gercek.hipotez_frb (hipotezler, maliyetler).
"""
from __future__ import annotations

import json
import os

import numpy as np

from cekirdek.puanlayici import UNKNOWN, Scorer

IMZA = {"H1": "frb_tek_darbe", "H2": "rfi", "H3": "islemsel_kalinti", "H4": "gurultu"}
IMZA_ADLARI = ("arka_plan", *IMZA.values())
_L: dict = {}
TABLOLAR = {"arecibo": "tani_olabilirlik.json", "lovell": "tani_olabilirlik_lovell.json"}   # 37. dal: alet başına yerel tablo


def tablo(ad: str = "arecibo") -> dict:
    """Alet başına olabilirlik tablosu (tanı mantığı ve testler aynı; tablo yerel)."""
    if ad not in _L:
        with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), TABLOLAR[ad]), encoding="utf-8") as f:
            _L[ad] = json.load(f)["L"]
    return _L[ad]


def sonuclar(o: dict, kimlik=None) -> dict[str, str]:
    """gercek.hipotez_frb.sonuclar ile aynı eşikler; doygunluk (8 bit ham) parçada ölçülmez, kimlik yalnız aralık varsa."""
    e = lambda b: "evet" if b else "hayir"
    s = {"sinir": e(bool(o.get("sinir"))), "dm0": e(float(o["dm0_orani"]) > 0.5),
         "tek_kanal": e(float(o["en_parlak_kanal_payi"]) > 0.2)}
    if kimlik is not None:
        s["kimlik"] = e(kimlik[0] <= float(o["dm"]) <= kimlik[1])
    return s


def tani(o: dict, kimlik=None, L: dict | None = None) -> dict:
    """L: olabilirlik tablosu (verilmezse donmuş Arecibo tablosu)."""
    from cekirdek.hipotez import AyiriciTani, Test
    from gercek.hipotez_frb import HIPOTEZLER, MALIYET
    s = sonuclar(o, kimlik)
    L = tablo() if L is None else L
    testler = [Test(t, MALIYET[t], ("evet", "hayir"), L[t]) for t in MALIYET if t in s]
    r = AyiriciTani(HIPOTEZLER, testler, bilinmiyor_onsel=0.05).calistir(lambda t: s[t])
    return {**r, "testler": s}


def kanitlar_parca(z_ham, temiz, m, geo, dm: float, t0: int, w: int, yarim_s: float = 2.5) -> dict:
    """Adayın çevresindeki ±yarim_s kesitte (taramadaki 5 s'lik kesit gibi): dm0 oranı (ham) ve en parlak kanal payı
    (temizlenmiş), gercek.kanit.kanitlar ile aynı tanımlar."""
    from gercek.kanit import _kanal_enerji, snr_dm
    n = z_ham.shape[1]
    h = int(round(yarim_s / geo.tsamp_s))
    a0, a1 = max(t0 - h, 0), min(t0 + h + w, n)
    x = np.where(m[:, None], np.asarray(z_ham, np.float64)[:, a0:a1], 0.0)
    tz = np.where(m[:, None], np.asarray(temiz, np.float64)[:, a0:a1], 0.0)
    i0 = t0 - a0
    snr_ham = snr_dm(x, m, geo, dm, i0, w)
    e = _kanal_enerji(tz, m, geo, dm, i0, w)
    ep = np.clip(e[m], 0, None)
    return {"dm0_orani": float(snr_dm(x, m, geo, 0.0, i0, w) / max(snr_ham, 1.0)),
            "en_parlak_kanal_payi": float(ep.max() / ep.sum()) if ep.sum() > 0 else 1.0}


class TaniPuanlayici(Scorer):
    """Çekirdek puanlayıcısı: zemin bileşeni → arka_plan; aday → ayırıcı tanının sonsalı (H1..H4 → imza adları)."""

    def __init__(self, kimlik=None, kalibre: bool = False, tablo_adi: str = "arecibo"):
        """kalibre: tablo bu alette kalibre mi; değilse sonuç kartta uyarıyla gösterilir. tablo_adi: TABLOLAR anahtarı."""
        self.kimlik = kimlik
        self.kalibre = bool(kalibre)
        self.tablo_adi = tablo_adi

    def score(self, component, signatures):
        p = component.params
        if component.provenance.decomposer == "svd_zemin":
            return {**{k: 0.0 for k in IMZA_ADLARI}, "arka_plan": 1.0, UNKNOWN: 0.0}
        s = tani(dict(p), self.kimlik, L=tablo(self.tablo_adi))["sonsal"]
        out = {k: 0.0 for k in IMZA_ADLARI}
        for h, ad in IMZA.items():
            out[ad] = float(s.get(h, 0.0))
        out[UNKNOWN] = float(s.get("BILINMIYOR", 0.0))
        top = sum(out.values())
        return {k: v / top for k, v in out.items()}


ADLAR = {"H1": "gerçek darbe", "H2": "parazit/alet", "H3": "işlem kalıntısı", "H4": "gürültü dalgalanması"}


def dislama_raporu(r: dict, L: dict | None = None, oran: float = 0.5) -> list[dict]:
    """Doktorun dışlama raporu: kazanan dışındaki her hipotez için, sonucu o hipotez altında en olası hipoteze göre en az
    `oran` kat daha az olası kılan testler ("H2 değil, çünkü dm0 = hayır"). Karar verilmez; gerekçe listelenir."""
    L = tablo() if L is None else L
    out = []
    for H in [h for h in r["sonsal"] if h in ADLAR and h != r["karar"]]:
        neden = []
        for t, v in r["testler"].items():
            if t not in L or H not in L[t]:
                continue
            en = max(L[t][h][v] for h in L[t])
            if en > 0 and L[t][H][v] / en < oran:
                neden.append(f"{t} = {v} (olabilirlik {L[t][H][v]:.2f}, en yüksek {en:.2f})")
        if neden:
            out.append({"hipotez": H, "ad": ADLAR[H], "sonsal": float(r["sonsal"][H]), "neden": "; ".join(neden)})
    return out
