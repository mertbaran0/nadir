"""43. dal ön kayıtlı koşularını (P1–P3, P6) Colab'da çok çekirdekle koşturmak için hazırlık: (1) proje kodunu zip'ler
(cekirdek, moduller, sentetik, gercek; yalnız .py), (2) P6 girdisini (12 Lovell sınama dosyasının; 0–3 dal 43, 4–11 dal 43b kör sınaması; lovell_kalinti kalıntısı,
DM 0–100 adım 10) npz'ye yazar. Colab hücresi: colab/periyodiklik_tek_hucre.py. Bağlı: gercek.periyodiklik.
Kullanım: python araclar/colab_p43_hazirla.py [kod|girdi|hepsi]   Çıktı: data/periyodiklik/colab/
"""
import os
import sys
import zipfile

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np  # noqa: E402

KOK = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CIKTI = os.path.join(KOK, "data", "periyodiklik", "colab")


def kod(cikti: str | None = None) -> str:
    """Kod paketi (başka dallar da kullanır: 44. dal için data/fikir/colab)."""
    cikti = cikti or CIKTI
    os.makedirs(cikti, exist_ok=True)
    yol = os.path.join(cikti, "nadir_kod.zip")
    with zipfile.ZipFile(yol, "w", zipfile.ZIP_DEFLATED) as z:
        for paket in ("cekirdek", "moduller", "sentetik", "gercek"):
            for kok, _, dosyalar in os.walk(os.path.join(KOK, paket)):
                for d in dosyalar:
                    if d.endswith(".py"):
                        tam = os.path.join(kok, d)
                        z.write(tam, os.path.relpath(tam, KOK))
    return yol


def girdi() -> str:
    from gercek.kalinti_muayene import lovell_kalinti
    from gercek.lovell_deney import bolustur, dosyalar
    from gercek.periyodiklik import P6_DM
    from moduller.rf.arama import dedisperse
    _, sin = bolustur(dosyalar())
    out = {"dm": P6_DM}
    adlar = []
    for i, e in enumerate(sin[:12]):            # 0–3: 43 (betimleyici), 4–11: 43b kör P6b
        t, m, geo = lovell_kalinti(e["tam"])
        out[f"D{i}"] = np.stack([dedisperse(t, float(dm), geo) for dm in P6_DM])
        out["tsamp"] = geo.tsamp_s
        adlar.append(e["ad"])
        print(i, e["ad"], out[f"D{i}"].shape, flush=True)
    out["adlar"] = np.array(adlar)
    os.makedirs(CIKTI, exist_ok=True)
    yol = os.path.join(CIKTI, "p6_girdi.npz")
    np.savez(yol, **out)
    return yol


if __name__ == "__main__":
    ne = sys.argv[1] if len(sys.argv) > 1 else "hepsi"
    if ne in ("kod", "hepsi"):
        print(kod())
    if ne == "kod44":
        print(kod(os.path.join(KOK, "data", "fikir", "colab")))
    if ne in ("girdi", "hepsi"):
        print(girdi())
