# Alt proje 6 — Kovalarda FDR (46a) ve bilinmeyenden imzaya terfi (46b)

Tarih: 24 Kasım 2026. Ön kayıtlar: `docs/superpowers/specs/2026-11-23-kova-fdr-onkayit.md` (46a),
`docs/superpowers/specs/2026-11-23-terfi-onkayit.md` (46b). Çıktılar: `data/fikir/ozet_46a.json`, `data/terfi/ozet.json`,
`data/terfi/oneri.json`. Komutlar: `python araclar/p46a_degerlendir.py data/fikir/p44b`;
`python araclar/yerel_46b.py <kal|a|p1|b> 6`, `python araclar/p46b_degerlendir.py oneri|son`.

## 46a — Havuzlanmış konformal p ve kovalarda FDR (44b çıktıları üzerinde)

| Kapı | Ölçüt | Ölçülen | Sonuç |
|---|---|---|---|
| Q1 genel sıfır: herhangi bir K1/K2 | ≤ 0.10 | 0.00 (200 koşu) | T |
| Q2 FDR (36 sıfır + 4 gökyüzü) | ≤ 0.10 | 0.00 | T |
| Q3 güç | ≥ 0.80 | 0.873 | T |
| Q4 doğru şablon | ≥ 0.80 | 0.989 (698 bölge) | T |

Betimleyici: bölge başına p ile (havuzlamadan) BH gücü **0** — 80 dünyada en küçük p = 1/81, dört şablon düzeltmesiyle
≈ 0.05; BH bunu geçirmez. Havuzlama bu çözünürlük sorununu çözüyor. Bilinen türler K1'e düştü (1.00). Sıfır bölgelerin
havuzlanmış p dağılımı tekdüze değil (KS p = 0.002; p ≤ 0.05 oranı 0.04): yöntem muhafazakâr yönde sapıyor.

## 46b — Terfi kuralı

Kalibrasyon (80 sıfır gözlem, öneri verisinden ayrı): s0 = 27.06, d0 = 0.100 s. **d0 ızgaranın üst ucunda**: ızgaranın hiçbir
değerinde sıfır kampanyalarında öneri çıkmadı; gerçek sınır daha büyük olabilir (muhafazakâr ama ızgara dar seçilmiş).

A kampanyası: 30 gülümsemenin 27'si K4 (kitaplık açıklayamadı); 30 sıfırın 27'si de K4. Tek öneri: 26 gözlem, **26'sı
gülümseme** (saflık 1.00; K4 gülümsemelerin 26/27'si). İnsan onayı ön kayıt gereği otomatik verildi.

| Kapı | Ölçüt | Ölçülen | Sonuç |
|---|---|---|---|
| P1 sıfır kampanyalarında öneri | ≤ 0.10 | 0.00 (200 kampanya) | T |
| P2 öneri saflığı ≥ 0.8 ve K4 gülümsemelerin ≥ 0.5'i | — | 1.00 ve 26/27 | T |
| P3 B gülümsemelerinde T5 kabulü ≥ 0.8; sıfırda ≤ 0.10 | — | **0.75** (15/20); 0.05 | **X** |
| P4 bilinen/ters bölgelerde T5 kazancı < en iyi T1 | ≥ 0.9 | 1.00 | T |
| P5 korunum | ≤ 1e-9 | 8.9e-16 | T |

P3 tutmadı: kaçan 5 gülümsemede T5 p değerleri 0.06, 0.07, 0.19, 0.32, 0.57. Üçünde T5 kazancı tek yönlü süpürmenin (T1)
kazancından küçük; yani bu gözlemlerde terfi edilen ortalama biçim, tek darbenin gürültülü U'sunu T1'den iyi açıklamıyor.
Betimleyici: T5, ters süpürmelerin 3/20'sinde ayrıca kabul edildi (p ≈ 0.04–0.05), ama karar her durumda T1'de kaldı
(T1 kazancı ≈ 5 kat büyük); bilinenlerde T5 kabulü 0.

## Yorum (bulgu değil, yorum)

Zincir çalışıyor: kitaplık yeni türü açıklayamıyor → serbest izler bağımsız gözlemlerde tekrarlıyor → sıfır veride kalibre
kural tek, saf bir öneri çıkarıyor → önerilen şablon eski kararları bozmuyor. Zayıf halka şablonun kendisi: ayrı veride
gülümsemelerin %75'ini yakaladı (hedef %80). Olası neden (sınanmadı): ortalama biçim, ölçek dışı serbestlik vermiyor
(yalnız 0.7–1.4 ölçek, zaman); bu ayrı bir ön kayıt ister.

## Sınırlar

Yeni tür sentetik ve deney için tanımlandı. Sıfır kümeleri önyükleme kampanyalarında yeniden kullanıldı. d0 ızgara üst
ucunda. İnsan onayı otomatik.
