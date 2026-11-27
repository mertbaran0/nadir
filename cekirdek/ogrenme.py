"""Öğrenme araçları (veri türünden bağımsız, yalnız numpy): standartlaştırma, lojistik regresyon, tek gizli katmanlı MLP,
sıcaklık ölçekleme, ECE ve Mahalanobis uzaklığıyla açık küme (BİLİNMİYOR). İmza tarayıcının (6a) motoru; PyTorch'a
gerek bırakmamak için küçük ve şeffaf tutuldu. Bağlı: numpy.
"""
from __future__ import annotations

import json

import numpy as np


def softmax(z: np.ndarray) -> np.ndarray:
    z = z - z.max(axis=1, keepdims=True)
    e = np.exp(z)
    return e / e.sum(axis=1, keepdims=True)


def _nll(P: np.ndarray, y: np.ndarray) -> float:
    return float(-np.mean(np.log(np.clip(P[np.arange(len(y)), y], 1e-12, None))))


class Standartlastirici:
    """Her özelliği eğitim kümesinin ortalaması ve sapmasıyla ölçekler (sabit sütunda sapma 1 sayılır)."""

    def __init__(self, ort=None, sap=None):
        self.ort, self.sap = ort, sap

    def uydur(self, X: np.ndarray) -> "Standartlastirici":
        X = np.asarray(X, float)
        self.ort = X.mean(0)
        s = X.std(0)
        self.sap = np.where(s > 0, s, 1.0)
        return self

    def donustur(self, X: np.ndarray) -> np.ndarray:
        return (np.asarray(X, float) - self.ort) / self.sap

    def sozluk(self) -> dict:
        return {"ort": self.ort.tolist(), "sap": self.sap.tolist()}

    @classmethod
    def sozlukten(cls, d: dict) -> "Standartlastirici":
        return cls(np.array(d["ort"]), np.array(d["sap"]))


class _Model:
    """Ortak eğitim döngüsü: tüm küme, Adam, L2 cezası, çapraz entropi."""

    k: int
    l2: float = 1e-3

    def _parametreler(self) -> list[np.ndarray]:
        raise NotImplementedError

    def _ileri_geri(self, X, Y) -> tuple[np.ndarray, list[np.ndarray]]:
        raise NotImplementedError

    def logit(self, X: np.ndarray) -> np.ndarray:
        raise NotImplementedError

    def olasilik(self, X: np.ndarray, T: float = 1.0) -> np.ndarray:
        return softmax(self.logit(X) / T)

    def egit(self, X: np.ndarray, y: np.ndarray, adim: int = 2000, oran: float = 0.05) -> "_Model":
        X = np.asarray(X, float)
        Y = np.eye(self.k)[np.asarray(y, int)]
        self._kur(X.shape[1])
        prm = self._parametreler()
        m = [np.zeros_like(p) for p in prm]
        v = [np.zeros_like(p) for p in prm]
        b1, b2 = 0.9, 0.999
        for t in range(1, adim + 1):
            _, grad = self._ileri_geri(X, Y)
            for p, g, mi, vi in zip(prm, grad, m, v):
                g = g + self.l2 * p
                mi *= b1
                mi += (1 - b1) * g
                vi *= b2
                vi += (1 - b2) * g * g
                p -= oran * (mi / (1 - b1 ** t)) / (np.sqrt(vi / (1 - b2 ** t)) + 1e-8)
        return self


class LojistikRegresyon(_Model):
    tur = "lojistik"

    def __init__(self, k: int, l2: float = 1e-3):
        self.k, self.l2 = k, l2
        self.W = self.b = None

    def _kur(self, d):
        self.W, self.b = np.zeros((d, self.k)), np.zeros(self.k)

    def _parametreler(self):
        return [self.W, self.b]

    def logit(self, X):
        return np.asarray(X, float) @ self.W + self.b

    def _ileri_geri(self, X, Y):
        P = softmax(self.logit(X))
        G = (P - Y) / len(X)
        return P, [X.T @ G, G.sum(0)]

    def sozluk(self):
        return {"tur": self.tur, "k": self.k, "W": self.W.tolist(), "b": self.b.tolist()}


