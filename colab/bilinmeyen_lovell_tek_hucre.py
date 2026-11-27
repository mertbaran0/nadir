# NADIR - bilinmeyen dedektoru, Lovell (33. dal; iki kademe). Bu dosyanin TAMAMINI tek bir Colab hucresine yapistirip calistirin.
# Once: Calisma zamani -> Calisma zamani turunu degistir -> T4 GPU. Drive'da Makale/ ya da Makale/lovell_pencere/ icinde pencere_lovell.npz olmali.
# Sonunda puanlar_lovell.npz ayni klasore yazilir.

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

for gun in ("lovell",):
    t0 = time.time()
    yol = f"{KLASOR}/pencere_{gun}.npz"
    if not os.path.isfile(yol):                 # GPU disa aktarimi Makale/lovell_pencere/ icine yazar
        yol = f"{KLASOR}/lovell_pencere/pencere_{gun}.npz"
    V = np.load(yol, allow_pickle=False)
    rol = V["rol"]; A = np.flatnonzero(rol == "A")
    cikti = {"rol": rol}
    for ad in ("X", "Y"):                       # iki kademe, iki ayrı model (aynı mimari, aynı tohum)
        torch.manual_seed(TOHUM); np.random.seed(TOHUM)
        X = np.clip(np.nan_to_num(V[ad].astype(np.float32)), -20, 20)
        print(gun, ad, "pencere:", X.shape, "| A:", len(A))
        model = egit(X[A])
        YA, HA = topla(model, X[A])
        sd = np.maximum((X[A] - YA).std(axis=0), 1e-6)
        mu_h = HA.mean(0); Sinv = np.linalg.inv(np.cov(HA.T) + 1e-6 * np.eye(GIZIL))
        e, l, d, _ = puanla(model, X, sd, mu_h, Sinv)
        cikti.update({"e" + ad: e, "l" + ad: l, "d" + ad: d})
        del X
    np.savez_compressed(f"{KLASOR}/puanlar_{gun}.npz", **cikti)
    print(gun, "bitti", round(time.time() - t0), "s")
