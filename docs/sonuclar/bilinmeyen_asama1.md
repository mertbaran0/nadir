# Bilinmeyen dedektörü — Aşama 1 (PCA temel çizgi; 30. dal)

Ön kayıt: `docs/superpowers/specs/2026-11-12-bilinmeyen-asama1-design.md` (eşikler `583cea5` ile 57645'ten önce dondu).
Tasarım: kullanıcının "doğal katil hücre" fikri (beyin fırtınası 10). Kod: `cekirdek/bilinmeyen.py`, `gercek/bilinmeyen_tur.py`,
`gercek/bilinmeyen_deney.py`. Sonuç dosyaları: `data/gercek/bilinmeyen/olcum_*_r*.json`.

## Ne yapıldı

Normal model (PCA, 300 bileşen) YALNIZ sıfır dünyaların aday görüntüleriyle (2 × 64 × 64) eğitildi; B dünyalarıyla saatte ≤ 1
yanlış alarm eşiği; C dünyaları denetim. Eğitimde hiç olmayan dört tür (trombon, periyodik dizi, ters süpürme, kayan ton) ve
karşılaştırma için bilinen dağılmış darbe, C dünyası kesitlerine eşleşik süzgeç S/N 15 ile eklendi (tür başına 40).

- Ön ölçüm 1 (57644, küresel puanlar): **yetersiz** — bilinmeyen türlerden 3 / 160. Asıl sınama çalıştırılmadı.
- Revizyon 1 (kullanıcının "kalıntı ısı haritası" fikri: en tuhaf yerel bölge puanı): 57644'te ön ölçüm, 57645'te asıl sınama.

## Asıl sınama (57645, Revizyon 1)

| Ölçüt | Sonuç | Karar |
|---|---|---|
| N1 kalibrasyon | B 0.98 / saat, C 1.14 / saat; p = 0.82 | **TUTTU** |
| N2 katalog darbeleri (≥ 0.020) | 2 / 75 = 0.027 | TUTTU (çıta çok düşük; anlamlı bir başarı değil) |
| N3a bilinmeyen türler (≥ 0.212) | 43 / 160 = 0.269 | **TUTTU** |
| N3b klasik aramanın kaçırdığını yakalama (McNemar p < 0.05) | yalnız NK 3, yalnız arama 17; p ≈ 1.0 | **TUTMADI** |

| Tür | NK | Klasik arama |
|---|---|---|
| trombon | 39 / 40 | 40 / 40 |
| periyodik dizi | 2 / 40 | 17 / 40 |
| ters süpürme | 1 / 40 | 0 / 40 |
| kayan ton | 1 / 40 | 0 / 40 |
| bilinen dağılmış darbe | 31 / 40 | 40 / 40 |

**Ön kayda göre "bilinmeyeni yakalar" iddiası YAZILMAZ** (N3b tutmadı).

## Okuma

- Yerel kalıntı puanı (Revizyon 1) işe yarıyor: pencereye giren türlerde (trombon 39/40, bilinen 31/40) yakalama 0'dan
  ~%80–100'e çıktı. Kalibrasyon iki günde de tuttu.
- **Darboğaz temsil:** aday görüntüleri FRB'ye göre kurulmuş (tek kısa darbe, DM 565'te hizalı, ~84 ms pencere). Uzun (ton,
  dizi) ve ters süpürmeli sinyaller görüntüye hiç girmiyor; sistem göremediğini yakalayamaz. Klasik aramanın da kaçırdığı iki
  tür (ters, ton) burada da kaçtı: insanın ve aramanın kaçırdığını yakalamak için önce **görebilmek** gerekiyor.
- Katalog darbelerinin "normal değil" bulunma oranı çok düşük (2/75): aday görüntüleri satır satır ölçeklendiği ve normal model
  zaten "aramanın en güçlü tepesi" görüntülerini öğrendiği için gerçek darbeler normal görünüyor olabilir — hipotez.

## Sonraki adım (Aşama 2; tasarım belgesinde)

Sinyal türü varsaymayan temsil: dağıtılmamış (dedisperse edilmemiş) ham dinamik tayf pencereleri, birden çok zaman ölçeği
(ör. 0.1, 0.5, 2 s), ayrıca birkaç DM'de (ters dahil) hizalanmış kopyalar; evrişimli otokodlayıcı (Colab) + yerel kalıntı puanı;
aynı N1–N3 ölçütleri. PCA Revizyon 1 karşılaştırma için temel çizgi olarak kalır.
