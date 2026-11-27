"""41. dal (tasarım docs/superpowers/specs/2026-11-19-bilim-dongusu-design.md, Bölüm B): kendini kalibre eden sıfır dünyalar
için gerçek veri bağdaştırıcısı. Arecibo aileleri (C: kanal blok permütasyonu, R: zaman tersi) önbellekteki taramalardan
kurulur; dedektör ön uç S/N kuralıdır. Sınamalar S1 (Arecibo, retrospektif), S3 (sentetik temiz), S4 (bozuk aile).
Bağlı: cekirdek.kalibrasyon_denetci, gercek (dunya_analiz, dunya_deney, egitim_kumesi, katalog, kiyas, yan_bant), moduller.rf.
"""
from __future__ import annotations

import csv
import json
import os
import sys

if __package__ in (None, ""):
    sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import numpy as np

from cekirdek.kalibrasyon_denetci import Aile, cetvel, denetle

KOK = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TARAMA = os.path.join(KOK, "data", "gercek", "tarama")
DUNYA = os.path.join(KOK, "data", "gercek", "dunya")
CIKTI = os.path.join(KOK, "data", "gercek", "oz_kalibrasyon")
KIMLIK = (540.0, 600.0)
ALET_SNR = (6.0, 7.0)
SIZINTI_DUZEY = (8, 15)


def alet_bolgesinde(dm: float, snr: float) -> bool:
    """Alet korunumu (b) bölgesi: kimlik penceresi ve DM yan bantları dışı, S/N bandı içinde (tasarım B.6-6)."""
    from gercek.yan_bant import Y
    if KIMLIK[0] <= dm <= KIMLIK[1] or any(lo <= dm <= hi for lo, hi in Y):
        return False
    return ALET_SNR[0] <= snr < ALET_SNR[1]


def _sizinti(dosya: str) -> tuple[int, int] | None:
    yol = os.path.join(DUNYA, dosya)
    if not os.path.isfile(yol):
        return None
    from gercek.dunya_deney import s1_ozet
    o = s1_ozet(yol)
    return (sum(o[d]["sizinti"] for d in SIZINTI_DUZEY if d in o), sum(o[d]["n"] for d in SIZINTI_DUZEY if d in o))


def _arecibo_temel():
    """Günler, süreler, parlak ileri maskesi, maskeli saatler ve katalog (dunya_analiz ile aynı kurallar)."""
    from gercek.dunya_analiz import MASKE_SNR, araliklar, maskeli_sure
    from gercek.dunya_deney import YONTEM, _yollar
    from gercek.egitim_kumesi import adaylar
    from gercek.katalog import katalog_oku
    from gercek.tarama import SEYRELTME
    from moduller.rf.okuyucu import FilDosyasi
    sureler = {g: FilDosyasi(y).sure_s for g, y in _yollar().items()}
    tsamp = 8.192e-05 * SEYRELTME
    oku = lambda g, yon: adaylar(os.path.join(TARAMA, f"{g}_{YONTEM}_{yon}.csv"), sureler[g], tsamp)
    ileri = {g: oku(g, "ileri") for g in sureler}
    maske = {g: araliklar([a.t_s for a in ileri[g] if a.snr >= MASKE_SNR], sureler[g]) for g in sureler}
    saat = {g: maskeli_sure(sureler[g], maske[g]) / 3600 for g in sureler}
    return sureler, oku, ileri, maske, saat, katalog_oku()


def _katalog_disi(ileri, kat, g):
    from gercek.kiyas import eslestir
    es = {id(v) for v in eslestir([d for d in kat if d.gun == g], ileri).values()}
    return [a for a in ileri if id(a) not in es]


