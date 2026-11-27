"""44. dal fikir motoru hattı: bölge seçimi (42. dal olay haritası), tahlil bulguları, motor kapısı (korunum + yok edici
ailenin sıfır dünyalarında boş kazanç sınavı + Bonferroni) ve ön kayıtlı F1–F5 koşuları. Neden: fikrin kaynağından bağımsız,
boş dünyada kalibre edilmiş kabul. Bağlı: moduller.rf.sablonlar, cekirdek.fikir, gercek.kalinti_muayene.
Çıktı: iş başına JSON (Colab hücresi colab/fikir_motoru_tek_hucre.py).
"""
from __future__ import annotations

import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from cekirdek.fikir import Fikir, sozluk  # noqa: E402
from cekirdek.kalinti_muayene import deneysel_p  # noqa: E402
from gercek.kalinti_muayene import (BLOK_S, N_ALT, _karo_p_kendi, bulgular, dunyalar, ekle,  # noqa: E402
                                    sentetik_arka_plan, sentetik_geo, tahlil)
from moduller.rf.kalinti_karo import karo_istatistikleri  # noqa: E402
from moduller.rf.sablonlar import kural_motoru, uydur, yok_edici  # noqa: E402

ALFA, N_BOS, BUTCE = 0.05, 40, 2
SINANABILIR = [("T1", {"isaret": 1}), ("T1", {"isaret": -1}), ("T2", {}), ("T3", {})]
TURLER = ["bilinen", "ters", "ton", "trombon", "dizi", "anlik_genis", "dar_ton"]
DOGRU = {"bilinen": [("T1", 1)], "ters": [("T1", -1)], "ton": [("T2", None)], "trombon": [("T2", None), ("T1", 1)],
         "dizi": [("T3", None)], "anlik_genis": [], "dar_ton": []}


def bos_dunyalar_80(x, m):
    """44c: C ailesinin 80 dünyası: d5–d44 (blok içi ters) ve n5–n44 (blok içi ters değil)."""
    from gercek.dunya import permutasyon
    aktif = np.flatnonzero(m)
    out = []
    for ters in (True, False):
        for k_ in range(5, 45):
            p = permutasyon(x.shape[0], aktif, k_, ters)
            out.append((x[p], m[p]))
    return out


def kapi(fikir: Fikir, x, m, geo, n_bos: int = N_BOS, tohum: int = 0, k: int = BUTCE, bos=None) -> dict:
    """Motor kapısı: korunum, veri kazancı, yok edici ailenin n_bos sıfır dünyasında aynı aramanın kazançları;
    kabul ⇔ sınanabilir ve deneysel p ≤ α/k. Sınanamaz fikir silinmez, durum 'sinanamaz' olur."""
    u = uydur(fikir.sablon, x, m, geo, dict(fikir.param))
    out = {"fikir": sozluk(fikir), "param": u["param"], "kazanc": u["kazanc"], "korunum": u["korunum"]}
    aile = yok_edici(fikir.sablon, dict(fikir.param))
    if aile is None:
        out.update({"durum": "sinanamaz", "kabul": False, "p": None, "bos": []})
        return out
    dun = bos(x, m) if bos is not None else dunyalar(x, m, n_bos)
    bos = [uydur(fikir.sablon, y, my, geo, dict(fikir.param))["kazanc"] for y, my in dun]
    p = deneysel_p(u["kazanc"], np.array(bos))
    out.update({"durum": "sinandi", "aile": aile, "p": p, "bos": bos, "kabul": bool(p <= ALFA / k)})
    return out


PAY = 1.75     # s: bölge DM 1000 süpürmesini (≈ 2.9 s) içerir; tahlil ve şablonlar aynı 4.5 s'lik blokta


def _kes(x, i, pay, geo):
    a = max(int((i * BLOK_S - pay) / geo.tsamp_s), 0)
    b = min(int(((i + 1) * BLOK_S + pay) / geo.tsamp_s), x.shape[1])
    return x[:, a:b], (a, b)


def bolge_sec(x, m, geo, merkez: int | None = None):
    """Olay haritasında en küçük p'li karo (eklemede: zamanı eklemenin ±0.5 s içinde olanlar arasından). Döner: ±1.75 s'lik
    blok, sınırları, karo p'si."""
    p = _karo_p_kendi(karo_istatistikleri(x, m, geo, BLOK_S, N_ALT))
    adaylar = range(p.shape[0])
    if merkez is not None:
        tz = merkez * geo.tsamp_s
        adaylar = [i for i in adaylar if i * BLOK_S - 0.5 <= tz <= (i + 1) * BLOK_S + 0.5]
    i = min(adaylar, key=lambda i: p[i].min())
    sb, ab = _kes(x, i, PAY, geo)
    return sb, ab, float(p[i].min())


