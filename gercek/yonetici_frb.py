"""6b yönetici, Arecibo FRB 20121102A üzerinde (özellik sınıflandırıcısı, gercek.siniflandirici; günler arası çapraz: gün g'nin
puanları öbür günün eklemeleri + A dünyalarıyla eğitilen modelden — triyaj tavanıyla aynı; CNN'in eklemeleri puanlanmadığı için). Risk: 8 s'lik parça
başına A dünyalarındaki (d1–d8) temiz aday sayısı. Bütçe: B dünyaları (d9–d20), saatte 1 yanlış alarm. Hedef: A dünyalarına
eklenmiş darbeler. Değerlendirme (kapı kipi): C dünyalarında (d21–d24) yanlış alarm, katalog darbelerinde yakalama.
Kullanım: py -I gercek/yonetici_frb.py gelistirme | kapi. Bağlı: cekirdek.yonetici, gercek.derin_ag_analiz, gercek.dunya_analiz.
"""
import json
import os
import sys

import numpy as np

KOK = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, KOK)
from cekirdek.yonetici import butce_dagit, risk_siniflari  # noqa: E402

BLOK_S = 8.0
A = [f"d{k}" for k in range(1, 9)]
B = [f"d{k}" for k in range(9, 21)]
C = [f"d{k}" for k in range(21, 25)]


def veri():
    """Satırlar (gercek/dunya/kume.csv + ileri adaylar), gün başına çapraz model puanları, maske ve saatler."""
    from gercek.derin_ag_analiz import maskeler
    from gercek.dunya_analiz import _oku, icinde, maskeli_sure
    from gercek.siniflandirici import egit, puanla
    from gercek.zemin_yarisi import _sureler_yollar
    sureler, _ = _sureler_yollar()
    eski = _oku(os.path.join(KOK, "data", "gercek", "siniflandirici_svd_prizma", "kume.csv"))
    dunya = _oku(os.path.join(KOK, "data", "gercek", "dunya", "kume.csv"))
    mk = maskeler(eski, sureler)
    satir = [r for r in dunya if r["kaynak"] in ("dunya_aday", "ekleme")] + [r for r in eski if r["kaynak"] == "ileri_aday"]
    P = np.zeros(len(satir))
    for g in sorted(sureler):
        x = [h for h in sureler if h != g]
        model = egit([r for r in dunya if r["gun"] in x and r["kaynak"] == "ekleme"] +
                     [r for r in dunya if r["gun"] in x and r["kaynak"] == "dunya_aday" and r["yon"] in A
                      and not icinde(float(r["t_s"]), mk[r["gun"]])])[:3]
        i = [k for k, r in enumerate(satir) if r["gun"] == g]
        P[i] = puanla(model, [satir[k] for k in i])
    R = {"gun": np.array([r["gun"] for r in satir]), "kaynak": np.array([r["kaynak"] for r in satir]),
         "yon": np.array([r.get("yon", "ileri") for r in satir]), "t_s": np.array([float(r["t_s"]) for r in satir]),
         "satir": satir}
    maskeli = np.array([r["kaynak"] == "dunya_aday" and icinde(float(r["t_s"]), mk[r["gun"]]) for r in satir])
    saat = {g: maskeli_sure(sureler[g], mk[g]) / 3600 for g in sureler}
    return R, P, maskeli, saat, sureler


