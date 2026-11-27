# Donmuş hat yeni bir teleskopta: Lovell, FRB 121102 (28. dal)

Ön kayıt: `docs/superpowers/specs/2026-11-12-lovell-dogrulama-design.md` (eşikler `b585d90` ile asıl sınamadan önce dondu).
Kod: `gercek/lovell.py`, `gercek/lovell_deney.py`. Veri: Rajwade ve ark. 2020, Zenodo 10.5281/zenodo.3974768 (CC-BY-4.0).
Sonuç dosyaları: `data/lovell/sonuc/on_olcum.json`, `sonuc.json`.

**Bu, projenin ilk "hiç bakılmamış veri" sınamasıdır:** aynı kaynak (FRB 20121102A), başka teleskop (Jodrell Bank Lovell 76 m),
başka arka uç, başka yıllar (MJD 57473–57826), bilinen cevap başka bir ekibin listesinden (32 darbe). Hat `hat-v2`; yalnız
alete bağımsız ön uç (normalleştirme, SVD prizma, tek darbe araması, sıfır dünyalar, kimlik). Öğrenen modeller kullanılmadı.

## Uyarlama (yalnız başlıktan, ön kayıttaki kurallarla)

60 s'lik 31 kesit; 256 µs → seyreltme 3 (0.768 ms); 672 kanal → 56, 800 kanal → 50 (komşu ortalama). Ön ölçüm: ilk 8 dosya;
sınama: kalan 23 dosya (24 darbe).

## Ön kayıtlı sınamalar

| Ölçüt | Sonuç | Karar |
|---|---|---|
| Eşik (ön ölçüm, d1–d20, saatte ≤ 1 yanlış alarm) | S/N 8.58 | — |
| **L1** geri bulma ≥ 0.306 | **13 / 24 = 0.54** | **TUTTU** |
| (karşılaştırma) SVD prizmasız hat | 10 / 24; McNemar tek yönlü p = 0.19 | fark anlamlı değil |
| **L2** kalibrasyon taşınıyor (p ≥ 0.01) | d21–d24'te eşik üstü 7 / 1.53 saat (4.6 / saat); ön ölçümde 2 / 2.67 saat (0.75 / saat); p = 0.014 | **TUTTU (sınırda)** |
| L3 kimlik (betimleyici) | listede olmayan eşik üstü ileri aday: K'de 0, Y'de 2 (5.2 / saat); dünyalarda Y hızı 2.6 / saat; K'de beklenen yanlış ~1.0 | — |
| L4 yeni darbe adayı (keşif) | yok | — |

## Okuma

- **Ön uç başka bir teleskopta çalışıyor.** Hiç ayar yapılmadan, yalnız başlıktan türetilen kurallarla, bağımsız bir ekibin
  bulduğu darbelerin yarıdan fazlası saatte ~1 yanlış alarm düzeyinde bulundu; ön kayıtlı alt sınır (0.31) aşıldı.
- **Kalibrasyon sınırda taşındı.** Sınama kümesinin kontrol dünyalarındaki yanlış hız (4.6 / saat) ön ölçümdekinin (0.75)
  ~6 katı; p = 0.014 ile eşiğin (0.01) hemen üstünde. Ön ölçüm yalnız 2.67 saat ve 2 olaya dayanıyordu; kestirim kaba.
  Arecibo'daki gibi (19. dal) burada da tek bir kısa ölçüme dayanan kalibrasyonun iyimser olabileceği görülüyor.
