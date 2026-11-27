# NADIR - 40. dal: ogrenen goruntu aginin Lovell'e tasinmasi (on kayit docs/superpowers/specs/2026-11-19-ag-lovell-design.md).
# Bu dosyanin TAMAMINI tek bir Colab hucresine yapistirip calistirin. Calisma zamani: GPU (T4 yeter).
# Drive'da Makale/ klasorunde olmali: resimler.npz ve meta.npz (Arecibo, 18. dal; bilgisayarda data/gercek/derin_ag/),
# resimler_lovell.npz (bilgisayarda data/lovell/ag/). Sonuc: Makale/puanlar_lovell_ag.npz (+ ag_arecibo_*.pt agirliklari).
# (A) 18. dalin TARIFIYLE Arecibo'da iki gun modeli (tohum 18) -> agirliklar donar -> Lovell'de olasilik ortalamasi.
# (B) ayni tarifle Lovell egitim dunyalari (d1-d4 adaylari + eklemeler) uzerinde yeniden egitim.

import os, json, time
import numpy as np
import torch
import torch.nn as nn

TOHUM = 18
SADECE_PUAN = True   # 41. dal (S2): eğitim yok; kayıtlı ag_arecibo_*.pt ağırlıklarıyla yalnız Lovell puanlanır (pB üretilmez)
torch.manual_seed(TOHUM); np.random.seed(TOHUM)
cihaz = "cuda" if torch.cuda.is_available() else "cpu"
print("cihaz:", cihaz, "| torch", torch.__version__)
from google.colab import drive
drive.mount("/content/drive")
K = "/content/drive/MyDrive/Makale"
print("klasor:", os.listdir(K))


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


def sicaklik(logit, y):
    en, iyi = np.inf, 1.0
    for T in np.exp(np.linspace(np.log(0.05), np.log(20), 200)):
        z = logit / T; z = z - z.max(1, keepdims=True)
        p = np.exp(z) / np.exp(z).sum(1, keepdims=True)
        nll = -np.mean(np.log(np.clip(p[np.arange(len(y)), y], 1e-12, None)))
        if nll < en:
            en, iyi = nll, T
    return float(iyi)


def egit(X, sinif, idx, ad):
    """18. dalin egit() tarifi: %20 dogrulama, sinif agirlikli capraz entropi, Adam 1e-3, 15 tur, en iyi dogrulama, sicaklik."""
    idx = np.array(idx)
    rng = np.random.default_rng(TOHUM)
    rng.shuffle(idx)
    ndog = int(0.2 * len(idx))
    dog, tr = idx[:ndog], idx[ndog:]
    xtr, ytr, xdg, ydg = X[tr], sinif[tr], X[dog], sinif[dog]
    agirlik = torch.tensor([len(ytr) / (2 * max((ytr == 0).sum(), 1)), len(ytr) / (2 * max((ytr == 1).sum(), 1))],
                           dtype=torch.float32, device=cihaz)
    model = Ag(2).to(cihaz)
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
    model.load_state_dict(durum)
    T = sicaklik(logit_hesapla(model, xdg), ydg)
    print(f"  {ad}: egitim {len(tr)} (olumlu {int(ytr.sum())}), dogrulama kaybi {en_iyi:.4f}, sicaklik {T:.3f}")
    return model, T


def puanla(model, T, x):
    z = logit_hesapla(model, x) / T
    z = z - z.max(1, keepdims=True)
    p = np.exp(z) / np.exp(z).sum(1, keepdims=True)
    return p[:, 1]


t0 = time.time()
modeller = {}
if SADECE_PUAN:
    for g in ("57644", "57645"):
        d = torch.load(f"{K}/ag_arecibo_{g}.pt", map_location=cihaz, weights_only=True)
        m = Ag(2).to(cihaz)
        m.load_state_dict(d["durum"])
        modeller[g] = (m, float(d["T"]))
    print("kayıtlı Arecibo ağırlıkları yüklendi:", sorted(modeller))
