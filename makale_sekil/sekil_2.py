"""Şekil 2 — Sıfır dünyalar ve sınırları: (a) kanal bloğu karıştırma (örnek, sentetik): geniş bant parazit korunur,
dağılma süpürmesi bozulur; (b) eşik dünyalarında seçilen eşiğin hiç kullanılmamış denetim dünyalarındaki yanlış alarm hızı,
on bir ön kayıtlı test (beş eski deney, 72. dalın taze dünyaları, 73. dalın GBT taraması; Lovell ağında kapı tutmadı); (c) fiziksel boş: DM yan bant cetveli, Tablo 1'in üç değişkesi, sıfır dünya hızı bandıyla.
Sayılar: data/gercek/dunya/sonuc.json (S3), data/gercek/derin_ag/sonuc.json (S5), data/gercek/ogrenen/sonuc.json (K4),
data/lovell/sonuc_ek1/sonuc.json (L2 = ek kural E3), data/lovell/ag/sonuc.json (K2), data/standart72/sonuc.json (K1–K4),
data/bl73/esikler.json (73. dal K1, K2), data/gercek/oz_kalibrasyon/F1_cnn.json (Tablo 1).
Bağlı: makale_sekil.stil, gercek.dunya, sentetik.fizik."""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np  # noqa: E402

from makale_sekil import stil as S  # noqa: E402


def _j(*p):
    return json.load(open(os.path.join(S.KOK, "data", *p), encoding="utf-8"))


def _bul(d, anahtar):
    if isinstance(d, dict):
        if anahtar in d and isinstance(d[anahtar], dict) and "B_ustu" in d[anahtar]:
            return d[anahtar]
        for v in d.values():
            r = _bul(v, anahtar)
            if r is not None:
                return r
    return None


def _ornek():
    from gercek.dunya import permutasyon
    from sentetik.fizik import dm_gecikme_s
    rng = np.random.default_rng(2)
    C, n, ts = 64, 2400, 6.5536e-4
    f = 1774.53125 - 12.5 * np.arange(C)
    z = rng.normal(size=(C, n))
    kay = np.rint(dm_gecikme_s(150.0, f, f[0]) / ts).astype(int)   # örnek DM (çizim için küçük)
    for c in range(C):
        z[c, 150 + kay[c]:150 + kay[c] + 12] += 2.2
    z[:, 1900:1912] += 2.0                       # geniş bant parazit (aynı anda tüm kanallar)
    p = permutasyon(C, np.arange(C), 3, True)
    b = lambda x: x.reshape(C, -1, 12).mean(2)
    return b(z), b(z[p]), n * ts * 1e3, f


