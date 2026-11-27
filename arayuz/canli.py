"""Canlı tarama (arayüz): gerçek .fil dosyasını parça parça işler ve her parçanın görsellerini akış olarak (SSE) yollar:
ham dinamik tayf → SVD prizmayla temizlenmiş tayf → DM–zaman haritası ("röntgen") + aramanın bulduğu adaylar ve o parçaya
düşen katalog darbeleri. Taramadakiyle aynı işleme zinciri (seyreltme, sağlam normalleştirme, [sıfır dünya], svd_prizma,
aday_ara); istenirse aynı parçanın sıfır dünya kopyası (gercek.dunya.uygula, taramadaki gibi normalleştirmeden sonra) da
işlenir. Yalnız gösterir, sonuç dosyalarına yazmaz. Bağlı: gercek.tarama, gercek.kanit, gercek.dunya, moduller.rf, arayuz.renk.
"""
from __future__ import annotations

import base64
import json

import numpy as np

from arayuz.renk import rgb_png

GENISLIK = 512           # görsel zaman sütunu
DM_SATIR = 64

_TANI_AD_EN = {"gerçek darbe": "real burst", "parazit/alet": "interference/instrument", "işlem kalıntısı": "processing artefact",
               "gürültü dalgalanması": "noise fluctuation"}
_DEGER_EN = {"evet": "yes", "hayir": "no", "hayır": "no"}


def tani_en(d: dict | None) -> dict | None:
    """Arayüz için tanı sonucunun İngilizce kopyası (çekirdeğin çıktısı ve kayıtlar değişmez)."""
    if not d:
        return d
    import re
    e = dict(d)
    if isinstance(d.get("testler"), dict):
        e["testler"] = {k: _DEGER_EN.get(v, v) if isinstance(v, str) else v for k, v in d["testler"].items()}
    def neden(s: str) -> str:
        s = re.sub(r"= (evet|hayir|hayır)\b", lambda m: "= " + _DEGER_EN[m.group(1)], s)
        return s.replace("olabilirlik", "likelihood").replace("en yüksek", "highest")
    if isinstance(d.get("dislama"), list):
        e["dislama"] = [dict(x, ad=_TANI_AD_EN.get(x.get("ad"), x.get("ad")), neden=neden(x.get("neden", ""))) for x in d["dislama"]]
    return e


def _png64(a, olcek=(1.0, 99.5)) -> str:
    return "data:image/png;base64," + base64.b64encode(rgb_png(a, *olcek)).decode()