class MLP(_Model):
    """Tek gizli katman (tanh), softmax çıkış."""

    tur = "mlp"

    def __init__(self, k: int, gizli: int = 32, l2: float = 1e-3, tohum: int = 0):
        self.k, self.gizli, self.l2, self.tohum = k, gizli, l2, tohum
        self.W1 = self.b1 = self.W2 = self.b2 = None

    def _kur(self, d):
        rng = np.random.default_rng(self.tohum)
        self.W1 = rng.normal(0, 1 / np.sqrt(d), (d, self.gizli))
        self.b1 = np.zeros(self.gizli)
        self.W2 = rng.normal(0, 1 / np.sqrt(self.gizli), (self.gizli, self.k))
        self.b2 = np.zeros(self.k)

    def _parametreler(self):
        return [self.W1, self.b1, self.W2, self.b2]

    def logit(self, X):
        return np.tanh(np.asarray(X, float) @ self.W1 + self.b1) @ self.W2 + self.b2

    def _ileri_geri(self, X, Y):
        H = np.tanh(X @ self.W1 + self.b1)
        P = softmax(H @ self.W2 + self.b2)
        G2 = (P - Y) / len(X)
        G1 = (G2 @ self.W2.T) * (1 - H * H)
        return P, [X.T @ G1, G1.sum(0), H.T @ G2, G2.sum(0)]

    def sozluk(self):
        return {"tur": self.tur, "k": self.k, "gizli": self.gizli, "W1": self.W1.tolist(), "b1": self.b1.tolist(),
                "W2": self.W2.tolist(), "b2": self.b2.tolist()}


def _model_sozlukten(d: dict) -> _Model:
    if d["tur"] == "lojistik":
        m = LojistikRegresyon(d["k"])
        m.W, m.b = np.array(d["W"]), np.array(d["b"])
    else:
        m = MLP(d["k"], d["gizli"])
        m.W1, m.b1, m.W2, m.b2 = (np.array(d[a]) for a in ("W1", "b1", "W2", "b2"))
    return m


def sicaklik_bul(logit: np.ndarray, y: np.ndarray, alt: float = 0.05, ust: float = 20.0) -> float:
    """Doğrulama NLL'sini en aza indiren T (log T üzerinde altın oran araması; scipy kullanılmaz)."""
    y = np.asarray(y, int)
    f = lambda lt: _nll(softmax(logit / np.exp(lt)), y)
    a, b = np.log(alt), np.log(ust)
    g = (np.sqrt(5) - 1) / 2
    c, d = b - g * (b - a), a + g * (b - a)
    fc, fd = f(c), f(d)
    for _ in range(80):
        if fc < fd:
            b, d, fd = d, c, fc
            c = b - g * (b - a)
            fc = f(c)
        else:
            a, c, fc = c, d, fd
            d = a + g * (b - a)
            fd = f(d)
    return float(np.exp((a + b) / 2))


def ece(P: np.ndarray, y: np.ndarray, kutu: int = 10) -> float:
    """Beklenen kalibrasyon hatası: güven kutularında |doğruluk − ortalama güven|, örnek sayısıyla ağırlıklı."""
    guven = P.max(1)
    dogru = (P.argmax(1) == np.asarray(y)).astype(float)
    kenar = np.linspace(0, 1, kutu + 1)
    idx = np.clip(np.digitize(guven, kenar[1:-1], right=True), 0, kutu - 1)
    top = 0.0
    for i in range(kutu):
        s = idx == i
        if s.any():
            top += s.mean() * abs(dogru[s].mean() - guven[s].mean())
    return float(top)