def gun_plani(R, P, maskeli, saat, sureler, g, hedef_maske=None):
    """Gün g için risk sınıfları ve bütçe dağıtımı. hedef_maske: eklemelerden hangileri hedef olarak kullanılsın."""
    gun, kay, yon, t = R["gun"], R["kaynak"], R["yon"], R["t_s"]
    n_blok = int(sureler[g] // BLOK_S) + 1
    blok = lambda i: np.clip((t[i] // BLOK_S).astype(int), 0, n_blok - 1)  # noqa: E731
    temiz = (gun == g) & (kay == "dunya_aday") & ~maskeli
    a_i = np.flatnonzero(temiz & np.isin(yon, A))
    sinif = risk_siniflari(np.bincount(blok(a_i), minlength=n_blok).astype(float))
    b_i = np.flatnonzero(temiz & np.isin(yon, B))
    e_i = np.flatnonzero((gun == g) & (kay == "ekleme"))
    if hedef_maske is not None:
        e_i = e_i[hedef_maske]
    izin = int(np.floor(len(B) * saat[g]))
    sb, se = sinif[blok(b_i)], sinif[blok(e_i)]
    o = butce_dagit([P[b_i][sb == c] for c in range(3)], [P[e_i][se == c] for c in range(3)], izin)
    return {"sinif": sinif, "blok": blok, "plan": o, "izin": izin}


def esik_uygula(plan, blok_fn, sinif, idx, P):
    if len(idx) == 0:
        return np.zeros(0, bool)
    e = np.asarray(plan["esik"])[sinif[blok_fn(idx)]]
    return P[idx] >= e


def gelistirme() -> dict:
    """Katalog kullanılmaz: eklemeler iki yarıya bölünür; bir yarıyla dağıtılır, öbür yarıda yakalama sayılır (her iki yön)."""
    R, P, maskeli, saat, sureler = veri()
    out = {}
    for g in sorted(sureler):
        n = int(np.sum((R["gun"] == g) & (R["kaynak"] == "ekleme")))
        yari = np.random.default_rng(int(g)).permutation(n) < n // 2
        top = {"yonetici": 0, "kuresel": 0, "n": 0}
        for egit_m in (yari, ~yari):
            gp = gun_plani(R, P, maskeli, saat, sureler, g, egit_m)
            e_i = np.flatnonzero((R["gun"] == g) & (R["kaynak"] == "ekleme"))[~egit_m]
            top["yonetici"] += int(esik_uygula(gp["plan"], gp["blok"], gp["sinif"], e_i, P).sum())
            top["kuresel"] += int(np.sum(P[e_i] >= gp["plan"]["kuresel_esik"]))
            top["n"] += len(e_i)
            top.setdefault("kullan", []).append(gp["plan"]["kullan"])
        out[g] = top
    return out


def kapi() -> dict:
    """Ön kayıtlı Y1–Y3: C dünyalarında aşım (Poisson), katalog darbelerinde yönetici − küresel."""
    from scipy.stats import poisson
    from gercek.dunya_analiz import _aday
    from gercek.katalog import katalog_oku
    from gercek.kiyas import eslestir
    R, P, maskeli, saat, sureler = veri()
    kat = katalog_oku()
    out = {"gunler": {}}
    X = lam = 0.0
    bul_y, bul_k = set(), set()
    for g in sorted(sureler):
        gp = gun_plani(R, P, maskeli, saat, sureler, g)
        temiz = (R["gun"] == g) & (R["kaynak"] == "dunya_aday") & ~maskeli
        c_i = np.flatnonzero(temiz & np.isin(R["yon"], C))
        xc = int(esik_uygula(gp["plan"], gp["blok"], gp["sinif"], c_i, P).sum())
        xk = int(np.sum(P[c_i] >= gp["plan"]["kuresel_esik"]))
        X, lam = X + xc, lam + len(C) * saat[g]
        il = np.flatnonzero((R["gun"] == g) & (R["kaynak"] == "ileri_aday"))
        katg = [d for d in kat if d.gun == g]

        def esles(maske):
            ad = [_aday(R["satir"][i]) for i in il[maske]]
            return {(g, k) for k in eslestir(katg, ad)}
        ey = esles(esik_uygula(gp["plan"], gp["blok"], gp["sinif"], il, P))
        ek = esles(P[il] >= gp["plan"]["kuresel_esik"])
        bul_y |= ey
        bul_k |= ek
        out["gunler"][g] = {"kullan": gp["plan"]["kullan"], "izin_sinif": gp["plan"]["izin_sinif"], "izin": gp["izin"],
                            "parca": [int((gp["sinif"] == c).sum()) for c in range(3)], "C_yonetici": xc, "C_kuresel": xk,
                            "katalog_yonetici": len(ey), "katalog_kuresel": len(ek),
                            "hedef_yonetici": gp["plan"]["bulunan"], "hedef_kuresel": gp["plan"]["kuresel_bulunan"]}
    p1 = float(poisson.sf(X - 1, lam))
    kazanc, kayip = len(bul_y) - len(bul_k), len(bul_k - bul_y)
    out.update({"Y1": {"C_asim": int(X), "beklenen": lam, "p": p1, "tuttu": p1 >= 0.01},
                "Y2": {"yonetici": len(bul_y), "kuresel": len(bul_k), "kazanc": kazanc, "tuttu": kazanc >= 3},
                "Y3": {"kayip": kayip, "tuttu": kayip <= 1}})
    os.makedirs(os.path.join(KOK, "data", "yonetici"), exist_ok=True)
    json.dump(out, open(os.path.join(KOK, "data", "yonetici", "ozet_56.json"), "w", encoding="utf-8"),
              ensure_ascii=False, indent=1, default=float)
    return out


if __name__ == "__main__":
    if sys.argv[1] == "gelistirme":
        print(json.dumps(gelistirme(), ensure_ascii=False, indent=1))
    else:
        print(json.dumps(kapi(), ensure_ascii=False, indent=1, default=float))
