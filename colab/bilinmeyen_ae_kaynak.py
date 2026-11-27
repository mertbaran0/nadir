# Bu dosya colab/bilinmeyen_ae.ipynb defterinin kaynağıdır (araclar/defter_uret.py ile deftere çevrilir).
# 30. dal Aşama 2 — bilinmeyen dedektörü ("doğal katil hücre"; beyin fırtınası 10). Tasarım:
# docs/superpowers/specs/2026-11-12-bilinmeyen-dedektoru-design.md. Hücreler "# %%" ile ayrılır.

# %% [markdown]
# # Bilinmeyen dedektörü — evrişimli otokodlayıcı (30. dal, Aşama 2)
#
# Bu defter "normal"i YALNIZ sıfır dünyaların (A rolü) pencerelerinden öğrenir ve her pencere için üç "tuhaflık" puanı üretir:
# küresel yeniden inşa hatası, **en tuhaf yerel bölge** (kalıntı ısı haritası) ve gizil uzaydaki uzaklık. Eşik seçimi, kalibrasyon
# ve kararlar BİLGİSAYARDA yapılır (`gercek/bilinmeyen_ae_analiz.py`); bu defter yalnız puan üretir.
#
# **Yapmanız gerekenler:** Çalışma zamanı → Çalışma zamanı türünü değiştir → **T4 GPU**. `pencere_57644.npz` ve
# `pencere_57645.npz` dosyalarını Google Drive'ınızda `Makale/` klasörüne koyun (büyük oldukları için yükleme yerine Drive
# daha hızlıdır). Sonra Çalışma zamanı → Tümünü çalıştır. En sonda `puanlar_ae_57644.npz` ve `puanlar_ae_57645.npz` Drive'daki
# aynı klasöre yazılır; onları proje klasöründe `data/gercek/pencere/` içine koyun.

# %%
import os, time, json
import numpy as np
import torch
import torch.nn as nn

TOHUM = 30
torch.manual_seed(TOHUM); np.random.seed(TOHUM)
cihaz = "cuda" if torch.cuda.is_available() else "cpu"
print("cihaz:", cihaz, "| torch", torch.__version__)
try:
    from google.colab import drive
    drive.mount("/content/drive")
    KLASOR = "/content/drive/MyDrive/Makale"
except ImportError:                 # Colab dışında: dosyalar bu klasörde olmalı
    KLASOR = "."
print("klasör:", KLASOR, os.listdir(KLASOR) if os.path.isdir(KLASOR) else "YOK")

# %% [markdown]
# ## Model: küçük evrişimli otokodlayıcı (mimari önceden sabit; ayar yapılmaz)

# %%
GIZIL = 64
class OtoKod(nn.Module):
    def __init__(self):
        super().__init__()
        def k(i, o): return nn.Sequential(nn.Conv2d(i, o, 3, 2, 1), nn.BatchNorm2d(o), nn.GELU())
        def a(i, o): return nn.Sequential(nn.ConvTranspose2d(i, o, 4, 2, 1), nn.BatchNorm2d(o), nn.GELU())
        self.kod = nn.Sequential(k(3, 32), k(32, 64), k(64, 128), nn.Flatten(), nn.Linear(128 * 8 * 8, GIZIL))
        self.ac = nn.Sequential(nn.Linear(GIZIL, 128 * 8 * 8), nn.Unflatten(1, (128, 8, 8)), a(128, 64), a(64, 32),
                                nn.ConvTranspose2d(32, 3, 4, 2, 1))
    def forward(self, x):
        h = self.kod(x)
        return self.ac(h), h

def topla(model, X, yigin=512):
    model.eval(); Y, H = [], []
    with torch.no_grad():
        for i in range(0, len(X), yigin):
            x = torch.from_numpy(X[i:i + yigin]).to(cihaz)
            y, h = model(x); Y.append(y.cpu().numpy()); H.append(h.cpu().numpy())
    return np.concatenate(Y), np.concatenate(H)

def egit(XA, tur=40, yigin=128, oran=1e-3):
    rng = np.random.default_rng(TOHUM)
    i = rng.permutation(len(XA)); d = i[: len(i) // 10]; e = i[len(i) // 10:]
    model = OtoKod().to(cihaz); opt = torch.optim.AdamW(model.parameters(), oran, weight_decay=1e-4)
    en_iyi, durum, sabir = 1e9, None, 0
    for t in range(tur):
        model.train()
        for j in range(0, len(e), yigin):
            x = torch.from_numpy(XA[e[rng.permutation(len(e))[:yigin]]]).to(cihaz)
            y, _ = model(x); kayip = ((y - x) ** 2).mean()
            opt.zero_grad(); kayip.backward(); opt.step()
        Yd, _ = topla(model, XA[d]); v = float(((Yd - XA[d]) ** 2).mean())
        if v < en_iyi - 1e-4: en_iyi, durum, sabir = v, {k: w.clone() for k, w in model.state_dict().items()}, 0
        else: sabir += 1
        print(f"tur {t + 1}: doğrulama MSE {v:.4f}")
        if sabir >= 5: break
    model.load_state_dict(durum)
    return model

# %% [markdown]
# ## Puanlar: küresel hata, yerel kalıntı (4 × 4, Aşama 1 Revizyon 1 ile aynı tanım), gizil Mahalanobis

# %%
PENCERE = 4
def puanla(model, X, sd, mu_h, Sinv):
    Y, H = topla(model, X)
    R = X - Y
    e = (R ** 2).mean(axis=(1, 2, 3))
    Z = R / sd
    S = np.pad(Z.cumsum(-1).cumsum(-2), ((0, 0), (0, 0), (1, 0), (1, 0)))
    p = PENCERE
    kutu = S[..., p:, p:] - S[..., :-p, p:] - S[..., p:, :-p] + S[..., :-p, :-p]
    l = kutu.reshape(len(X), -1).max(axis=1) / p
    D = H - mu_h
    d = np.sqrt(np.maximum(np.einsum("nd,de,ne->n", D, Sinv, D), 0))
    return e, l, d, R

for gun in ("57644", "57645"):
    t0 = time.time()
    V = np.load(f"{KLASOR}/pencere_{gun}.npz", allow_pickle=False)
    X = np.clip(np.nan_to_num(V["X"].astype(np.float32)), -20, 20); rol = V["rol"]
    A = np.flatnonzero(rol == "A")
    print(gun, "pencere:", X.shape, "| A:", len(A))
    model = egit(X[A])
    YA, HA = topla(model, X[A])
    sd = np.maximum((X[A] - YA).std(axis=0), 1e-6)
    mu_h = HA.mean(0); Sinv = np.linalg.inv(np.cov(HA.T) + 1e-6 * np.eye(GIZIL))
    e, l, d, R = puanla(model, X, sd, mu_h, Sinv)
    ornek = {r: int(np.flatnonzero(rol == r)[0]) for r in np.unique(rol) if r.startswith("n3_") and r.endswith("_ekli")}
    np.savez_compressed(f"{KLASOR}/puanlar_ae_{gun}.npz", e=e, l=l, d=d, rol=rol,
                        ornek_rol=np.array(list(ornek)), ornek_kalinti=np.stack([R[i] for i in ornek.values()]).astype(np.float16))
    print(gun, "bitti", round(time.time() - t0), "s")

# %% [markdown]
# Bitti. `puanlar_ae_57644.npz` ve `puanlar_ae_57645.npz` dosyalarını Drive'daki `Makale/` klasöründen indirip proje
# klasöründe `data/gercek/pencere/` içine koyun; sonra bilgisayarda analiz çalıştırılır.