class MahalanobisAcikKume:
    """En yakın sınıf merkezine Mahalanobis uzaklığı (ortak kovaryans). BİLİNMİYOR = clip((d − q_alt)/(q_ust − q_alt)).
    Yüzdelikler dağılım İÇİ doğrulama örneklerinden; eşik yüzdelikleri keyfidir (raporda AUROC ile verilir).
    tavan (isteğe bağlı, 26. dal "asimetrik yabancılık"): özellik başına üst sınır; uzaklık hesaplanırken her özellik
    min(değer, tavan) alınır ve uzaklık min(kırpılmamış, kırpılmış) olur (Ek 2: kırpma tek başına ilişkili özelliklerde
    uzaklığı artırabilir). Böylece "beklenen yönde fazlası" (ör. darbenin daha çok kanalda görünmesi) yabancılık sayılmaz;
    öbür yönler ve öbür özellikler aynen sayılır. Varsayılan: tavan yok (tüm sapmalar sayılır)."""

    def __init__(self, alt_yuzde: float = 95.0, ust_yuzde: float = 99.9):
        self.alt_yuzde, self.ust_yuzde = alt_yuzde, ust_yuzde
        self.merkez = self.Sinv = None
        self.q_alt = self.q_ust = None
        self.tavan = None

    def uydur(self, X, y, Xd, yd) -> "MahalanobisAcikKume":
        X, y = np.asarray(X, float), np.asarray(y, int)
        siniflar = np.unique(y)
        self.merkez = np.stack([X[y == c].mean(0) for c in siniflar])
        R = X - self.merkez[np.searchsorted(siniflar, y)]
        S = R.T @ R / max(len(X) - len(siniflar), 1) + 1e-6 * np.eye(X.shape[1])
        self.Sinv = np.linalg.inv(S)
        d = self.uzaklik(Xd)
        self.q_alt, self.q_ust = float(np.percentile(d, self.alt_yuzde)), float(np.percentile(d, self.ust_yuzde))
        if self.q_ust <= self.q_alt:
            self.q_ust = self.q_alt + 1e-9
        return self

    def _uzaklik_ham(self, X: np.ndarray) -> np.ndarray:
        D = X[:, None, :] - self.merkez[None, :, :]
        d2 = np.einsum("nkd,de,nke->nk", D, self.Sinv, D)
        return np.sqrt(np.maximum(d2.min(1), 0.0))

    def uzaklik(self, X) -> np.ndarray:
        X = np.asarray(X, float)
        d = self._uzaklik_ham(X)
        if self.tavan is not None:
            # Ek 2: kırpma, ilişkili özellikler yüzünden Mahalanobis uzaklığını ARTIRABİLİR; kural yabancılık eklememeli
            d = np.minimum(d, self._uzaklik_ham(np.minimum(X, self.tavan)))
        return d

    def sinir_asimi(self, X) -> np.ndarray:
        """Tavanı aşan (yani asimetrik kuralın devreye girdiği) satırlar."""
        X = np.atleast_2d(np.asarray(X, float))
        if self.tavan is None:
            return np.zeros(len(X), bool)
        return np.any(X > self.tavan, axis=1)

    def bilinmiyor(self, X) -> np.ndarray:
        return np.clip((self.uzaklik(X) - self.q_alt) / (self.q_ust - self.q_alt), 0.0, 1.0)

    def sozluk(self):
        d = {"merkez": self.merkez.tolist(), "Sinv": self.Sinv.tolist(), "q_alt": self.q_alt, "q_ust": self.q_ust,
             "alt_yuzde": self.alt_yuzde, "ust_yuzde": self.ust_yuzde}
        if self.tavan is not None:   # JSON'da sonsuz yok: None = sınırsız
            d["tavan"] = [None if not np.isfinite(t) else float(t) for t in self.tavan]
        return d

    @classmethod
    def sozlukten(cls, d):
        a = cls(d["alt_yuzde"], d["ust_yuzde"])
        a.merkez, a.Sinv, a.q_alt, a.q_ust = np.array(d["merkez"]), np.array(d["Sinv"]), d["q_alt"], d["q_ust"]
        if d.get("tavan") is not None:
            a.tavan = np.array([np.inf if t is None else t for t in d["tavan"]], float)
        return a


def model_kaydet(yol: str, paket: dict) -> None:
    """paket: siniflar, olcek, model, sicaklik, acik_kume (+ isteğe bağlı 'bilgi' sözlüğü)."""
    d = {"siniflar": list(paket["siniflar"]), "olcek": paket["olcek"].sozluk(), "model": paket["model"].sozluk(),
         "sicaklik": float(paket["sicaklik"]), "acik_kume": paket["acik_kume"].sozluk(), "bilgi": paket.get("bilgi", {})}
    with open(yol, "w", encoding="utf-8") as f:
        json.dump(d, f, ensure_ascii=False)


def model_yukle(yol: str) -> dict:
    with open(yol, encoding="utf-8") as f:
        d = json.load(f)
    return {"siniflar": d["siniflar"], "olcek": Standartlastirici.sozlukten(d["olcek"]),
            "model": _model_sozlukten(d["model"]), "sicaklik": d["sicaklik"],
            "acik_kume": MahalanobisAcikKume.sozlukten(d["acik_kume"]), "bilgi": d.get("bilgi", {})}
