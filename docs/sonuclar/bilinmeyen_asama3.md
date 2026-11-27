# Bilinmeyen dedektörü — Aşama 3: iki kademe + duyarlılık eğrisi (30. dal)

Ön kayıt: `docs/superpowers/specs/2026-11-12-bilinmeyen-asama3-design.md` (eşikler `fe51df4` ile 57645'ten önce dondu).
Kullanıcı kararı: "ikisini birlikte". Kod: `gercek/pencere.py` (DM −1000…+1000 DM–zaman kademesi), `gercek/pencere_disa.py`,
`gercek/bilinmeyen_a3_analiz.py`, `colab/bilinmeyen_a3_tek_hucre.py` (otokodlayıcı; Colab T4, kullanıcı çalıştırdı).
Sonuç dosyaları: `data/gercek/pencere/analiz_a3_57644.json`, `analiz_a3_57645.json`.

## Asıl sınama (57645, otokodlayıcı, iki kademe birleşik, S/N 30)

| Ölçüt | Sonuç | Karar |
|---|---|---|
| N1 kalibrasyon (p ≥ 0.01) | C'de eşik altı 3 / 0.8 saat; p = 0.016 | **TUTTU** (sınırda) |
| N3a bilinmeyen dört tür ≥ 0.523 | 54 / 160 = 0.34 | **TUTMADI** |
| N3b aramanın kaçırdığını daha çok yakalama (McNemar p < 0.05) | yalnız AE 28, yalnız arama 78 | **TUTMADI** |

**Ön kayda göre S/N 30 için "bilinmeyeni yakalar" iddiası yazılmaz.**

## Duyarlılık eğrisi (betimleyici; 40 ekleme / hücre; S/N 15 / 30 / 60 / 120)

| Tür | AE 57644 | AE 57645 | PCA 57645 | Arama 57644 | Arama 57645 |
|---|---|---|---|---|---|
| trombon | 0/21/40/40 | 0/3/40/40 | 0/2/40/40 | 40/40/40/40 | 40/40/40/40 |
| dizi | 2/10/35/40 | 0/1/36/40 | 0/3/39/40 | 38/40/40/40 | 40/40/40/40 |
| **ters** | 0/25/**40**/40 | 0/10/**40**/40 | 0/1/**40**/40 | 0/0/**4**/32 | 0/2/**2**/33 |
| **ton** | 11/40/40/40 | 1/40/40/40 | 0/40/40/40 | 3/10/39/35 | 2/22/39/39 |
| bilinen | 1/8/40/40 | 0/1/40/40 | 0/0/40/40 | 40/40/40/40 | 40/40/40/40 |

## Okuma

- **Sınır parlaklık S/N ~30–60 arasında.** S/N 60'ta iki kademeli dedektör (AE ya da PCA) beş türün dördünde 36–40/40'a çıkıyor;
  S/N 30'da çoğu türde sınırın altında, ve günden güne (57644 → 57645) belirgin oynuyor (trombon 21 → 3, ters 25 → 10).
- **Aramanın göremediğini görüyor — ama yalnız yeterince parlaksa:** ters süpürmede S/N 60'ta dedektör iki günde de 40/40,
  klasik arama 4/40 ve 2/40; S/N 120'de bile arama 32–33/40. Ton S/N 30'da 40/40 (arama 10–22/40). Bu sonuç iki günde tutarlı,
  ama S/N 60'a ölçütü sonradan kaydırmak kurala aykırı olacağından **betimleyici** olarak raporlanır; doğrulayıcı kullanımı yeni
  bir ön kayıtla (S/N 60) ve yeni veride yapılmalıdır.
- **Dağılmış darbelerde klasik arama üstün** (trombon, dizi, bilinen: S/N 15'te bile 38–40/40): dedektör aramanın yerine değil,
  yanına konmalı — iki yöntem birbirini tamamlıyor.
- **İki kademe gerekli:** ham kademe tek başına (Aşama 2) neredeyse hiçbir şey görmüyordu; DM–zaman kademesi (negatif DM dahil)
  duyarlılığı getirdi. Otokodlayıcı S/N 30'da PCA'dan iyi (57644: 96 vs 21 / 160), S/N 60'ta ikisi benzer.
- Ek gözlem (keşif): 57645 ileri verisinin 2079 penceresinden 11'i, katalog pencerelerinin 5 / 77'si saatte ≤ 1 eşiğinin
  altında kaldı; incelenmedi.