def aileler_arecibo() -> list[Aile]:
    """C: eşik d9–d20, denetim d21–d24; R: tek dünya ("ters"), denetim yok. Puan = S/N."""
    from gercek.dunya_analiz import icinde
    from gercek.dunya_deney import B_DUNYA, C_DUNYA
    from moduller.rf.sifir_aileleri import AILELER
    sureler, oku, ileri, maske, saat, kat = _arecibo_temel()

    def puanlar(yonler):
        return np.array([a.snr for g in sureler for y in yonler for a in oku(g, y) if not icinde(a.t_s, maske[g])])

    def alet(yonler):
        return np.array([a.snr for g in sureler for y in yonler for a in oku(g, y)
                         if not icinde(a.t_s, maske[g]) and alet_bolgesinde(a.dm, a.snr)])
    gercek_alet = np.array([a.snr for g in sureler for a in _katalog_disi(ileri[g], kat, g)
                            if not icinde(a.t_s, maske[g]) and alet_bolgesinde(a.dm, a.snr)])
    s1 = sum(saat.values())
    yB, yC = [f"d{k}" for k in B_DUNYA], [f"d{k}" for k in C_DUNYA]
    C = Aile("C", AILELER["C"], puanlar(yB), s1 * len(yB), puanlar(yC), s1 * len(yC), _sizinti("s1_sizinti.csv"),
             gercek_alet, alet(yB), s1, s1 * len(yB))
    R = Aile("R", AILELER["R"], puanlar(["ters"]), s1, None, 0.0, _sizinti("s1_sizinti_r.csv"),
             gercek_alet, alet(["ters"]), s1, s1)
    return [C, R]


def cetvel_arecibo(sertifika: dict) -> dict:
    """Fiziksel boş (yalnız cetvel): ileri verinin DM yan bantlarında katalog dışı eşik üstü aday sayısı, yan bantların
    sıfır dünya yanlışları içindeki payıyla (C eşik dünyaları) tüm DM aralığına taşınır."""
    from gercek.dunya_analiz import icinde
    from gercek.dunya_deney import B_DUNYA
    from gercek.yan_bant import Y
    if sertifika.get("esik") is None:
        return {"uyari": "eşik yok"}
    esik = sertifika["esik"]
    sureler, oku, ileri, maske, saat, kat = _arecibo_temel()
    yanda = lambda dm: any(lo <= dm <= hi for lo, hi in Y)
    k = sum(1 for g in sureler for a in _katalog_disi(ileri[g], kat, g)
            if a.snr >= esik and yanda(a.dm) and not icinde(a.t_s, maske[g]))
    yanlis = [a.dm for g in sureler for y in [f"d{j}" for j in B_DUNYA] for a in oku(g, y)
              if a.snr >= esik and not icinde(a.t_s, maske[g])]
    pay = float(np.mean([yanda(d) for d in yanlis])) if yanlis else float("nan")
    s = sum(saat.values())
    out = cetvel(sertifika, k, s * pay) if pay and np.isfinite(pay) else {"uyari": "pay hesaplanamadı"}
    out.update({"yan_bant_sayim": k, "yan_bant_payi": pay, "saat": s})
    return out


def bozuk_aile(sizinti: tuple[int, int], puan: np.ndarray | None = None, saat: float = 1.0) -> Aile:
    """S4 için sızdıran aile (td: zaman ters + blok içi ters; 15. dalda geçersiz bulunan kontrol)."""
    return Aile("TD", ("dagilmis_darbe",), np.zeros(1) if puan is None else puan, saat, sizinti=sizinti)


# ---------------------------------------------------------------- S3: sentetik temiz veri

def _sentetik_geo():
    from moduller.rf.modul import RFGeometri
    return RFGeometri(6.5536e-4, tuple(1774.53125 - 12.5 * np.arange(64)))


def _tara(z, geo, esik=6.0):
    from gercek.hizli_pencere import svd_prizma_gram
    from gercek.tarama import dm_listesi
    from moduller.rf.arama import aday_ara
    m = np.ones(z.shape[0], bool)
    t = z - svd_prizma_gram(z, geo)
    return aday_ara(t, geo, dm_listesi(geo, m), esik=esik, kanal_maske=m)


