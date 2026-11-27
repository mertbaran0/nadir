# Bu dosya colab/derin_ag.ipynb defterinin kaynağıdır (araclar/defter_uret.py ile deftere çevrilir).
# 18. dal — ön kayıt: docs/superpowers/specs/2026-11-11-derin-ag-design.md
# Hücreler "# %%" ile ayrılır; "# %% [markdown]" hücreleri açıklamadır.

# %% [markdown]
# # Derin öğrenme: aday resimlerinden öğrenen evrişimli ağ (18. dal)
#
# Bu defter, bilgisayarda hazırlanan aday resimleriyle (`resimler.npz`, `meta.npz`) bir evrişimli ağ eğitir ve her
# aday için bir "darbe olma" puanı üretir. Eşik seçimi, katalogla karşılaştırma ve kararlar BİLGİSAYARDA yapılır
# (`gercek/derin_ag_analiz.py`); bu defter katalogu hiç görmez.
#
# **Yapmanız gerekenler:** Çalışma zamanı → Çalışma zamanı türünü değiştir → **T4 GPU**. Sonra hücreleri sırayla
# çalıştırın (Çalışma zamanı → Tümünü çalıştır). İki dosyayı yükleme hücresi isteyecek. En sonda `puanlar.npz`
# inecek; onu proje klasöründe `data/gercek/derin_ag/` içine koyun.

# %%
import io, json, time
import numpy as np
import torch
import torch.nn as nn

TOHUM = 18
torch.manual_seed(TOHUM); np.random.seed(TOHUM)
cihaz = "cuda" if torch.cuda.is_available() else "cpu"
print("cihaz:", cihaz, "| torch", torch.__version__)

# %%
try:
    from google.colab import files
    yuklenen = files.upload()          # resimler.npz ve meta.npz dosyalarını seçin
except ImportError:                    # Colab dışında: dosyalar bu klasörde olmalı
    yuklenen = None
R = np.load("resimler.npz", allow_pickle=False)
M = np.load("meta.npz", allow_pickle=False)
X = R["X"].astype(np.float32)
gun, kaynak, yon, sinif = R["gun"], R["kaynak"], R["yon"], R["sinif"].astype(np.int64)
maskeli = M["maskeli"].astype(bool)
assert len(maskeli) == len(X), "meta.npz ile resimler.npz uyuşmuyor"
X = np.clip(np.nan_to_num(X), -50, 50)
print("resim:", X.shape, "| günler:", sorted(set(gun.tolist())))

A = {f"d{k}" for k in range(1, 9)}

# %%
class Ag(nn.Module):
    """Ön kayıttaki sabit mimari: 3 evrişim bloğu (16–32–64), küresel ortalama havuz, 64 nöron, dropout 0.3, 2 sınıf."""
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


def sicaklik(logit, y):
    """Doğrulama kümesinde NLL'yi en aza indiren sıcaklık (ızgara)."""
    en, iyi = np.inf, 1.0
    for T in np.exp(np.linspace(np.log(0.05), np.log(20), 200)):
        z = logit / T; z = z - z.max(1, keepdims=True)
        p = np.exp(z) / np.exp(z).sum(1, keepdims=True)
        nll = -np.mean(np.log(np.clip(p[np.arange(len(y)), y], 1e-12, None)))
        if nll < en:
            en, iyi = nll, T
    return float(iyi)


def egit(egitim_gunu, kanallar):
    sec = (gun == egitim_gunu) & (((kaynak == "ekleme")) | ((kaynak == "dunya_aday") & np.isin(yon, list(A)) & ~maskeli))
    idx = np.flatnonzero(sec)
    rng = np.random.default_rng(TOHUM)
    rng.shuffle(idx)
    ndog = int(0.2 * len(idx))
    dog, tr = idx[:ndog], idx[ndog:]
    xtr, ytr = X[tr][:, kanallar], sinif[tr]
    xdg, ydg = X[dog][:, kanallar], sinif[dog]
    agirlik = torch.tensor([len(ytr) / (2 * max((ytr == 0).sum(), 1)), len(ytr) / (2 * max((ytr == 1).sum(), 1))],
                           dtype=torch.float32, device=cihaz)
    model = Ag(len(kanallar)).to(cihaz)
    opt = torch.optim.Adam(model.parameters(), lr=1e-3)
    kayip = nn.CrossEntropyLoss(weight=agirlik)
    en_iyi, durum = np.inf, None
    for tur in range(15):
        model.train()
        sira = np.random.default_rng(TOHUM + tur).permutation(len(tr))
        for i in range(0, len(sira), 128):
            b = sira[i:i + 128]
            xb = torch.from_numpy(xtr[b]).to(cihaz); yb = torch.from_numpy(ytr[b]).to(cihaz)
            opt.zero_grad(); l = kayip(model(xb), yb); l.backward(); opt.step()
        ld = logit_hesapla(model, xdg)
        dl = float(nn.functional.cross_entropy(torch.from_numpy(ld), torch.from_numpy(ydg), weight=agirlik.cpu()))
        if dl < en_iyi:
            en_iyi, durum = dl, {k: v.detach().clone() for k, v in model.state_dict().items()}
        print(f"  gün {egitim_gunu} kanallar {kanallar} tur {tur + 1}: doğrulama kaybı {dl:.4f}")
    model.load_state_dict(durum)
    T = sicaklik(logit_hesapla(model, xdg), ydg)
    return model, T, {"n_egitim": int(len(tr)), "n_olumlu": int(ytr.sum()), "dogrulama_kaybi": en_iyi, "sicaklik": T}


def puanla(model, T, idx, kanallar):
    z = logit_hesapla(model, X[idx][:, kanallar]) / T
    z = z - z.max(1, keepdims=True)
    p = np.exp(z) / np.exp(z).sum(1, keepdims=True)
    return p[:, 1]

# %%
gunler = sorted(set(gun.tolist()))
puan = {"tam": np.full(len(X), np.nan), "ft": np.full(len(X), np.nan)}
bilgi = {}
t0 = time.time()
for sinanan in gunler:
    egitim_gunu = [g for g in gunler if g != sinanan][0]
    idx = np.flatnonzero((gun == sinanan) & (kaynak != "ekleme"))
    for ad, kanallar in (("tam", [0, 1]), ("ft", [0])):
        model, T, b = egit(egitim_gunu, kanallar)
        puan[ad][idx] = puanla(model, T, idx, kanallar)
        bilgi[f"{sinanan}_{ad}"] = b
print("bitti, süre %.1f dk" % ((time.time() - t0) / 60))
print(json.dumps(bilgi, indent=1))

# %%
np.savez_compressed("puanlar.npz", tam=puan["tam"], ft=puan["ft"], bilgi=json.dumps(bilgi), torch=torch.__version__,
                    cihaz=cihaz, tohum=TOHUM)
try:
    files.download("puanlar.npz")
except Exception:
    print("puanlar.npz bu klasöre yazıldı")
