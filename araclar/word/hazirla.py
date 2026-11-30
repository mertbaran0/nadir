"""Makale taslağı (motor_taslak_v6.md; v5 yapısı da okunur) → temiz İngilizce yapı (JSON); Word dosyası araclar/word/yap.js ile üretilir.
Neden: dergiye/hocaya giden Word sürümü; Türkçe iç notlar ve kayıt etiketleri çıkar, atıflar Nature biçiminde numaralanır.
Kullanım: py -I araclar/word/hazirla.py yapi.json ; cd araclar/word ; npm install ; node yap.js ../../docs/makale/NADIR_makale_v6.docx yapi.json
"""
import json
import os
import re
import struct
import sys

KOK = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
TASLAK = os.environ.get("NADIR_TASLAK", "docs/makale/motor_taslak_v6.md")
md = open(os.path.join(KOK, TASLAK), encoding="utf-8").read()
# v6 şekil sırası: makaledeki numara -> dosya öneki; Ek Bilgi şekilleri ayrı
SEKIL = ({"1": "sekil2_", "2": "sekil7_", "3": "sekil4_", "4": "sekil3_", "5": "sekil1_"} if "motor_taslak_v6" in TASLAK
         else {str(i): f"sekil{i}_" for i in range(1, 7)})
EK_SEKIL = {"S1": "sekil5_", "S2": "sekil6_ayni", "S3": "ek_sekil1_"}
SEK = os.path.join(KOK, "docs/makale/sekiller")


def bolum(bas, son):
    i = md.index(bas)
    j = md.index(son, i + 1) if son else len(md)
    return md[i:j]


def temiz_satir(t):
    t = re.sub(r"\s*\[`[^\]]*\]", "", t)                       # dosya etiketleri
    t = t.replace("**[DOI gönderimde eklenecek]**", "[DOI to be added]")
    t = t.replace("; full table in `docs/makale/on_kayit_kaydi.md`", "; the full table is in the code repository")
    t = t.replace("(gönderimde tablo olarak dizilecek).", "")
    return t.replace("`", "")


def runs(t):
    out = []
    for parca in re.split(r"(\*\*[^*]+\*\*|\*[^*\s][^*]*\*)", t):
        if not parca:
            continue
        if parca.startswith("**"):
            out.append({"t": parca[2:-2], "b": True})
        elif parca.startswith("*") and parca.endswith("*") and len(parca) > 2:
            out.append({"t": parca[1:-1], "i": True})
        else:
            out.append({"t": parca})
    return out


def paragraflar(metin):
    bloklar, satir = [], []
    for s in metin.splitlines() + [""]:
        if s.startswith((">", "#")) or s.startswith("[Ana") or s.strip() == "---":
            s = ""
        if s.strip().startswith("|"):
            satir.append(s)
            continue
        if s.strip():
            satir.append(s.strip())
            continue
        if satir:
            if satir[0].startswith("|"):
                rows = [[c.strip() for c in r.strip().strip("|").split("|")] for r in satir if not re.match(r"^\|[-|\s]+\|$", r.strip())]
                bloklar.append({"tablo": [[runs(temiz_satir(c)) for c in r] for r in rows]})
            else:
                tt = temiz_satir(" ".join(satir)).strip()
                if tt and not tt.startswith("Kaynak:"):
                    bloklar.append({"p": runs(tt)})
            satir = []
    return bloklar


def png_boyut(yol):
    with open(yol, "rb") as f:
        b = f.read(24)
    return struct.unpack(">II", b[16:24])


def _ref_anahtar(r):
    t = "".join(x["t"] for x in r)
    if t.startswith(("CHIME/FRB", "Qwen")):
        ad = t.split(".")[0]
    else:
        ad = t.split(",")[0]
    y = re.findall(r"\((?:[^()]*?)(\d{4})\)", t)[-1]
    return ad.strip(), y


ATIF = re.compile(r"\s?\[([^\[\]]*?\d{4}[^\[\]]*?)\]")
PARCA = re.compile(r"^(?P<au>.+?)(?: et al\.|\s*&\s*[^\d]+?)?\s+(?P<y>\d{4})(?P<ek>.*)$")


