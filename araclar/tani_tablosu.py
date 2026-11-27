"""B2: ayırıcı tanının olabilirlik tablosunu (21. dal; gercek.hipotez_frb.olabilirlikler ile AYNI kural) Arecibo G/S
kümelerinin kaydedilmiş test sonuçlarından (data/gercek/derin_ag/hipotez.json; tüm günler) bir kez üretir ve dondurur:
moduller/rf/tani_olabilirlik.json. Ham veri gerekmez. Bağlı: gercek.hipotez_frb.
"""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from gercek.hipotez_frb import MALIYET, ON_BILGI   # noqa: E402

KOK = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def tablo(adaylar: list[dict]) -> dict:
    G = [a["testler"] for a in adaylar if a["grup"] == "G"]
    S = [a["testler"] for a in adaylar if a["grup"] == "S"]
    L = {}
    for t in MALIYET:
        if not any(t in x for x in G + S):      # ör. doygunluk: parça hattında ölçülmüyor
            continue
        frek = lambda k: (sum(x[t] == "evet" for x in k) + 1) / (len(k) + 2)
        h = {"H1": frek(G), "H4": frek(S)}
        for hip, v in ON_BILGI[t].items():
            h[hip] = h[v] if isinstance(v, str) else v
        L[t] = {a: {"evet": p, "hayir": 1 - p} for a, p in h.items()}
    return {"kaynak": "Arecibo FRB 121102, 2 gün (21. dal G/S); H2/H3 kısmen ön bilgi, kalibre edilmedi",
            "n": {"G": len(G), "S": len(S)}, "L": L}


if __name__ == "__main__":
    d = json.load(open(os.path.join(KOK, "data", "gercek", "derin_ag", "hipotez.json"), encoding="utf-8"))
    t = tablo(d["adaylar"])
    with open(os.path.join(KOK, "moduller", "rf", "tani_olabilirlik.json"), "w", encoding="utf-8") as f:
        json.dump(t, f, ensure_ascii=False, indent=1)
    print(json.dumps(t, ensure_ascii=False, indent=1))