def s3_sentetik(n_parca: int = 40, n_dunya: tuple[int, int] = (8, 4), n_ekleme: int = 40, tohum: int = 41) -> dict:
    """Alet etkisi olmayan beyaz gürültü (64 kanal, Arecibo geometrisi, 8 s parçalar). C ve R aileleri aynı denetimden
    geçer; beklenen: gereksiz "aralıklı"/"yok" yok."""
    from gercek import bilinmeyen_tur as BT
    from gercek.dunya import permutasyon
    from moduller.rf.sifir_aileleri import AILELER, zaman_ters
    geo = _sentetik_geo()
    n = int(round(8.0 / geo.tsamp_s))
    rng = np.random.default_rng(tohum)
    parcalar = [rng.normal(size=(64, n)) for _ in range(n_parca)]
    saat = n_parca * 8.0 / 3600
    hepsi = np.arange(64)
    C_dunya = lambda k: (lambda z: z[permutasyon(64, hepsi, k, True)])
    nB, nC = n_dunya

    def puan_ve_alet(donusumler):
        p, al = [], []
        for d in donusumler:
            for z in parcalar:
                for a in _tara(d(z), geo):
                    p.append(a.snr)
                    if alet_bolgesinde(a.dm, a.snr):
                        al.append(a.snr)
        return np.array(p), np.array(al)

    def sizinti(donusum):
        s = 0
        f = np.asarray(geo.f)
        for i in range(n_ekleme):
            z = rng.normal(size=(64, n))
            P = BT._darbe(geo, np.ones(64, bool), n // 2, float(rng.uniform(455, 645)), 0.002, float(f.mean()),
                          2 * float(np.ptp(f)), n)
            P = P * (15.0 / np.sqrt(np.sum(P ** 2)))
            ad = [a for a in _tara(donusum(z + P), geo) if abs(a.t0_ornek + a.w_ornek / 2 - n // 2) <= 30]
            s += bool(ad)
        return s, n_ekleme
    gercek_alet = puan_ve_alet([lambda z: z])[1]
    pB, aB = puan_ve_alet([C_dunya(k) for k in range(9, 9 + nB)])
    pC, _ = puan_ve_alet([C_dunya(k) for k in range(21, 21 + nC)])
    pR, aR = puan_ve_alet([zaman_ters])
    C = Aile("C", AILELER["C"], pB, saat * nB, pC, saat * nC, sizinti(C_dunya(1)), gercek_alet, aB, saat, saat * nB)
    R = Aile("R", AILELER["R"], pR, saat, None, 0.0, sizinti(zaman_ters), gercek_alet, aR, saat, saat)
    return {"sertifika": denetle([C, R]), "saat_dunya_basina": saat}


def s4_bozuk_aile() -> dict:
    """td ailesi (15. dalda sızdırdığı ölçülen) C ve R ile birlikte; (a) ile silinmeli."""
    from gercek.dunya_analiz import icinde
    sureler, oku, ileri, maske, saat, kat = _arecibo_temel()
    td = np.array([a.snr for g in sureler for y in ("td1", "td2", "td3") for a in oku(g, y)
                   if not icinde(a.t_s, maske[g])])
    aileler = aileler_arecibo() + [bozuk_aile(_sizinti("s1_sizinti_td.csv"), td, 3 * sum(saat.values()))]
    return {"sertifika": denetle(aileler)}


def aileler_lovell(resim_yol: str | None = None, puan_yol: str | None = None) -> tuple[list[Aile], dict]:
    """S2: Lovell, dondurulmuş Arecibo ağı (pA). C: eşik d9–d16, denetim d21–d24; R: zaman tersi; sınama kümesi d25–d32
    (aileye girmez, yalnız kapı için). Maske: parlak ileri (S/N ≥ 15) ±2 s, dosya başına."""
    from gercek.dunya_analiz import araliklar, icinde, maskeli_sure
    from gercek.lovell_deney import dosyalar
    from moduller.rf.okuyucu import FilDosyasi
    from moduller.rf.sifir_aileleri import AILELER
    ag = os.path.join(KOK, "data", "lovell", "ag")
    V = np.load(resim_yol or os.path.join(ag, "resimler_lovell.npz"))
    P = np.load(puan_yol or os.path.join(ag, "puanlar_lovell_s2.npz"))
    assert int(P["n"]) == len(V["rol"]), "puan dosyası resim dosyasıyla uyuşmuyor"
    pA = P["pA"]
    dosya, dunya, rol, kay, t, snr, dm = (V[k] for k in ("dosya", "dunya", "rol", "kaynak", "t_s", "snr", "dm"))
    t = np.array(t, float)
    r_sat = np.flatnonzero(dunya == -2)
    if r_sat.size and "w_s" in V.files:                    # R: ters parça içi zaman → ileri zaman (41. dal genel denetimi)
        from gercek.lovell_ag import R_ileri_zamanlar
        t[r_sat] = R_ileri_zamanlar(dosya[r_sat], t[r_sat], V["w_s"][r_sat])
    sureler = {e["ad"]: FilDosyasi(e["tam"]).sure_s for e in dosyalar()}
    parlak = {}
    for i in np.flatnonzero((dunya == -1) & (snr >= 15.0)):
        parlak.setdefault(str(dosya[i]), []).append(float(t[i]))
    ar = {f: araliklar(parlak.get(f, []), s) for f, s in sureler.items()}
    saat1 = sum(maskeli_sure(s, ar[f]) for f, s in sureler.items()) / 3600
    acik = np.array([kay[i] == "aday" and not icinde(float(t[i]), ar[str(dosya[i])]) for i in range(len(rol))])
    sec = lambda kosul: acik & kosul
    dset = lambda ds: np.isin(dunya, ds)
    alet = np.array([alet_bolgesinde(float(dm[i]), float(snr[i])) for i in range(len(rol))])
    gercek_alet = snr[sec((dunya == -1) & alet)]
    eB, eC, eS = list(range(9, 17)), [21, 22, 23, 24], list(range(25, 33))
    C = Aile("C", AILELER["C"], pA[sec(dset(eB))], saat1 * len(eB), pA[sec(dset(eC))], saat1 * len(eC), None,
             gercek_alet, snr[sec(dset(eB) & alet)], saat1, saat1 * len(eB))
    R = Aile("R", AILELER["R"], pA[sec(dunya == -2)], saat1, None, 0.0, None, gercek_alet, snr[sec((dunya == -2) & alet)],
             saat1, saat1)
    return [C, R], {"s2_puan": pA[sec(dset(eS))], "s2_saat": saat1 * len(eS), "saat_dunya_basina": saat1}


def s2_lovell() -> dict:
    """Kapı: sertifikanın [alt, üst] aralığı, hiç kullanılmamış d25–d32 dünyalarındaki eşik üstü hızı kapsar."""
    aileler, ek = aileler_lovell()
    s = denetle(aileler)
    if s["esik"] is None or s["hiz"] is None:
        return {"sertifika": s, "s2": {"karar": "TUTMADI", "neden": "kalibrasyon yok"}}
    k = int(np.sum(np.asarray(ek["s2_puan"], np.float64) >= s["esik"]))
    hiz = k / ek["s2_saat"]
    kapsar = s["hiz"]["alt"] <= hiz <= s["hiz"]["ust"]
    return {"sertifika": s, "s2": {"sayim": k, "saat": ek["s2_saat"], "hiz": hiz, "kapsar": bool(kapsar),
                                   "karar": "TUTTU" if kapsar else "TUTMADI"}}


def _jsonla(o):
    if isinstance(o, dict):
        return {k: _jsonla(v) for k, v in o.items()}
    if isinstance(o, (list, tuple)):
        return [_jsonla(v) for v in o]
    if isinstance(o, (np.floating, np.integer)):
        return o.item()
    return o


def calistir(hangi: str) -> dict:
    if hangi == "S1":
        s = denetle(aileler_arecibo())
        out = {"sertifika": s, "cetvel": cetvel_arecibo(s)}
    elif hangi == "S3":
        out = s3_sentetik()
    elif hangi == "S4":
        out = s4_bozuk_aile()
    elif hangi == "S2":
        out = s2_lovell()
    else:
        raise ValueError(hangi)
    os.makedirs(CIKTI, exist_ok=True)
    with open(os.path.join(CIKTI, f"{hangi}.json"), "w", encoding="utf-8") as f:
        json.dump(_jsonla(out), f, ensure_ascii=False, indent=1, default=float)
    return out


if __name__ == "__main__":
    print(json.dumps(_jsonla(calistir(sys.argv[1])), ensure_ascii=False, indent=1, default=float))