_REF = None


def _ref(k: int = 20):
    """Tahlil referansı, bölgelerle AYNI kuralla: 42. dalın sıfır dünyalarında (tohum 42, 40 C dünyası) olay haritasının
    en küçük p'li karoları, ±1.75 s blokta (42. daldaki M3 uyumsuzluğundan ders)."""
    global _REF
    if _REF is None:
        from gercek.kalinti_muayene import DONUSUMLER
        geo = sentetik_geo()
        x, m = sentetik_arka_plan(16.0, 42, geo)
        adaylar = []
        for y, my in dunyalar(x, m, 40):
            p = _karo_p_kendi(karo_istatistikleri(y, my, geo, BLOK_S, N_ALT))
            for i in np.argsort(p.min(1))[:3]:
                adaylar.append((float(p[i].min()), y, my, int(i)))
        adaylar.sort(key=lambda a: a[0])
        _REF = {"oran": {d: [] for d in DONUSUMLER}, "acf": [], "tahliller": []}
        for _, y, my, i in adaylar[:k]:
            t = tahlil(_kes(y, i, PAY, geo)[0], my, geo)
            _REF["tahliller"].append(t)
            _REF["acf"].append(t["olcum"]["acf"])
            for d in DONUSUMLER:
                _REF["oran"][d].append(t["oran"][d])
    return _REF


def bolge_isi(tur: str | None, tohum: int, snr: float = 30.0) -> dict:
    """Tek bölge: sentetik alet (16 s), isteğe bağlı ekleme, bölge seçimi, tahlil bulguları, kural motoru önerileri ve
    dört sınanabilir fikrin (+ iki sınanamazın) kapı sonuçları."""
    geo = sentetik_geo()
    rng = np.random.default_rng(tohum)
    x, m = sentetik_arka_plan(16.0, tohum, geo)
    merkez = None
    if tur:
        merkez = int(rng.integers(int(2 / geo.tsamp_s), x.shape[1] - int(2 / geo.tsamp_s)))
        x = ekle(x, m, geo, tur, snr, merkez, int(rng.integers(1 << 30)))
    blok, (a, b), p_karo = bolge_sec(x, m, geo, merkez)
    bul = bulgular(tahlil(blok, m, geo), _ref())
    oneriler = [sozluk(f) for f in kural_motoru(bul, BUTCE)]
    sonuc = [kapi(Fikir(s, p, "", "hepsi"), blok, m, geo) for s, p in SINANABILIR + [("T4", {}), ("T1", {"a": 0.0})]]
    return {"tur": tur, "tohum": tohum, "merkez": merkez, "bolge": (a, b), "p_karo": p_karo, "bulgular": bul,
            "oneriler": oneriler, "kapilar": sonuc}


def isler() -> list[tuple]:
    out = [("sifir", None, 44000 + i) for i in range(50)]
    for j, t in enumerate(TURLER):
        out += [(t, t, 44100 + 100 * j + i) for i in range(20)]
    return out


def bolge_isi_44c(tur: str | None, tohum: int, snr: float = 30.0) -> dict:
    """44c: dört sınanabilir şablonun hepsi, 80 C dünyasıyla, α/4; karar şablonu = kabul edilenlerden en büyük kazançlı."""
    geo = sentetik_geo()
    rng = np.random.default_rng(tohum)
    x, m = sentetik_arka_plan(16.0, tohum, geo)
    merkez = None
    if tur:
        merkez = int(rng.integers(int(2 / geo.tsamp_s), x.shape[1] - int(2 / geo.tsamp_s)))
        x = ekle(x, m, geo, tur, snr, merkez, int(rng.integers(1 << 30)))
    blok, (a, b), p_karo = bolge_sec(x, m, geo, merkez)
    sonuc = [kapi(Fikir(s, p, "", "tam"), blok, m, geo, k=4, bos=bos_dunyalar_80) for s, p in SINANABILIR]
    kab = [r for r in sonuc if r["kabul"]]
    karar = max(kab, key=lambda r: r["kazanc"]) if kab else None
    return {"tur": tur, "tohum": tohum, "merkez": merkez, "bolge": (a, b), "p_karo": p_karo, "kapilar": sonuc,
            "karar": None if karar is None else {"sablon": karar["fikir"]["sablon"], "fikir_param": karar["fikir"]["param"],
                                                 "param": karar["param"], "kazanc": karar["kazanc"]}}