# ---------------------------------------------------------------- (A) Arecibo: 18. dal tarifi, agirliklar kaydedilir
if not SADECE_PUAN:
    R = np.load(f"{K}/resimler.npz", allow_pickle=False)
    M = np.load(f"{K}/meta.npz", allow_pickle=False)
    X = np.clip(np.nan_to_num(R["X"].astype(np.float32)), -50, 50)
    gun, kaynak, yon, sinif = R["gun"], R["kaynak"], R["yon"], R["sinif"].astype(np.int64)
    maskeli = M["maskeli"].astype(bool)
    A_YON = [f"d{k}" for k in range(1, 9)]
    yeniden = {}
    for g in sorted(set(gun.tolist())):
        idx = np.flatnonzero((gun == g) & ((kaynak == "ekleme") | ((kaynak == "dunya_aday") & np.isin(yon, A_YON) & ~maskeli)))
        model, T = egit(X, sinif, idx, f"Arecibo {g}")
        torch.save({"durum": model.state_dict(), "T": T}, f"{K}/ag_arecibo_{g}.pt")
        modeller[g] = (model, T)
        # Tarif yeniden uretildi mi: oteki gunun aday puanlari 18. daldaki puanlarla iliskisi (GPU nedeniyle birebir beklenmez)
        oteki = [h for h in set(gun.tolist()) if h != g][0]
        sec = np.flatnonzero((gun == oteki) & (kaynak != "ekleme"))
        yeniden[oteki] = (sec, puanla(model, T, X[sec]))
    eski = np.load(f"{K}/puanlar.npz", allow_pickle=False)["tam"] if os.path.isfile(f"{K}/puanlar.npz") else None
    if eski is not None:
        for g, (sec, p) in yeniden.items():
            e = eski[sec]; ok = np.isfinite(e)
            print(f"  yeniden uretim, gun {g}: Spearman benzeri sira iliskisi",
                  round(float(np.corrcoef(np.argsort(np.argsort(p[ok])), np.argsort(np.argsort(e[ok])))[0, 1]), 3))
    del X

# ---------------------------------------------------------------- Lovell
L = np.load(f"{K}/resimler_lovell.npz", allow_pickle=False)
XL = np.clip(np.nan_to_num(L["X"].astype(np.float32)), -50, 50)
print("Lovell resim:", XL.shape, {r: int((L["rol"] == r).sum()) for r in set(L["rol"].tolist())})
pA = np.mean([puanla(m, T, XL) for m, T in modeller.values()], axis=0)

# parlak ileri aday maskesi (S/N >= 15, +-2 s; 18. dalla ayni) - egitimde maskeli dunya adaylari kullanilmaz
dosya, dunya, t_s, snr, rol, kay = L["dosya"], L["dunya"], L["t_s"], L["snr"], L["rol"], L["kaynak"]
parlak = {}
for i in np.flatnonzero((dunya == -1) & (snr >= 15.0)):
    parlak.setdefault(str(dosya[i]), []).append(float(t_s[i]))
maske = np.array([kay[i] == "aday" and dunya[i] != -1 and any(abs(t_s[i] - t) <= 2.0 for t in parlak.get(str(dosya[i]), []))
                  for i in range(len(XL))])
if SADECE_PUAN:
    pB = np.full(len(XL), np.nan, np.float32)
else:
    idxB = np.flatnonzero((rol == "egitim") & ~maske)
    modelB, TB = egit(XL, L["sinif"].astype(np.int64), idxB, "Lovell (B)")
    pB = puanla(modelB, TB, XL)
    torch.save({"durum": modelB.state_dict(), "T": TB}, f"{K}/ag_lovell_B.pt")
CIKTI_AD = "puanlar_lovell_s2.npz" if SADECE_PUAN else "puanlar_lovell_ag.npz"
np.savez_compressed(f"{K}/{CIKTI_AD}", pA=pA, pB=pB, maske=maske, n=len(XL), torch=torch.__version__, tohum=TOHUM)
print("BITTI", round((time.time() - t0) / 60, 1), f"dk -> Makale/{CIKTI_AD}")
