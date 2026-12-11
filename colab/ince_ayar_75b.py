# NADIR - 75b: dondurulmus Arecibo aginin motorun kendi temizledigi Lovell resimleriyle ince ayari
# (on kayit docs/superpowers/specs/2026-12-10-kor-motor-75b-onkayit.md).
# Bu dosyanin TAMAMINI tek bir Colab hucresine yapistirip calistirin. Calisma zamani: GPU (T4 yeter).
# Drive'da Makale/ klasorunde olmali: egitim75b.npz (bilgisayarda data/kor75b/), ag_arecibo_57644.pt, ag_arecibo_57645.pt
# (40. daldan, zaten orada). Sonuc: Makale/agirlik_lovell75_57644.npz, agirlik_lovell75_57645.npz, ince_ayar75b.json.
# Tarif (on kayit): iki gun modelinin agirliklarindan baslanir; Adam 1e-4; en cok 30 tur; sinif agirlikli capraz entropi;
# d31-d32 dogrulama kaybinda 5 tur sabirla erken durma; dogrulamada sicaklik; tohum 75. Hiperparametre taramasi YOK.

import os, json, time, hashlib
import numpy as np
import torch
import torch.nn as nn

TOHUM = 75
torch.manual_seed(TOHUM); np.random.seed(TOHUM)
cihaz = "cuda" if torch.cuda.is_available() else "cpu"
print("cihaz:", cihaz, "| torch", torch.__version__)
YEREL = "google.colab" not in __import__("sys").modules and not os.environ.get("COLAB_RELEASE_TAG")  # bilgisayarda: girdi data/kor75b + data/model, cikti data/model
if YEREL:
    K, KM = "data/kor75b", "data/model"
else:
    from google.colab import drive
    drive.mount("/content/drive")
    K = KM = "/content/drive/MyDrive/Makale"


class Ag(nn.Module):
    """18. dalin sabit mimarisi (40. dal ile ayni)."""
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
    en, iyi = np.inf, 1.0
    for T in np.exp(np.linspace(np.log(0.05), np.log(20), 200)):
        z = logit / T; z = z - z.max(1, keepdims=True)
        p = np.exp(z) / np.exp(z).sum(1, keepdims=True)
        nll = -np.mean(np.log(np.clip(p[np.arange(len(y)), y], 1e-12, None)))
        if nll < en:
            en, iyi = nll, T
    return float(iyi)


def olasilik(logit, T):
    z = logit / T; z = z - z.max(1, keepdims=True)
    p = np.exp(z) / np.exp(z).sum(1, keepdims=True)
    return p[:, 1]


def auc(p, y):
    """Mann-Whitney AUC (esitlikler yarim)."""
    pos, neg = p[y == 1], p[y == 0]
    if len(pos) == 0 or len(neg) == 0:
        return float("nan")
    s = sum(float(np.sum(a > neg) + 0.5 * np.sum(a == neg)) for a in pos)
    return s / (len(pos) * len(neg))


V = np.load(f"{K}/egitim75b.npz", allow_pickle=False)
X = np.clip(np.nan_to_num(V["X"].astype(np.float32)), -50, 50)
y = V["sinif"].astype(np.int64)
rol = V["rol"]
tr, dg = np.flatnonzero(rol == "egitim"), np.flatnonzero(rol == "dogrulama")
print("egitim", len(tr), "(olumlu", int(y[tr].sum()), ") dogrulama", len(dg), "(olumlu", int(y[dg].sum()), ")")
xtr, ytr, xdg, ydg = X[tr], y[tr], X[dg], y[dg]
agirlik = torch.tensor([len(ytr) / (2 * max((ytr == 0).sum(), 1)), len(ytr) / (2 * max((ytr == 1).sum(), 1))],
                       dtype=torch.float32, device=cihaz)
t0 = time.time()
rapor = {"yer": "yerel CPU" if YEREL else "Colab", "torch": torch.__version__, "tohum": TOHUM, "n_egitim": int(len(tr)), "n_dogrulama": int(len(dg)),
         "olumlu_egitim": int(ytr.sum()), "olumlu_dogrulama": int(ydg.sum()), "model": {}}
for g in ("57644", "57645"):
    model = Ag(2).to(cihaz)
    if YEREL:  # ayni agirliklarin ag_numpy kopyasi (agirlik_sha256.txt'de kayitli)
        z = np.load(f"{KM}/agirlik_arecibo_{g}.npz", allow_pickle=False)
        d = {"T": float(z["T"]), "durum": {k.replace("__", "."): torch.from_numpy(np.array(z[k]))
                                          for k in z.files if k not in ("T", "torch")}}
    else:
        d = torch.load(f"{K}/ag_arecibo_{g}.pt", map_location=cihaz, weights_only=True)
    model.load_state_dict(d["durum"])
    once = auc(olasilik(logit_hesapla(model, xdg), float(d["T"])), ydg)
    opt = torch.optim.Adam(model.parameters(), lr=1e-4)
    kayip = nn.CrossEntropyLoss(weight=agirlik)
    en_iyi, durum, sabir, tur_son = np.inf, None, 0, 0
    for tur in range(30):
        model.train()
        sira = np.random.default_rng(TOHUM + tur).permutation(len(xtr))
        for i in range(0, len(sira), 128):
            b = sira[i:i + 128]
            xb = torch.from_numpy(xtr[b]).to(cihaz); yb = torch.from_numpy(ytr[b]).to(cihaz)
            opt.zero_grad(); l = kayip(model(xb), yb); l.backward(); opt.step()
        ld = logit_hesapla(model, xdg)
        dl = float(nn.functional.cross_entropy(torch.from_numpy(ld), torch.from_numpy(ydg), weight=agirlik.cpu()))
        tur_son = tur + 1
        if dl < en_iyi:
            en_iyi, durum, sabir = dl, {k: v.detach().clone() for k, v in model.state_dict().items()}, 0
        else:
            sabir += 1
            if sabir >= 5:
                break
    model.load_state_dict(durum)
    ld = logit_hesapla(model, xdg)
    T = sicaklik(ld, ydg)
    sonra = auc(olasilik(ld, T), ydg)
    W = {k.replace(".", "__"): v.detach().cpu().numpy() for k, v in model.state_dict().items()}
    W["T"] = np.array(T)
    yol = f"{KM}/agirlik_lovell75_{g}.npz"
    np.savez(yol, **W)
    sha = hashlib.sha256(open(yol, "rb").read()).hexdigest()
    rapor["model"][g] = {"tur": tur_son, "dogrulama_kaybi": en_iyi, "T": T, "auc_once": once, "auc_sonra": sonra,
                         "sha256": sha}
    print(f"  {g}: {tur_son} tur, dogrulama kaybi {en_iyi:.4f}, T {T:.3f}, AUC once {once:.3f} sonra {sonra:.3f}")
json.dump(rapor, open(f"{KM}/ince_ayar75b.json", "w"), indent=1)
print("BITTI", round((time.time() - t0) / 60, 1), "dk -> Makale/agirlik_lovell75_*.npz, ince_ayar75b.json")
