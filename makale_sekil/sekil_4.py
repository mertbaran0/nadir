"""Şekil 4 — Lovell'e aktarım: (a) 24 sınama darbesinin geri kazanımı (ön uç kural 1 / ek kural; dondurulmuş Arecibo ağı;
Lovell'de yeniden eğitim); (b–c) motorun ortaya çıkardığı katalog hatası (52.08 s'de darbe, listedeki 57.08 s boş).
Sayılar: data/lovell/sonuc_ek1/sonuc.json, data/lovell/ag/sonuc.json; resim araclar/lovell_5s_kontrol.py ara dosyaları.
Bağlı: makale_sekil.stil, sentetik.fizik."""
import json
import os
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np  # noqa: E402

from makale_sekil import stil as S  # noqa: E402

K5 = os.path.join(os.environ.get("TEMP", "."), "k5")


def _spektrum(ad):
    from sentetik.fizik import dm_gecikme_s
    if not os.path.isfile(os.path.join(K5, ad + ".npy")):
        subprocess.run([sys.executable, os.path.join(S.KOK, "araclar", "lovell_5s_kontrol.py")], check=True)
    f = np.load(os.path.join(K5, "f.npy"))
    m = np.load(os.path.join(K5, "m.npy"))
    z = np.load(os.path.join(K5, ad + ".npy"))
    ts = 0.000768
    kay = np.rint(dm_gecikme_s(560.0, f, f[0]) / ts).astype(int)
    n = z.shape[1]
    h = np.zeros_like(z)
    for c in np.flatnonzero(m):
        h[c, :n - kay[c]] = z[c, kay[c]:]
    c0, w = n // 2, int(0.1 / ts)
    blok = h[:, c0 - w:c0 + w]
    blok = blok[: (blok.shape[0] // 25) * 25].reshape(-1, 25, blok.shape[1]).mean(1)
    blok = blok[:, : (blok.shape[1] // 2) * 2].reshape(blok.shape[0], -1, 2).mean(2)
    x = (np.arange(blok.shape[1]) * 2 - w) * ts * 1e3
    seri = h[m].sum(0)[c0 - w:c0 + w]
    seri = seri[: len(seri) // 2 * 2].reshape(-1, 2).mean(1)
    seri = (seri - np.median(seri)) / (1.4826 * np.median(np.abs(seri - np.median(seri))))
    return x, blok, seri, f


def ciz():
    e1 = json.load(open(os.path.join(S.KOK, "data", "lovell", "sonuc_ek1", "sonuc.json"), encoding="utf-8"))
    ag = json.load(open(os.path.join(S.KOK, "data", "lovell", "ag", "sonuc.json"), encoding="utf-8"))["sinama"]
    n = ag["pA"]["K1"]["n"]
    satir = [("Front end, rule 1\n(channel averaging)", 13, S.NOTR),
             ("Front end, amended rule\n(smearing limit)", e1["L1"]["bulunan"], S.NOTR),
             ("Frozen network, threshold\non dev. worlds (cal. failed)", ag["pA"]["K1"]["bulunan"], S.NOTR),
             ("Frozen network, threshold\non fresh worlds", json.load(open(os.path.join(S.KOK, "data", "standart72", "sonuc.json"), encoding="utf-8"))["yontem"]["N"]["sinama"]["bulunan"], S.MOTOR),
             ("Same recipe,\nretrained on Lovell", ag["pB"]["K1"]["bulunan"], S.NOTR)]
    fig = S.sekil(180, 78)
    ax = fig.add_axes([0.19, 0.2, 0.25, 0.68])
    for i, (ad, k, c) in enumerate(satir):
        y = len(satir) - 1 - i
        ax.barh(y, k, height=0.62, color=c, linewidth=0)
        lo, hi = S.wilson(k, n)
        ax.plot([lo * n, hi * n], [y, y], color=S.YAZI, lw=0.8)
        ax.text(0.6, y, f"{k}/{n}", va="center", fontsize=6.5, color="white" if c == S.MOTOR else S.YAZI)
        ax.tick_params(axis="y", labelsize=5.8)
    ax.set_yticks(range(len(satir)))
    ax.set_yticklabels([a for a, _, _ in reversed(satir)])
    ax.set_xlim(0, n + 1)
    ax.set_xticks([0, 6, 12, 18, 24])
    ax.set_xlabel("Held-out listed bursts recovered\n(23 files; 95% Wilson interval)")
    ax.tick_params(axis="y", length=0)
    ax.spines["left"].set_visible(False)
    S.harf(ax, "a")

    for j, (ad, t, bas) in enumerate((("fz52", 52.076, "Engine: 52.08 s (cleaned)"), ("fz57", 57.075, "Public list: 57.08 s (cleaned)"))):
        x, blok, seri, f = _spektrum(ad)
        x0 = 0.53 + j * 0.24
        a1 = fig.add_axes([x0, 0.66, 0.2, 0.2])
        a1.plot(x, seri, color=S.MOTOR if j == 0 else S.SOLUK, lw=0.8)
        a1.set_ylim(-4, 26)
        a1.set_xlim(x[0], x[-1])
        a1.set_xticks([])
        a1.set_title(bas, fontsize=7, color=S.YAZI)
        if j == 0:
            a1.set_ylabel("Robust S/N\n(2-sample bins)", fontsize=6)
            S.harf(a1, "b")
        else:
            a1.set_yticklabels([])
        a2 = fig.add_axes([x0, 0.2, 0.2, 0.44])
        v = np.percentile(np.abs(blok), 99)
        a2.imshow(blok, aspect="auto", cmap="Greys", vmin=-v * 0.4, vmax=v, extent=[x[0], x[-1], f[-1], f[0]],
                  interpolation="nearest")
        a2.set_xlabel("Time from centre (ms)")
        if j == 0:
            a2.set_ylabel("Frequency (MHz)")
        else:
            a2.set_yticklabels([])
    return S.kaydet(fig, "sekil4_lovell")


if __name__ == "__main__":
    print(ciz())
