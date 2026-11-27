"""Kör teşhis sayfası (14. dal, dava dosyasının "ayrı tanığı"): G (katalogla eşleşen gerçek darbe, S/N ≤ 12), Y (ters
zaman kesin yanlışı, S/N ≤ 12) ve A (29 katalog dışı aday) dinamik tayfları karıştırılıp etiketsiz gösterilir; kullanıcı
her resme darbe / değil / emin değilim der. Cevap anahtarı ayrı dosyada (sayfada yok). Kullanıcının G ve Y'deki isabeti
sonra bir olabilirlik oranına çevrilir. Bağlı: gercek.inceleme (_img, svd_prizma), gercek.gorsel.
"""
from __future__ import annotations

import base64
import glob
import json
import os
import sys

if __package__ in (None, ""):
    sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import numpy as np

from gercek.gorsel import _png_bayt
from gercek.inceleme import _img
from moduller.rf.okuyucu import FilDosyasi

KOK = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CIKTI = os.path.join(KOK, "data", "gercek", "kor_teshis")
N_G, N_Y, SNR_UST, TOHUM = 25, 25, 12.0, 14


def sec(sonuc: list[dict], rng) -> list[dict]:
    g = [o for o in sonuc if o["grup"] == "katalog" and o["snr"] <= SNR_UST]
    y = [o for o in sonuc if o["grup"] == "ters" and o["snr"] <= SNR_UST]
    a = [o for o in sonuc if o["grup"] == "katalog_disi"]
    pick = lambda L, n: [L[i] for i in rng.choice(len(L), size=min(n, len(L)), replace=False)]
    ogeler = pick(g, N_G) + pick(y, N_Y) + a
    rng.shuffle(ogeler)
    return ogeler


def sayfa(ogeler: list[dict], yollar: dict) -> tuple[str, list[dict]]:
    dosya = {g: FilDosyasi(y) for g, y in yollar.items()}
    kart, anahtar = [], []
    for i, o in enumerate(ogeler, 1):
        yon = "ters" if o["grup"] == "ters" else "ileri"
        img = _img(dosya[o["gun"]], o["t_s"], o["dm"], o["w_ms"] / 1e3, yon, "svd_prizma")
        b64 = base64.b64encode(_png_bayt(img)).decode()
        kart.append(f'<div class="k"><div class="n">#{i}</div><img src="data:image/png;base64,{b64}">'
                    + "".join(f'<label><input type="radio" name="r{i}" value="{v}"> {t}</label>'
                              for v, t in (("d", "darbe"), ("y", "değil"), ("b", "emin değilim"))) + "</div>")
        anahtar.append({"no": i, "grup": o["grup"], "gun": o["gun"], "t_s": o["t_s"], "dm": o["dm"], "snr": o["snr"]})
    n = len(ogeler)
    html = f"""<!doctype html><html lang="tr"><head><meta charset="utf-8"><title>Kör teşhis</title>
<meta name="viewport" content="width=device-width,initial-scale=1">
<style>body{{font-family:sans-serif;margin:16px;background:#fafafa;color:#222}} .k{{display:inline-block;margin:8px;padding:8px;
background:#fff;border:1px solid #ccc;vertical-align:top;width:500px;max-width:95vw}} .k img{{width:100%;image-rendering:pixelated}}
.n{{font-weight:bold}} label{{margin-right:12px}} #cikti{{width:100%;height:80px}} .kilavuz img{{width:240px}}</style></head><body>
<h2>Kör teşhis — {n} resim</h2>
<p>Her resim bir aday: üstte frekans–zaman (dağılım düzeltilmiş), altta zaman serisi. Gerçek bir darbe ortada <b>dikey ince bir iz</b>
(bandın tamamında ya da bir kısmında) ve zaman serisinde tek bir tepe olarak görünür. Parazit genelde yatay çizgiler, geniş lekeler ya da
dağınık desen olur. Hangi resmin ne olduğu yazılmadı. İçgüdünüzle işaretleyin; emin değilseniz "emin değilim" deyin, bu da değerli.</p>
{''.join(kart)}
<h3>Bitince</h3><p><button onclick="topla()">Cevapları topla</button> — çıkan metni kopyalayıp Claude'a yapıştırın.</p>
<textarea id="cikti"></textarea>
<script>
function topla(){{var s=[];for(var i=1;i<={n};i++){{var r=document.querySelector('input[name=r'+i+']:checked');s.push(i+':'+(r?r.value:'-'));}}
document.getElementById('cikti').value=s.join(' ');}}
document.addEventListener('change',function(){{try{{var s={{}};document.querySelectorAll('input:checked').forEach(function(e){{s[e.name]=e.value;}});
localStorage.setItem('kor_teshis',JSON.stringify(s));}}catch(e){{}}}});
try{{var s=JSON.parse(localStorage.getItem('kor_teshis')||'{{}}');for(var k in s){{var e=document.querySelector('input[name='+k+'][value='+s[k]+']');if(e)e.checked=true;}}}}catch(e){{}}
</script></body></html>"""
    return html, anahtar


if __name__ == "__main__":
    s = json.load(open(os.path.join(KOK, "data", "gercek", "dogrulama_svd_prizma", "sonuc.json"), encoding="utf-8"))["sonuc"]
    yollar = {os.path.basename(y).split("_")[1]: y
              for y in glob.glob(os.path.join(KOK, "data", "gercek", "acik", "**", "*.fil"), recursive=True)}
    og = sec(s, np.random.default_rng(TOHUM))
    html, anahtar = sayfa(og, yollar)
    os.makedirs(CIKTI, exist_ok=True)
    with open(os.path.join(CIKTI, "kor_teshis.html"), "w", encoding="utf-8") as f:
        f.write(html)
    with open(os.path.join(CIKTI, "anahtar.json"), "w", encoding="utf-8") as f:
        json.dump(anahtar, f, ensure_ascii=False, indent=1)
    print(len(anahtar), "resim;", {g: sum(a["grup"] == g for a in anahtar) for g in ("katalog", "ters", "katalog_disi")})
