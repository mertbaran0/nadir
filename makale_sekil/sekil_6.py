"""Şekil 6 — Aynı çekirdek; aletler, fizik ve zaman. (a, b) CMS 2010 iki-müon kütle spektrumu, çekirdeğin zemini ve beş
rezonans; Υ(2S) yalnız yinelemeli ayrıştırmada. (c, d) Breakthrough Listen Voyager-1 ON/OFF dizisi: bant başına işaretli
ON−OFF z (48, grup içi τ²) ve taşıyıcı bandının altı taraması. (e) Kepler KIC 8462852 çeyrek sönüm doluluğu (47c,
saptanmadı). (f) Kör KIC 3542116: çeyrek başına olay istatistiği (49b) ve bilinen çeyrekler.
Veri: data/parcacik/..., data/matlab_bl/{Y.csv, python_z_p_r_ic.csv}, data/isik/ozet.json,
data/olay/yildiz_kepler_3542116_49b.json. Bağlı: makale_sekil.stil,
moduller.parcacik.tumsek."""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np  # noqa: E402

from makale_sekil import stil as S  # noqa: E402

AD = {"J/psi": "J/ψ", "psi(2S)": "ψ(2S)", "Upsilon(1S)": "Υ(1S)", "Upsilon(2S)": "Υ(2S)", "Z": "Z"}


def ciz():
    from moduller.parcacik import tumsek as T
    d = T.oku(os.path.join(S.KOK, "data", "parcacik", "indirilen", "MuRun2010B.csv"))
    n = T.histogram(d["M"][T.zit_yuk(d)])
    b = T.zemin(n)
    m = np.exp(T.MERKEZ)
    son = json.load(open(os.path.join(S.KOK, "data", "parcacik", "sonuc", "sonuc.json"), encoding="utf-8"))
    bul = {}
    for a in son["cekirdek"]["adaylar"]:
        if a["tur"] == "tumsek" and a["imza"] in AD:
            if a["imza"] not in bul or a["olasilik"] > bul[a["imza"]]["olasilik"]:
                bul[a["imza"]] = a

    fig = S.sekil(180, 175)
    ax = fig.add_axes([0.07, 0.71, 0.55, 0.26])
    ax.step(m, np.maximum(n, 0.5), where="mid", color=S.MOTOR, lw=0.7)
    ax.plot(m, np.maximum(b, 0.5), color=S.YAZI2, lw=0.9, ls=(0, (3, 2)))
    ax.set_xscale("log"); ax.set_yscale("log")
    ax.set_xlim(2, 110); ax.set_ylim(0.8, n.max() * 4)
    ax.set_xticks([2, 3, 5, 10, 20, 50, 100]); ax.set_xticklabels(["2", "3", "5", "10", "20", "50", "100"])
    ax.minorticks_off()
    ax.set_xlabel("Opposite-sign dimuon invariant mass (GeV)")
    ax.set_ylabel("Events per bin (Δln m = 0.5%)")
    for k, a in bul.items():
        if k == "Upsilon(2S)":
            continue
        i = int(np.argmin(np.abs(m - a["m"])))
        y = n[max(i - 2, 0):i + 3].max()
        dy = 2.2
        ax.annotate("Υ(1S, 2S)" if k == "Upsilon(1S)" else AD[k], (a["m"], y), (a["m"], y * dy), ha="center", fontsize=6.5, color=S.YAZI,
                    arrowprops=dict(arrowstyle="-", color=S.SOLUK, lw=0.5))
    ax.text(0.98, 0.95, "Data", color=S.MOTOR, transform=ax.transAxes, ha="right", fontsize=6.5)
    ax.text(0.98, 0.88, "Core background component", color=S.YAZI2, transform=ax.transAxes, ha="right", fontsize=6.5)
    S.harf(ax, "a")

    ax2 = fig.add_axes([0.71, 0.71, 0.27, 0.26])
    s = (m > 8.6) & (m < 11.2)
    ax2.step(m[s], n[s], where="mid", color=S.MOTOR, lw=0.8)
    ax2.plot(m[s], b[s], color=S.YAZI2, lw=0.9, ls=(0, (3, 2)))
    for k, mm in (("Upsilon(1S)", T.PDG["Upsilon(1S)"]), ("Upsilon(2S)", T.PDG["Upsilon(2S)"]), ("Upsilon(3S)", T.PDG["Upsilon(3S)"])):
        ax2.axvline(mm, color=S.IZGARA, lw=0.8, zorder=0)
        etiket = {"Upsilon(1S)": "Υ(1S)", "Upsilon(2S)": "Υ(2S)\n(2nd pass)", "Upsilon(3S)": "Υ(3S)\nNot found"}[k]
        yk, ha, xk = {"Upsilon(1S)": (1.04, "center", mm), "Upsilon(2S)": (0.62, "center", mm),
                      "Upsilon(3S)": (0.62, "left", mm + 0.06)}[k]
        ax2.text(xk, n[s].max() * yk, etiket, ha=ha, va="bottom", fontsize=6,
                 color=S.YAZI if k != "Upsilon(3S)" else S.SOLUK)
    ax2.set_ylim(0, n[s].max() * 1.18)
    ax2.set_xlabel("Mass (GeV)")
    ax2.set_ylabel("Events per bin")
    S.harf(ax2, "b")
    _bl(fig)
    _kepler(fig)
    _kepler_kor(fig)
    return S.kaydet(fig, "sekil6_ayni_cekirdek")


