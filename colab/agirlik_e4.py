# NADIR - 67. dal (hakem raporu E4): CNN agirliklarini yayimlanabilir hale getirir.
# Bu dosyanin TAMAMINI tek bir Colab hucresine yapistirip calistirin. Calisma zamani: GPU (T4) ya da CPU (yalniz puanlama).
# Drive'da Makale/ klasorunde olmali (40. dalda oraya yazildi): ag_arecibo_57644.pt, ag_arecibo_57645.pt, ag_lovell_B.pt;
# ayrica resimler.npz ve meta.npz (Arecibo, 18. dal). Egitim YOK; yalniz:
#  1) .pt dosyalari weights_only=True ile acilir, agirliklar pickle'siz .npz'ye yazilir (agirlik_<ad>.npz), SHA-256 listesi;
#  2) Arecibo adaylari bu donmus agirliklarla gun bazinda capraz puanlanir (her gunu OTEKI gunun modeli puanlar; 18. dal
#     protokolu) -> puanlar_e4.npz. Katalog karsilastirmasi bilgisayarda (gercek/agirlik_e4.py).
# Sonuc dosyalari: Makale/agirlik_*.npz, Makale/agirlik_sha256.txt, Makale/puanlar_e4.npz.

import os, json, hashlib
import numpy as np
import torch
import torch.nn as nn

cihaz = "cuda" if torch.cuda.is_available() else "cpu"
print("cihaz:", cihaz, "| torch", torch.__version__)
from google.colab import drive
drive.mount("/content/drive")
K = "/content/drive/MyDrive/Makale"
print("klasor:", sorted(os.listdir(K)))


class Ag(nn.Module):
    """18. dalin sabit mimarisi: 3 evrisim blogu (16-32-64), kuresel ortalama havuz, 64 noron, dropout 0.3, 2 sinif."""
    def __init__(self, kanal):
        super().__init__()
        def blok(i, o):
            return nn.Sequential(nn.Conv2d(i, o, 3, padding=1), nn.BatchNorm2d(o), nn.ReLU(), nn.MaxPool2d(2))
        self.oz = nn.Sequential(blok(kanal, 16), blok(16, 32), blok(32, 64), nn.AdaptiveAvgPool2d(1), nn.Flatten())
        self.bas = nn.Sequential(nn.Linear(64, 64), nn.ReLU(), nn.Dropout(0.3), nn.Linear(64, 2))

    def forward(self, x):
        return self.bas(self.oz(x))


def logit_hesapla(model, x, yigin=512):
    model.eval(); out = []
    with torch.no_grad():
        for i in range(0, len(x), yigin):
            out.append(model(torch.from_numpy(x[i:i + yigin]).to(cihaz)).float().cpu().numpy())
    return np.concatenate(out) if out else np.zeros((0, 2), np.float32)


def puanla(model, T, x):
    z = logit_hesapla(model, x) / T
    z = z - z.max(1, keepdims=True)
    p = np.exp(z) / np.exp(z).sum(1, keepdims=True)
    return p[:, 1]


# ---------------------------------------------------------------- 1) .pt -> .npz (pickle'siz) + SHA-256
sha = []
modeller = {}
for ad in ("arecibo_57644", "arecibo_57645", "lovell_B"):
    yol = f"{K}/ag_{ad}.pt"
    if not os.path.isfile(yol):
        print("YOK:", yol); continue
    d = torch.load(yol, map_location="cpu", weights_only=True)
    dizi = {k.replace(".", "__"): v.cpu().numpy() for k, v in d["durum"].items()}
    hedef = f"{K}/agirlik_{ad}.npz"
    np.savez(hedef, T=np.float64(d["T"]), torch=torch.__version__, **dizi)
    sha.append(f"{hashlib.sha256(open(hedef, 'rb').read()).hexdigest()}  agirlik_{ad}.npz")
    sha.append(f"{hashlib.sha256(open(yol, 'rb').read()).hexdigest()}  ag_{ad}.pt")
    m = Ag(2).to(cihaz); m.load_state_dict(d["durum"]); modeller[ad] = (m, float(d["T"]))
    print(f"{ad}: {len(dizi)} tensor, T = {float(d['T']):.4f}")
open(f"{K}/agirlik_sha256.txt", "w").write("\n".join(sha) + "\n")
print("\n".join(sha))

# ---------------------------------------------------------------- 2) Arecibo capraz puanlama (donmus agirliklar)
R = np.load(f"{K}/resimler.npz", allow_pickle=False)
X = np.clip(np.nan_to_num(R["X"].astype(np.float32)), -50, 50)
gun, kaynak = R["gun"], R["kaynak"]
tam = np.full(len(X), np.nan)
for g in sorted(set(gun.tolist())):
    oteki = [h for h in set(gun.tolist()) if h != g][0]
    idx = np.flatnonzero((gun == g) & (kaynak != "ekleme"))
    m, T = modeller[f"arecibo_{oteki}"]
    tam[idx] = puanla(m, T, X[idx])
    print(f"gun {g}: {len(idx)} aday, model arecibo_{oteki}")
np.savez_compressed(f"{K}/puanlar_e4.npz", tam=tam, torch=torch.__version__, cihaz=cihaz)
print("BITTI: Makale/puanlar_e4.npz, Makale/agirlik_*.npz, Makale/agirlik_sha256.txt")