def numarala(doc):
    refler = [b for b in doc if "ref" in b]
    anah = {_ref_anahtar(b["ref"]): b for b in refler}
    assert len(anah) == len(refler), "çift anahtar"
    sira = []

    def no(parca):
        m = PARCA.match(parca.strip())
        assert m, parca
        k = (m.group("au").strip(), m.group("y"))
        assert k in anah, ("eşleşmeyen atıf", parca)
        b = anah[k]
        if b not in sira:
            sira.append(b)
        return sira.index(b) + 1, m.group("ek").strip(" ,")

    def runs_cevir(rs):
        out = []
        for r in rs:
            t = r["t"]
            son = 0
            for m in ATIF.finditer(t):
                parcalar = [x for x in m.group(1).split(";") if x.strip()]
                if not all(PARCA.match(x.strip()) for x in parcalar):
                    continue
                out.append(dict(r, t=t[son:m.start()]))
                nolar, ekler = [], []
                for x in parcalar:
                    n, ek = no(x)
                    nolar.append(n)
                    if ek:
                        ekler.append(ek)
                out.append({"t": ",".join(map(str, sorted(nolar))), "s": True})
                if ekler:
                    out.append(dict(r, t=" (" + "; ".join(ekler) + ")"))
                son = m.end()
            out.append(dict(r, t=t[son:]))
        return [x for x in out if x["t"]]

    for b in doc:
        if "p" in b:
            b["p"] = runs_cevir(b["p"])
        elif "tablo" in b:
            b["tablo"] = [[runs_cevir(c) for c in satir] for satir in b["tablo"]]
    atilmayan = [b for b in refler if b not in sira]
    print("atıf yapılmayan kaynak:", ["".join(x["t"] for x in b["ref"])[:40] for b in atilmayan], file=sys.stderr)
    yeni = sira + atilmayan
    i = 0
    for j, b in enumerate(doc):
        if "ref" in b:
            doc[j] = yeni[i]
            i += 1



def yazar_yil(doc):
    """MNRAS biçimi: köşeli atıflar yuvarlak paranteze; kaynakça alfabetik ve numarasız. Her atıf kaynakçada olmalı."""
    refler = [b for b in doc if "ref" in b]
    anah = {_ref_anahtar(b["ref"]): b for b in refler}
    kullanilan = set()

    def runs_cevir(rs):
        out = []
        for r in rs:
            t = r["t"]
            son = 0
            for m in ATIF.finditer(t):
                parcalar = [x for x in m.group(1).split(";") if x.strip()]
                if not all(PARCA.match(x.strip()) for x in parcalar):
                    continue
                for x in parcalar:
                    mm = PARCA.match(x.strip())
                    k = (mm.group("au").strip(), mm.group("y"))
                    assert k in anah, ("eşleşmeyen atıf", x)
                    kullanilan.add(k)
                bosluk = " " if m.group(0).startswith(" ") else ""
                out.append(dict(r, t=t[son:m.start()] + bosluk + "(" + m.group(1).strip() + ")"))
                son = m.end()
            out.append(dict(r, t=t[son:]))
        return [x for x in out if x["t"]]

    for b in doc:
        if "p" in b:
            b["p"] = runs_cevir(b["p"])
        elif "tablo" in b:
            b["tablo"] = [[runs_cevir(c) for c in satir] for satir in b["tablo"]]
    atilmayan = [k for k in anah if k not in kullanilan]
    print("atıf yapılmayan kaynak:", atilmayan, file=sys.stderr)
    sirali = sorted(refler, key=lambda b: (_ref_anahtar(b["ref"])[0].lower(), _ref_anahtar(b["ref"])[1],
                                         "".join(x["t"] for x in b["ref"]).lower()))   # yazar, yıl
    i = 0
    for j, b in enumerate(doc):
        if "ref" in b:
            doc[j] = dict(sirali[i], numarasiz=True)
            i += 1