- **Yeni darbe iddiası yok.** Kimlik penceresinde listede olmayan eşik üstü aday çıkmadı (beklenen yanlış ~1).
- **SVD prizmanın katkısı burada küçük ve anlamsız** (13'e 10). Arecibo'daki büyük kazanç (296'ya 51) bu kayıtta görülmedi;
  muhtemelen bu kesitlerde Arecibo'daki ortak zemin yok — hipotez.

## Kaçan darbeler (KEŞİF; ölçütlere dokunulmadı)

Sınamada hiç aday olarak görünmeyen 8 darbe için aynı dosyalar S/N ≥ 5 ile yeniden tarandı:
- **7'si listedeki zamanla 2–9 ms içinde örtüşen bir aday olarak var**, S/N 5.4–5.9 (eşiğin hemen altında); DM'leri 556–570
  (kaynağın kimliği), biri 629. Yani zaman tanımımız Lovell'inkiyle uyumlu ve bu darbeler gerçekten zayıf.
- 1'i (57771_81394 …_000024, t = 3.27 s) S/N ≥ 5'te de yok.
- Olası neden (hipotez): uyarlama kuralı 5 (672 → 56 kanal) kanalları 6 MHz'e genişletti; DM 565'te 1.4 GHz civarında kanal içi
  dağılma ~8 ms ve ms ölçekli darbeleri yayıyor. Bu kural sonuç görülmeden konmuştu; etkisi ayrı bir ön kayıtla (tam kanal ya da
  daha az ortalama) sınanabilir.

## Sınırlar

- Örneklem küçük: 24 darbe, 0.38 saat ileri veri. L1'in alt sınırı 8 darbelik ön ölçümden geldiği için gevşek.
- Kesitler Lovell'in bulduğu darbelerin çevresinden alındı; bu, listedeki darbeler için seçilim yanlılığıdır ama yanlış alarm
  ölçümünü etkilemez.

---

## Ek 1 — Dağılma sınırlı kanal kuralı (kanal ortalaması yok) — SONUÇ

Ön kayıt: aynı belge, "Ek 1" (`2b4301d`); ön ölçüm eşikleri asıl sınamadan önce otomatik dondu (`a874138`). Sonuç dosyaları:
`data/lovell/sonuc_ek1/on_olcum.json`, `sonuc.json`. İlk sınamanın sonucu (13 / 24) değiştirilmeden yukarıda duruyor.

| Ölçüt (ön kayıtlı) | Sonuç | Karar |
|---|---|---|
| Ön ölçüm (ilk 8 dosya) | eşik S/N 8.58; geri bulma 6 / 8; sıfır dünyalarda S/N ≥ 6 aday 131 (ilk sınamada 569) | — |
| **E1** yeni kural ilk sınamadan çok bulur (McNemar tek yönlü, p < 0.05) | **19 vs 13**; yalnız yeni 6, yalnız ilk 0; **p = 0.016** | **TUTTU** |
| **E2** geri bulma ≥ 0.409 | **19 / 24 = 0.79** | **TUTTU** |
| **E3** kalibrasyon taşınıyor (p ≥ 0.01) | C 3 / 1.53 saat (1.96 / saat), ön ölçüm 0.75 / saat; **p = 0.36** | **TUTTU** |
| (karşılaştırma) SVD prizmasız hat | 6 / 24; McNemar p = 1.2 × 10⁻⁴ | prizma belirgin katkı veriyor |
| L3/L4 | kimlik penceresinde listede olmayan eşik üstü aday 0, yan bantta 0; yeni darbe adayı yok | — |

**Okuma.** İlk sınamadaki kayıp, kanal ortalamasının (672 → 56) yarattığı kanal içi dağılmadan geliyordu: tam çözünürlükte
darbelerin S/N'leri belirgin yükseldi (ör. 34.7 → 55.3, 73.3 → 108.9), kaçan 11 darbenin 6'sı bulundu, sıfır dünyalardaki yanlış
adaylar dörtte birine indi ve kalibrasyon yeni alete rahatça taşındı. SVD prizmanın katkısı da ancak tam çözünürlükte görünür oldu
(19'a 6). **Dürüstlük:** Ek 1 ilk sonucu gördükten sonra yazıldı; kural fizikten (kanal içi dağılma ≤ 2 × örnekleme) ve veriye
bakmadan türetildi, ölçütler önceden donduruldu. Hesap süresi: ön ölçüm 168 dk, asıl sınama ~2.5 saat (bu bilgisayarda).