def ciz():
    fig = S.sekil(180, 92)
    z, zp, T, f = _ornek()
    for j, (x, bas) in enumerate(((z, "Observed"), (zp, "Null world"))):
        a = fig.add_axes([0.075 + j * 0.13, 0.15, 0.115, 0.72])
        a.imshow(x, aspect="auto", cmap="Greys", vmin=-0.6, vmax=1.6, extent=[0, T, f[-1], f[0]], interpolation="nearest")
        a.set_title(bas, fontsize=6.5)
        a.set_xlabel("Time (ms)")
        if j == 0:
            a.set_ylabel("Frequency (MHz)")
            S.harf(a, "a")
            a.text(0.05, 0.03, "Burst", transform=a.transAxes, fontsize=6, color=S.MOTOR, bbox=dict(fc="white", ec="none", pad=0.6))
            a.text(0.95, 0.03, "RFI", transform=a.transAxes, fontsize=6, color=S.KIYAS, ha="right", bbox=dict(fc="white", ec="none", pad=0.6))
        else:
            a.set_yticklabels([])

    sat = []
    s3 = _j("gercek", "dunya", "sonuc.json")["S3"]
    sat.append(("Arecibo, feature network", s3["B_ustu"], s3["B_saat"], s3["C_ustu"], s3["C_saat"], s3["p"]))
    s5 = _j("gercek", "derin_ag", "sonuc.json")["S5"]
    sat.append(("Arecibo, image network", s5["B_ustu"], s5["B_ustu"] / s5["B_hiz"], s5["C_ustu"], s5["C_ustu"] / s5["C_hiz"], s5["p"]))
    k4 = _bul(_j("gercek", "ogrenen", "sonuc.json"), "K4")
    sat.append(("Arecibo, learned scorer", k4["B_ustu"], k4["B_saat"], k4["C_ustu"], k4["C_saat"], k4["p"]))
    l2 = _j("lovell", "sonuc_ek1", "sonuc.json")["L2"]
    on_saat = 2.0 / l2["on_hiz"]
    sat.append(("Lovell, front end (unmasked)", 2, on_saat, l2["C_esik_ustu"], l2["C_saat"], l2["p"]))
    k2 = _j("lovell", "ag", "sonuc.json")["sinama"]["pA"]
    sat.append(("Lovell, frozen network", k2["K2"]["B_ustu"], k2["esik_saat"], k2["K2"]["C_ustu"], k2["denetim_saat"], k2["K2"]["p"]))
    s72 = _j("standart72", "sonuc.json")["yontem"]
    for m, ad in (("N", "network"), ("S", "S/N rule"), ("F_a", "FETCH"), ("H_a", "Heimdall+FETCH")):
        v = s72[m]["sinama"]
        sat.append((f"Lovell, fresh: {ad}", v["T_ustu"], v["T_saat"], v["C_ustu"], v["C_saat"], v["p_kalibrasyon"]))
    e73 = _j("bl73", "esikler.json")
    for m, ad in (("S", "S/N rule"), ("N", "network")):
        v = e73[m]
        sat.append((f"GBT 4–8 GHz: {ad}", v["T_ustu"], v["T_saat"], v["C_ustu"], v["C_saat"], v["p_kalibrasyon"]))

    ax = fig.add_axes([0.56, 0.13, 0.19, 0.76])
    for i, (ad, kb, hb, kc, hc, p) in enumerate(sat):
        y = len(sat) - 1 - i
        for k, h, c, dy, mk in ((kb, hb, S.SOLUK, 0.13, "o"), (kc, hc, S.MOTOR, -0.13, "s")):
            lo, hi = S.poisson(k)
            ax.plot([lo / h, hi / h], [y + dy] * 2, color=c, lw=1.0)
            ax.plot([k / h], [y + dy], marker=mk, ms=3.6, color=c, mec="white", mew=0.5, ls="none")
        kapi = p >= 0.01
        ax.text(13.6, y, f"$P = {p:.2g}$" + ("" if kapi else "\n✕ Gate failed"), va="center", ha="right", fontsize=6,
                color=S.YAZI if kapi else S.UYARI)
    ax.axvline(1.0, color=S.YAZI2, lw=0.6, ls=(0, (2, 2)))
    ax.set_yticks(range(len(sat)))
    ax.set_yticklabels([s[0] for s in reversed(sat)])
    ax.set_xlim(0, 13.8)
    ax.set_xticks([0, 2, 4, 6, 8])
    ax.set_xlabel(r"Above-threshold rate ($\mathrm{h}^{-1}$, 95% Poisson)")
    ax.tick_params(axis="y", length=0)
    ax.spines["left"].set_visible(False)
    from matplotlib.lines import Line2D
    ax.legend(handles=[Line2D([], [], color=S.SOLUK, marker="o", ms=3.4, label="Threshold worlds"),
                       Line2D([], [], color=S.MOTOR, marker="s", ms=3.4, label="Unused control worlds")],
              loc="lower left", bbox_to_anchor=(-0.8, 1.03), ncol=2, fontsize=6)
    ax.text(-1.05, 1.02, "b", transform=ax.transAxes, fontsize=9, fontweight="bold", va="bottom")

    a3 = fig.add_axes([0.865, 0.15, 0.115, 0.72])
    f1 = _j("gercek", "oz_kalibrasyon", "F1_cnn.json")           # Tablo 1 ile aynı kaynak (62. dal, F1)
    b = f1["birlesik"]
    a3.axhspan(b["alt"], b["ust"], color=S.NOTR, alpha=0.35, lw=0)
    a3.axhline(b["nokta"], color=S.YAZI2, lw=0.6, ls=(0, (2, 2)))
    for x, k in enumerate(("i", "ii", "iii")):
        c = f1["cetvel"][k]
        a3.plot([x, x], c["aralik"], color=S.MOTOR, lw=0.9)
        a3.plot([x], [c["hiz"]], marker="s", ms=3.6, color=S.MOTOR, mec="white", mew=0.5, ls="none")
    a3.set_xticks([0, 1, 2])
    a3.set_xticklabels(["i", "ii", "iii"], fontsize=6)
    a3.set_xlabel("Table 1 variant", fontsize=6)
    a3.set_xlim(-0.6, 2.6)
    a3.set_ylabel("False alarms per hour")
    a3.set_ylim(0, max(f1["cetvel"][k]["aralik"][1] for k in ("i", "ii", "iii")) * 1.08)
    S.harf(a3, "c")
    return S.kaydet(fig, "sekil2_sifir_dunyalar")


if __name__ == "__main__":
    print(ciz())