doc = []
baslik = re.search(r"\*\*(Null worlds[^*]+)\*\*", md).group(1)
doc.append({"baslik": baslik})
doc.append({"yazar": "Mert Baran Aslan", "iletisim": "Department of Electrical and Electronics Engineering, Faculty of Engineering, Fırat University, 23119 Elazığ, Türkiye · m.baranaslan0@gmail.com"})
doc.append({"h1": "Abstract"})
doc += paragraflar(bolum("## Abstract", "## (Giriş")).copy()
doc.append({"h1": "Introduction"})
doc += paragraflar(bolum("## (Giriş", "## Methods" if md.index("## Methods") < md.index("## Results") else "## Results"))
# Girişten Kaynaklar'a dek her "## X" bölümü (v6: Methods, Results, Discussion, Declarations; v5: Results, Discussion, Methods)
govde = md[md.index("## (Giriş"):md.index("## References")]
for blok in re.split(r"^## ", govde, flags=re.M)[2:]:
    ad, gov = blok.split("\n", 1)
    doc.append({"h1": ad.strip()})
    parcalar = re.split(r"^### ", gov, flags=re.M)
    doc += paragraflar(parcalar[0])
    for alt in parcalar[1:]:
        a2, g2 = alt.split("\n", 1)
        doc.append({"h2": a2.strip()})
        doc += paragraflar(g2)
doc.append({"h1": "References"})
ref = [l for l in bolum("## References", "## Figure legends").splitlines() if re.match(r"^\d+\. ", l)]
ref.sort(key=lambda l: int(l.split(".")[0]))
doc += [{"ref": runs(temiz_satir(re.sub(r"^\d+\. ", "", l)))} for l in ref]
doc.append({"h1": "Figures"})
for b in paragraflar(bolum("## Figure legends", "## Extended Data")):
    t = "".join(r["t"] for r in b.get("p", []))
    m = re.match(r"Fig\. (\d) \|", t)
    if m:
        yol = [f for f in os.listdir(SEK) if f.startswith(SEKIL[m.group(1)]) and f.endswith(".png") and "cms" not in f][0]
        w, h = png_boyut(os.path.join(SEK, yol))
        doc.append({"sayfa": True})
        doc.append({"resim": os.path.join(SEK, yol), "w": w, "h": h})
    doc.append(b)
doc.append({"sayfa": True})
doc.append({"h1": "Appendix" if "motor_taslak_v6" in TASLAK else "Extended Data"})
for b in paragraflar(bolum("## Extended Data", "## Supplementary Information")):
    t = "".join(r["t"] for r in b.get("p", []))
    if t.startswith("Extended Data Fig. 1"):
        yol = os.path.join(SEK, "ek_sekil1_tani.png")
        w, h = png_boyut(yol)
        doc.append({"resim": yol, "w": w, "h": h})
    doc.append(b)
doc.append({"sayfa": True})
doc.append({"h1": "Supplementary Information"})
si = bolum("## Supplementary Information", "## Görsel öğe durumu")
for blok in re.split(r"^### ", si, flags=re.M)[1:]:
    ad, gov = blok.split("\n", 1)
    doc.append({"h2": ad.strip()})
    for b in paragraflar(gov):
        t = "".join(r["t"] for r in b.get("p", []))
        m = re.match(r"Supplementary Fig\. (S\d) \|", t)
        if m:
            yol = [f for f in os.listdir(SEK) if f.startswith(EK_SEKIL[m.group(1)]) and f.endswith(".png")][0]
            w, h = png_boyut(os.path.join(SEK, yol))
            doc.append({"resim": os.path.join(SEK, yol), "w": w, "h": h})
        doc.append(b)
yazar_yil(doc)   # MNRAS (26 Kasım: dergi seçimi); Nature biçimi için numarala(doc)
kalan = [r["t"] for b in doc for r in (b.get("p") or b.get("ref") or []) if re.search(r"[çğıöşüİ]", r["t"])]
print("Türkçe kalıntı:", kalan[:5], file=sys.stderr)
json.dump(doc, open(sys.argv[1], "w", encoding="utf-8"), ensure_ascii=False)
print(len(doc), "blok", file=sys.stderr)