def _sutunla(x: np.ndarray, n: int = GENISLIK) -> np.ndarray:
    k = max(x.shape[-1] // n, 1)
    m = (x.shape[-1] // k) * k
    return x[..., :m].reshape(*x.shape[:-1], -1, k).mean(-1)


def parca_isle(dosya, i: int, esik: float = 6.0, yontem: str = "svd_prizma", dunya: int | None = None,
               puanlayici: dict | None = None, puanla: int = 8, dm_aralik: tuple | None = None,
               olcek: tuple = (1.0, 99.5), diziler: bool = False, kimlik: tuple | None = None,
               tani_kalibre: bool = False, tani_tablo: str = "arecibo", bilinmeyen_alet: str | None = None) -> dict:
    """dunya: sıfır dünya kimliği (ör. 21 = d21 denetim dünyası; blok içi ters, taramadaki "d<k>" yönü) ya da None.
    puanlayici: gercek.ogrenen_puanlayici.canli_puanlayici çıktısı; verilirse S/N'si en yüksek `puanla` aday, eğitimdekiyle
    AYNI özellik hesabıyla (egitim_kumesi.ozellik_satiri: adayın çevresindeki 5 s'lik kesit) puanlanır; kalanların kovası None.
    dm_aralik: arama aralığı (varsayılan taramanınki, 450–650); olcek: görüntü renk ölçeği (alt, üst yüzdelik).
    bilinmeyen_alet: "lovell" | "arecibo_57644" | "arecibo_57645" → S/N'si en yüksek `puanla` adaya kalibre bilinmeyen
    dedektörü puanı (moduller.rf.bilinmeyen_kart; model data/model/ altında yoksa kart "model yok" der)."""
    from gercek.dunya import uygula
    from gercek.kanit import kaydir_topla
    from gercek.tarama import DM_ARALIK, PARCA_S, SEYRELTME, dm_listesi, normallestir, ortusme_ornek, seyrelt
    from moduller.rf.arama import aday_ara
    from moduller.rf.modul import RFGeometri
    from moduller.rf.zemin import ayir
    g0 = dosya.geometri
    geo = RFGeometri(g0.tsamp_s * SEYRELTME, g0.f_mhz)
    kendi = int(round(PARCA_S / geo.tsamp_s))
    if dm_aralik is None:
        dm_aralik = DM_ARALIK
    ovl = ortusme_ornek(geo, dm_aralik)
    bas = i * kendi
    x = seyrelt(dosya.parca(bas * SEYRELTME, (kendi + ovl) * SEYRELTME), SEYRELTME)
    z, m = normallestir(x)
    if dunya is not None:   # taramadaki parca_tara ile aynı yer: normalleştirmeden sonra, temizlemeden önce
        z, m = uygula(z, m, geo.f, int(dunya), True)
    cek = None
    if yontem == "svd_prizma":
        # B1 (tek hat): zemin ayırma ve aday araması ÇEKİRDEK döngüsünden (korunum denetimi, BİLİNMİYOR yarışı, kovalar);
        # adaylar eski yolla (svd_prizma + aday_ara) birebir aynı (testler/rf/test_parca_cekirdek.py)
        from moduller.rf.parca_cekirdek import parca_cekirdek
        from moduller.rf.tani import TaniPuanlayici
        sure = dosya.n_ornek * g0.tsamp_s
        kenar = int(round(0.010 / geo.tsamp_s))

        def sinir(t0):      # B2 "sınır" testi: dosya başı/sonuna ≤ 1 s ya da parça başına ≤ 10 ms (taramadaki tanım)
            t = (bas + t0) * geo.tsamp_s
            return t <= 1.0 or sure - t <= 1.0 or t0 <= kenar
        cek = parca_cekirdek(z, m, geo, esik=esik, dm_aralik=tuple(dm_aralik), puanlayici=TaniPuanlayici(kimlik, tani_kalibre, tani_tablo), sinir_fn=sinir)
        temiz = cek["temiz"]
        bilesen = z - temiz
    else:
        temiz, bilesen = z, np.zeros_like(z)
    korunum = float(np.max(np.abs(z[m] - (temiz[m] + bilesen[m])))) if m.any() else 0.0   # aktif kanallarda ham = temiz + bileşen
    if cek is not None:
        korunum = max(korunum, cek["korunum"]["en_buyuk_hata"])
    temiz = np.where(m[:, None], temiz, 0.0)
    gor = slice(0, min(kendi, z.shape[1]))
    dms = np.linspace(dm_aralik[0], dm_aralik[1], DM_SATIR)
    dmt = np.stack([kaydir_topla(temiz, m, geo, float(d))[0] for d in dms])
    adaylar = []

    class _B:   # çekirdek adayı → aday_ara Bulgu biçimi
        def __init__(self, a):
            self.t0_ornek, self.w_ornek, self.dm, self.snr = a["t0_ornek"], a["w_ornek"], a["dm"], a["snr"]
            self.cek = a

    bulgular = ([_B(a) for a in cek["adaylar"]] if cek is not None
                else aday_ara(temiz, geo, dm_listesi(geo, m, dm_aralik), esik=esik, kanal_maske=m))
    for b in bulgular:
        if 0 <= b.t0_ornek < kendi:
            adaylar.append({"t_s": round((bas + b.t0_ornek + b.w_ornek / 2) * geo.tsamp_s, 3), "dm": round(float(b.dm), 1),
                            "w_ms": round(b.w_ornek * geo.tsamp_s * 1e3, 2), "snr": round(float(b.snr), 2),
                            "x": round((b.t0_ornek + b.w_ornek / 2) / kendi, 4),
                            "y": round(float((b.dm - dm_aralik[0]) / (dm_aralik[1] - dm_aralik[0])), 4),
                            "i0": int(b.t0_ornek + b.w_ornek // 2), "w_ornek": int(b.w_ornek),
                            **({"cekirdek_kova": b.cek["kova"], "dagilim": {k: round(float(v), 3) for k, v in b.cek["dagilim"].items()},
                                "tani": tani_en(b.cek.get("tani"))}
                               if hasattr(b, "cek") else {})})
    adaylar.sort(key=lambda a: -a["snr"])
    if puanlayici is not None:
        _puanla(dosya, adaylar, puanlayici, puanla, "ileri" if dunya is None else f"d{int(dunya)}")
    bil = None
    if bilinmeyen_alet and dunya is None:
        import os
        from moduller.rf.bilinmeyen_kart import MODEL_KLASOR, alet_penceresi, bilinmeyen_kart_ekle
        my = os.path.join(MODEL_KLASOR, f"bilinmeyen_{bilinmeyen_alet}.npz")
        if os.path.isfile(my):
            bilinmeyen_kart_ekle(adaylar, my, alet_penceresi(bilinmeyen_alet, dosya.yol), n=puanla, alet=bilinmeyen_alet)
            bil = {"alet": bilinmeyen_alet, "durum": "scored"}
        else:
            bil = {"alet": bilinmeyen_alet, "durum": "no model (moduller.rf.bilinmeyen_kart.egit_kaynaktan)"}
    aktif = np.flatnonzero(m)
    return {"cekirdek": None if cek is None else {"zemin_kip": cek["zemin_kip"], "durma": cek["durma"], "korunum_gecti": cek["korunum"]["gecti"]},
            "i": i, "t0": round(bas * geo.tsamp_s, 3), "t1": round((bas + gor.stop) * geo.tsamp_s, 3),
            "ham_png": _png64(_sutunla(z[aktif][:, gor]), olcek), "temiz_png": _png64(_sutunla(temiz[aktif][:, gor]), olcek),
            "bilesen_png": _png64(_sutunla(bilesen[aktif][:, gor]), olcek),
            "dmt_png": _png64(_sutunla(dmt[::-1][:, gor]), olcek),       # üstte büyük DM
            "dm_aralik": [float(dm_aralik[0]), float(dm_aralik[1])],
            "korunum_hata": korunum, "dunya": None if dunya is None else int(dunya),
            "kip": int(np.linalg.matrix_rank(bilesen[aktif]) if np.any(bilesen) else 0),
            "adaylar": adaylar, "bilinmeyen_dedektoru": bil,
            **({"_temiz": _sutunla(temiz[aktif][:, gor]), "_dmt": _sutunla(dmt[::-1][:, gor]),
                "_z": temiz, "_m": m, "_geo": geo} if diziler else {}),
            "puanlayici": None if puanlayici is None else {"model": puanlayici["model"], "esik": puanlayici["esik"],
                                                           "egitim_gunu": puanlayici["egitim_gunu"]}}


def _puanla(dosya, adaylar: list[dict], pk: dict, n: int, yon: str) -> None:
    from gercek.aday_ozellik import OZELLIKLER
    from gercek.egitim_kumesi import ozellik_satiri
    from gercek.kiyas import Aday
    from gercek.ogrenen_puanlayici import aday_degerlendir
    for j, a in enumerate(adaylar):
        a.update(kova=None, puan=None, p_gercek=None, bilinmiyor=None)
        if j >= n:
            continue
        aa = Aday(a["t_s"], a["dm"], a["w_ms"] / 1e3, a["snr"])
        f = ozellik_satiri(dosya, aa, yon, "svd_prizma")
        if f is None:          # dosya kenarı: 5 s'lik kesit sığmıyor
            a["kova"] = "kenar"
            continue
        satir = {"t_s": aa.t_s, "dm": aa.dm, "w_s": aa.w_s, "snr": aa.snr, **dict(zip(OZELLIKLER, f))}
        a.update(aday_degerlendir(pk, satir))


def sse(olay: str, veri: dict) -> bytes:
    def _sayi(o):   # numpy sayıları / dizileri JSON'a
        return o.tolist() if hasattr(o, "tolist") else float(o)
    return f"event: {olay}\ndata: {json.dumps(veri, ensure_ascii=False, default=_sayi)}\n\n".encode("utf-8")