def isler_44c() -> list[tuple]:
    out = [("sifir", None, 46000 + i) for i in range(50)]
    for j, t in enumerate(TURLER):
        out += [(t, t, 46100 + 100 * j + i) for i in range(20)]
    return out


# ---------------------------------------------------------------- 44b: önceliklendirme ve dil modeli kaynağı

ANAHTARLAR = ["T1+", "T1-", "T2", "T3"]           # SINANABILIR ile aynı sıra


def secim_kazanc(kapilar: list[dict], butce: int = 2) -> list[str]:
    """K2: ham veri kazancı en büyük `butce` şablon (sıfır dünya kullanmaz)."""
    sira = np.argsort([-k["kazanc"] for k in kapilar], kind="stable")[:butce]
    return [ANAHTARLAR[i] for i in sira]


def butceli_karar(kapilar: list[dict], secim: list[str], butce: int = 2) -> dict | None:
    """Seçilen şablonlar arasında p ≤ α/butce olanlardan en büyük kazançlı kapı; yoksa None (açıklanamadı)."""
    kab = [kapilar[ANAHTARLAR.index(a)] for a in secim if kapilar[ANAHTARLAR.index(a)]["p"] <= ALFA / butce]
    return max(kab, key=lambda r: r["kazanc"]) if kab else None


def bolge_isi_44b(tur: str | None, tohum: int, snr: float = 30.0) -> dict:
    """44b: 44c'nin dört kapısı (80 C dünyası; p'ler her kaynağın kararına ortak) + kural motoru önerisi + metin haritası."""
    from moduller.rf.metin_ozet import harita, metin
    geo = sentetik_geo()
    rng = np.random.default_rng(tohum)
    x, m = sentetik_arka_plan(16.0, tohum, geo)
    merkez = None
    if tur:
        merkez = int(rng.integers(int(2 / geo.tsamp_s), x.shape[1] - int(2 / geo.tsamp_s)))
        x = ekle(x, m, geo, tur, snr, merkez, int(rng.integers(1 << 30)))
    blok, (a, b), p_karo = bolge_sec(x, m, geo, merkez)
    bul = bulgular(tahlil(blok, m, geo), _ref())
    kural = [sozluk(f) for f in kural_motoru(bul, BUTCE)]
    sonuc = [kapi(Fikir(s, p, "", "tam"), blok, m, geo, k=4, bos=bos_dunyalar_80) for s, p in SINANABILIR]
    return {"tur": tur, "tohum": tohum, "merkez": merkez, "bolge": (a, b), "p_karo": p_karo, "bulgular": bul,
            "kural": kural, "harita": metin(harita(blok, m)), "kapilar": sonuc}


def isler_44b() -> list[tuple]:
    out = [("sifir", None, 48000 + i) for i in range(50)]
    for j, t in enumerate(TURLER):
        out += [(t, t, 48100 + 100 * j + i) for i in range(20)]
    return out


def dil_istegi(sonuclar: list[dict], tohum: int = 0) -> tuple[dict, dict]:
    """Dil modeli isteği: karıştırılmış anlamsız bölge numaraları, metin haritası, dört uydurmanın ham kazancı ve
    parametreleri. Tür ve sıfır dünya p'leri verilmez. Döner: (istek, {numara: tohum}) — anahtar ayrı saklanır."""
    from moduller.rf.sablonlar import SABLON_TANIM
    sira = np.random.default_rng(tohum).permutation(len(sonuclar))
    bolgeler, anahtar = [], {}
    for no, i in enumerate(sira):
        r = sonuclar[int(i)]
        anahtar[no] = r["tohum"]
        bolgeler.append({"bolge": no, "harita": r["harita"],
                         "uydurmalar": {a: {"kazanc": round(float(k["kazanc"]), 1), "param": k["param"]}
                                        for a, k in zip(ANAHTARLAR, r["kapilar"])}})
    istek = {"sablonlar": {"T1+": SABLON_TANIM["T1"] + " (a > 0: yuksek frekans once gelir)",
                           "T1-": SABLON_TANIM["T1"] + " (a < 0: dusuk frekans once gelir)",
                           "T2": SABLON_TANIM["T2"], "T3": SABLON_TANIM["T3"]},
             "harita_aciklama": "16 bant (00 = en yuksek frekans) x 64 zaman hucresi; rakam 0-9 = hucrenin gurultu ustu "
                                "anlamliligi (0 = gurultu).",
             "bolgeler": bolgeler}
    return istek, anahtar
