# Bu dosya colab/hizli_dogrulama.ipynb defterinin kaynağıdır (araclar/defter_uret.py ile deftere çevrilir).
# GPU'lu tek darbe araması (moduller/rf/hizli.py, xp="torch") — donmuş hattın aday_ara'sıyla eşdeğerlik ve hız ölçümü.

# %% [markdown]
# # GPU arama doğrulaması
#
# Bu defter, projenin tek darbe aramasının GPU sürümünün işlemci sürümüyle **aynı adayları** verdiğini sınar ve hızını ölçer.
# Gerçek veri gerekmez; Lovell ve Arecibo boyutlarında sentetik veri kullanılır.
#
# **Yapmanız gerekenler:** Çalışma zamanı → Çalışma zamanı türünü değiştir → **T4 GPU**. `kod_paketi.zip` dosyasını Google
# Drive'ınızda `Makale/` klasörüne koyun. Sonra Çalışma zamanı → Tümünü çalıştır. En sondaki tabloyu bana yapıştırın.

# %%
import os, sys, time, zipfile
try:
    from google.colab import drive
    drive.mount("/content/drive")
    paket = "/content/drive/MyDrive/Makale/kod_paketi.zip"
except ImportError:
    paket = "kod_paketi.zip"
with zipfile.ZipFile(paket) as z:
    z.extractall("/content/kod")
sys.path.insert(0, "/content/kod")
import numpy as np, torch
print("cihaz:", "cuda" if torch.cuda.is_available() else "cpu", "|", torch.cuda.get_device_name(0) if torch.cuda.is_available() else "")

# %%
from moduller.rf.modul import RFGeometri
from moduller.rf.arama import aday_ara
from moduller.rf.hizli import aday_ara_hizli
from gercek.tarama import dm_listesi
from sentetik.fizik import dm_gecikme_s

def veri(n_k, ts, fch1, foff, n, tohum):
    geo = RFGeometri(ts, fch1 + foff * np.arange(n_k))
    rng = np.random.default_rng(tohum)
    x = rng.normal(size=(n_k, n))
    gec = dm_gecikme_s(565.0, geo.f, geo.f[0])
    for c in range(int(0.85 * n_k)):
        b = int(n // 4 + gec[c] / ts)
        if b + 4 < n: x[c, b:b + 4] += 2.0 * np.sqrt(64 / n_k)
    m = np.ones(n_k, bool); m[int(0.85 * n_k):] = False
    return x, geo, m

sonuc = []
for ad, (n_k, ts, fch1, foff, n) in {"Arecibo (64 kanal)": (64, 6.5536e-4, 1774.53125, -12.5, 14000),
                                     "Lovell (672 kanal)": (672, 7.68e-4, 1732.0, -0.5, 11250)}.items():
    for tohum in (0, 1):
        x, geo, m = veri(n_k, ts, fch1, foff, n, tohum)
        dms = dm_listesi(geo, m, (450.0, 650.0))
        t = time.time(); a = aday_ara(x, geo, dms, esik=6.0, kanal_maske=m); t_cpu = time.time() - t
        aday_ara_hizli(x[:, :2000], geo, dms[:5], esik=6.0, kanal_maske=m, xp="torch")      # ısınma
        if torch.cuda.is_available(): torch.cuda.synchronize()
        t = time.time(); b = aday_ara_hizli(x, geo, dms, esik=6.0, kanal_maske=m, xp="torch"); t_gpu = time.time() - t
        ayni = len(a) == len(b) and all((p.t0_ornek, p.w_ornek, p.dm) == (q.t0_ornek, q.w_ornek, q.dm)
                                        and abs(p.snr - q.snr) < 1e-9 for p, q in zip(a, b))
        sonuc.append((ad, tohum, len(dms), len(a), ayni, round(t_cpu, 2), round(t_gpu, 2), round(t_cpu / max(t_gpu, 1e-9), 1)))

print(f"{'veri':20s} {'tohum':>5s} {'DM':>4s} {'aday':>5s} {'aynı mı':>8s} {'CPU s':>7s} {'GPU s':>7s} {'hız':>6s}")
for r in sonuc:
    print(f"{r[0]:20s} {r[1]:5d} {r[2]:4d} {r[3]:5d} {str(r[4]):>8s} {r[5]:7.2f} {r[6]:7.2f} {r[7]:5.1f}x")