FCH1, FOFF, ADIM, GEN = 8421.38671875, -2.7939677238464355e-06, 512, 1024


def _bl(fig):
    D = os.path.join(S.KOK, "data", "matlab_bl")
    A = np.loadtxt(os.path.join(D, "python_z_p_r_ic.csv"), delimiter=",")
    Y = np.loadtxt(os.path.join(D, "Y.csv"), delimiter=",")
    z, red = A[:, 0], A[:, 20] > 0.5
    f = FCH1 + FOFF * (np.arange(len(z)) * ADIM + GEN / 2)
    ax = fig.add_axes([0.07, 0.39, 0.55, 0.23])
    ax.plot(f, z, ".", ms=1.2, color=S.NOTR)
    ax.plot(f[red], z[red], "o", ms=3, color=S.MOTOR, label="Rejected, on-source only")
    dc = int(round((8419.921875 - FCH1) / FOFF)) // ADIM
    ax.axvline(f[dc], color=S.IZGARA, lw=3, zorder=0)
    ax.text(f[dc], z.max() * 0.9, " Instrumental\n line (all scans)", fontsize=6, color=S.YAZI2, va="top")
    ax.set_xlim(f.min(), f.max())
    ax.set_xlabel("Frequency (MHz)")
    ax.set_ylabel(r"On $-$ off contrast $z$")
    ax.legend(loc="upper right", handletextpad=0.2)
    S.harf(ax, "c")
    ax2 = fig.add_axes([0.71, 0.39, 0.27, 0.23])
    y = Y[1288]
    renk = [S.MOTOR, S.NOTR] * 3
    ax2.bar(range(6), y, color=renk, width=0.7)
    ax2.set_yscale("log")
    ax2.set_xticks(range(6)); ax2.set_xticklabels(["On", "Off", "On", "Off", "On", "Off"])
    ax2.set_ylabel(r"Band peak $z$ per scan")
    ax2.set_title("Voyager 1 carrier", fontsize=6.5)
    S.harf(ax2, "d")


def _kepler(fig):
    o = json.load(open(os.path.join(S.KOK, "data", "isik", "ozet.json"), encoding="utf-8"))["ceyrekler"]
    q = np.array([r["ceyrek"] for r in o]); d = np.array([r["sonum"] for r in o]); e = np.array([r["sonum_se"] for r in o])
    ax = fig.add_axes([0.07, 0.06, 0.40, 0.24])
    bil = np.isin(q, [8, 16, 17])
    ax.errorbar(q[~bil], d[~bil], e[~bil], fmt="o", ms=2.5, color=S.NOTR, lw=0.7, capsize=0)
    ax.errorbar(q[bil], d[bil], e[bil], fmt="o", ms=3, color=S.KIYAS, lw=0.7, capsize=0, label="Quarters with known deep dips")
    ax.set_xlabel("Kepler quarter")
    ax.set_ylabel("Dip occupancy")
    ax.set_xticks([0, 4, 8, 12, 16])
    ax.legend(loc="upper left", handletextpad=0.2)
    ax.text(0.04, 0.84, "Not detected: change test $P = 0.39$\nKnown dips not ranked top",
            transform=ax.transAxes, ha="left", va="top", fontsize=6, color=S.UYARI)
    i8 = int(np.nonzero(q == 8)[0][0])
    ax.annotate("Q8: deep but\nbrief dip", (8, d[i8]), (9.3, 0.085), fontsize=5.5, color=S.YAZI2,
                arrowprops=dict(arrowstyle="-", color=S.SOLUK, lw=0.5))
    S.harf(ax, "e")


def _kepler_kor(fig):
    o = json.load(open(os.path.join(S.KOK, "data", "olay", "yildiz_kepler_3542116_49b.json"), encoding="utf-8"))
    q = np.array([r["ceyrek"] for r in o["ceyrekler"]])
    v = -np.log10(np.maximum(np.array(o["p_tek"]), 1e-300))
    isa = np.isin(q, o["isaretli"])
    bilinen = [1, 8, 10, 12, 13]                     # Rappaport ve ark. 2018, veri okunmadan sabitlendi (ön kayıt 49)
    ax = fig.add_axes([0.56, 0.06, 0.42, 0.24])
    ax.bar(q[~isa], np.maximum(v[~isa], 0.4), color=S.NOTR, width=0.7)
    ax.bar(q[isa], v[isa], color=S.MOTOR, width=0.7, label="Flagged (BH, $q = 0.10$)")
    ust = v.max() * 1.22
    ax.plot(bilinen, [ust] * len(bilinen), "v", ms=4, color=S.KIYAS, label="Known transit (fixed before data)")
    ax.set_ylim(0, ust * 1.55)
    ax.set_xticks([0, 4, 8, 12, 16]); ax.set_xlim(-0.8, 17.8)
    ax.set_xlabel("Kepler quarter")
    ax.set_ylabel(r"$-\log_{10} P_e$ (single quarter)")
    ax.legend(loc="upper left", handletextpad=0.3)
    ax.text(0.27, 0.50, "KIC 3542116 (recalibrated)\n" + f"Overall $P = {o['p']:.3f}$", transform=ax.transAxes, ha="left", va="top",
            fontsize=6, color=S.YAZI)
    S.harf(ax, "f")


if __name__ == "__main__":
    print(ciz())
