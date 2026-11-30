"""Makale dil denetimi: ana metinde yapay zekâ üslubunu ele veren sözcükler, uzun tire yoğunluğu, cümle uzunluğu dağılımı,
ardışık aynı başlangıçlar ve "not X but Y" kalıbı; kelime sayımı. Neden: metin literatürdeki makaleler gibi okunmalı
(kullanıcı isteği, 25 Kasım 2026). Bağlı: yalnız standart kitaplık. Kullanım: py -I araclar/dil_denetimi.py <taslak.md>
"""
import re
import statistics
import sys
from collections import Counter

ISARET = ["delve", "crucial", "crucially", "notably", "furthermore", "moreover", "underscore", "pivotal", "intricate",
          "leverage", "harness", "showcase", "seamless", "robust", "holistic", "landscape", "realm", "tapestry",
          "multifaceted", "paramount", "meticulous", "noteworthy", "it is worth noting", "in conclusion", "comprehensive",
          "novel", "groundbreaking", "unprecedented", "shed light", "paving the way", "plays a crucial role", "additionally"]


def bolum(metin: str, bas: str, son: str) -> str:
    i, j = metin.index(bas), metin.index(son)
    return metin[i:j]


def temizle(t: str) -> str:
    t = "\n".join(x for x in t.splitlines() if not x.startswith(("#", ">", "[Ana", "---")))
    t = re.sub(r"\[`[^\]]*\]", "", t)
    return re.sub(r"\[[A-ZÀ-ž][^\]]*\d{4}[^\]]*\]", "", t)


def denetle(yol: str) -> dict:
    m = open(yol, encoding="utf-8").read()
    ozet = temizle(bolum(m, "## Abstract", "## (Giriş"))
    if m.index("## Results") > m.index("## Methods"):          # v6: Giriş, Yöntem, Sonuçlar, Tartışma
        ana = temizle(bolum(m, "## (Giriş", "## Methods") + bolum(m, "## Results", "## Declarations"))
    else:
        ana = temizle(bolum(m, "## (Giriş", "## Methods"))
    cumle = [c.strip() for c in re.split(r"(?<=[.!?])\s+(?=[A-Z])", " ".join(ana.split())) if c.strip()]
    uz = [len(c.split()) for c in cumle]
    bas = [c.split()[0].lower() for c in cumle if c.split()]
    ardisik = sum(1 for a, b in zip(bas, bas[1:]) if a == b and a not in ("the", "a"))
    kucuk = ana.lower()
    isaret = {w: kucuk.count(w) for w in ISARET if kucuk.count(w)}
    return {"ozet_kelime": len(ozet.split()), "ana_kelime": len(ana.split()), "cumle": len(cumle),
            "cumle_ort": round(statistics.mean(uz), 1), "cumle_sd": round(statistics.pstdev(uz), 1),
            "en_uzun": max(uz), "40_ustu": sum(u > 40 for u in uz),
            "uzun_tire_1000": round(1000 * ana.count("—") / max(len(ana.split()), 1), 1),
            "not_but": len(re.findall(r"\bnot\b[^.]{0,60}\bbut\b", kucuk)), "ardisik_ayni_baslangic": ardisik,
            "isaret_sozcukler": isaret, "sik_baslangic": Counter(bas).most_common(5)}


if __name__ == "__main__":
    for k, v in denetle(sys.argv[1]).items():
        print(f"{k}: {v}")
