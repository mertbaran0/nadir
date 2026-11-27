# Öğrenen puanlayıcı gerçek veride (23. dal, yol haritası 6a)

Ön kayıt: `docs/superpowers/specs/2026-11-12-ogrenen-puanlayici-design.md` (yöntem → ön ölçüm → eşikler → asıl sınama). Kod: `gercek/ogrenen_puanlayici.py`, `cekirdek/puanlayici.py` (`BirlesikPuanlayici`). Veri: FRB 121102, iki gün; etiket: katalogla eşleşen ileri aday = gerçek, sıfır dünya adayı = yanlış. Modeller: `data/gercek/ogrenen/`.

## Ön ölçüm (57644, yalnız d1–d8; asıl sınamadan önce)

| Olumlu | Aday puanı | Model | Eşik | Bulunan / değerlendirme | ECE (üst %95) | d7–d8 BİLİNMİYOR |
|---|---|---|---|---|---|---|
| katalog | p_frb | mlp | 0.0000 | 17 / 25 | 0.019 (0.030) | 2 / 442 |
| katalog | bilinen_degil | mlp | 0.9627 | 18 / 25 | 0.019 (0.030) | 2 / 442 |
| katalog+ekleme | p_frb | mlp | 0.7833 | 18 / 25 | 0.027 (0.041) | 4 / 442 |
| katalog+ekleme | bilinen_degil | mlp | 0.8625 | 16 / 25 | 0.027 (0.041) | 4 / 442 |

S/N kuralı aynı kümede: 16 / 25 (eşik 7.70). Seçilen: **katalog, bilinen_degil**. Türetilen eşikler: R_min = 0.524, E_max = 0.030, U_max = 0.016.

## Asıl sınama (gün bazlı çapraz)

| Sınanan gün | Eğitim günü | Model | Eşik (puan) | Eşik (S/N) | Eşleşen aday | Öğrenen bulur | Kural bulur | Katalog dışı kabul (öğrenen / kural) | Kova: aday / bilinen / BİLİNMİYOR |
|---|---|---|---|---|---|---|---|---|---|
| 57644 | 57645 | lojistik | 0.9978 | 8.35 | 51 | 28 | 31 | 4 / 5 | 31 / 312 / 1 |
| 57645 | 57644 | mlp | 0.2105 | 9.26 | 75 | 63 | 34 | 28 / 1 | 87 / 235 / 4 |

Not: 57644 katı, ön ölçümde 57644 kataloğunun görülmüş olması nedeniyle tam temiz değildir; temiz kat 57645.

- **K1 — geri kazanım (saatte ≤ 1 yanlış alarm, B dünya eşiği):** öğrenen 91 / 133, kural (S/N) 65 / 133; yalnız öğrenen 33, yalnız kural 7, McNemar tek yönlü p = 2.11e-05; öğrenenin oranı 0.722 (payda 126 eşleşen aday; R_min 0.524) → **TUTTU**.
- **K2 — kalibrasyon:** ECE = 0.012 (n = 1517, olumlu 126; E_max 0.030) → **TUTTU**.
- **K3 — BİLİNMİYOR, C dünyalarında:** 3 / 1391 = 0.002 (U_max 0.016) → **TUTTU**.
- **K4 — yanlış alarm hızı kontrolde:** B 37 (0.97/saat), C 11 (0.86/saat), koşullu binom p = 0.868 → **TUTTU**.

## Yalnız rapor (karar yok, keşif)

- İleri adayların kovaları (iki gün): aday 118, bilinen 547, BİLİNMİYOR 5. Hiçbir aday silinmedi (her biri kova deposunda, geçmişiyle).
- BİLİNMİYOR oranı: katalogla eşleşen ileri adaylarda 3 / 126, katalog dışı ileri adaylarda 2 / 544.
- Katalog dışı kabul edilen ileri aday: 32; 25 tanesi DM 560–575'te. **Hipotez — doğrulanmadı.**
- Yan yana (keşif, aynı dünya eşiği düzeni): 15. dalın eklemelerle eğitilen sınıflandırıcısı 105 / 133.

| Gün | t (s) | DM | W (ms) | S/N | Puan | Kova |
|---|---|---|---|---|---|---|
| 57644 | 5964.38 | 472.8 | 1.3 | 6.9 | 1.000 | BILINMIYOR |
| 57645 | 4286.87 | 556.2 | 19.7 | 6.4 | 1.000 | BILINMIYOR |
| 57644 | 3503.89 | 564.6 | 13.1 | 8.8 | 1.000 | aday |
| 57644 | 2852.28 | 560.9 | 5.9 | 9.0 | 1.000 | aday |
| 57644 | 984.76 | 565.6 | 9.2 | 6.2 | 0.998 | aday |
| 57645 | 347.65 | 566.2 | 3.9 | 9.2 | 0.987 | aday |
| 57645 | 3214.26 | 566.2 | 3.9 | 8.5 | 0.975 | aday |
| 57645 | 1851.97 | 561.2 | 1.3 | 6.6 | 0.962 | aday |
| 57645 | 1060.42 | 569.5 | 3.9 | 6.4 | 0.954 | aday |
| 57645 | 3582.53 | 570.8 | 5.9 | 8.6 | 0.923 | aday |
| 57645 | 2475.91 | 566.5 | 1.3 | 6.7 | 0.916 | aday |
| 57645 | 3170.67 | 564.5 | 2.0 | 7.6 | 0.820 | aday |
| 57645 | 2004.31 | 564.8 | 3.9 | 6.4 | 0.818 | aday |
| 57645 | 2226.55 | 565.8 | 3.9 | 7.0 | 0.768 | aday |
| 57645 | 3408.38 | 567.5 | 3.9 | 7.1 | 0.744 | aday |
| 57645 | 3657.57 | 564.5 | 9.2 | 9.1 | 0.712 | aday |
| 57645 | 4434.24 | 560.8 | 3.9 | 6.9 | 0.692 | aday |
| 57645 | 1395.67 | 561.8 | 5.9 | 6.8 | 0.668 | aday |
| 57645 | 2317.41 | 509.4 | 13.1 | 7.0 | 0.638 | aday |
| 57645 | 2452.21 | 565.5 | 5.9 | 6.6 | 0.567 | aday |
| 57645 | 2553.43 | 578.5 | 2.6 | 6.7 | 0.554 | aday |
| 57645 | 1966.40 | 572.2 | 5.9 | 6.1 | 0.534 | aday |
| 57645 | 1278.10 | 560.5 | 9.2 | 8.2 | 0.494 | aday |
| 57645 | 931.81 | 572.2 | 1.3 | 6.5 | 0.489 | aday |
| 57645 | 4558.05 | 561.8 | 5.9 | 6.4 | 0.415 | aday |
| 57645 | 1373.98 | 564.5 | 2.0 | 7.5 | 0.384 | aday |
| 57645 | 127.92 | 567.2 | 5.9 | 7.4 | 0.345 | aday |
| 57645 | 3736.16 | 534.8 | 9.2 | 7.2 | 0.337 | aday |
| 57645 | 3895.32 | 569.2 | 2.6 | 6.7 | 0.335 | aday |
| 57645 | 4778.57 | 592.9 | 5.9 | 6.7 | 0.305 | aday |
| 57645 | 413.72 | 567.8 | 2.0 | 6.3 | 0.304 | aday |
| 57645 | 3462.05 | 532.1 | 1.3 | 6.7 | 0.270 | aday |

Yorum: aşağıdaki "Değerlendirme" bölümü sonuçlar görüldükten sonra yazıldı.

## Değerlendirme (sonuçlar görüldükten sonra yazıldı)

- **Ön kayıtlı dört sınamanın dördü de tuttu** (K1–K4). Eşikler ön ölçümden türetildi ve sonradan değiştirilmedi.
- **Kazanç tek günden geliyor.** Temiz kat (57645'i sına, 57644'le eğit): öğrenen 63, S/N kuralı 34. Öbür katta (57644'ü sına;
  ön ölçüm 57644 kataloğunu gördüğü için tam temiz değil) öğrenen 28, kural 31 — öğrenen **daha kötü**. Toplamdaki fark
  (91'e 65) bu yüzden iki günde tutarlı bir üstünlük değil; gün arası değişkenlik büyük ve iki gün az.
- **Katalog dışı kabul edilenler 57645'te çok** (öğrenen 28, kural 1). Aynı eşikte B/C dünyalarında yanlış alarm hızı tutarlı
  (K4), ama 19. dalın bulgusu ileri verinin yanlış hızının sıfır dünyalarınkinin ~5 katı olduğuydu; bu 28'in bir kısmı
  yanlış olabilir. 32 katalog dışı kabulün 25'i DM 560–575'te; bu bir **hipotezdir**, doğrulanmadı.
- **Kalibrasyon (K2) olumsuzların baskın olduğu kümede ölçüldü** (126 olumluya 1391 olumsuz). Düşük ECE çoğunlukla kolay
  olumsuzlardan gelir; olumlu sınıfın kalibrasyonunu tek başına göstermez (ön kayıtta önceden yazıldı).
- **BİLİNMİYOR (K3) dağılım içi kontrolde seyrek** (3 / 1391): açık küme sıradan yanlışları "bilinmiyor"a yığmıyor. Ama bu
  sınama açık kümenin gerçekten yeni bir türü yakaladığını göstermez; elimizde etiketli dağılım dışı gerçek örnek yok.
- **Önceki sınıflandırıcıdan iyi değil:** 15. dalın eklemelerle eğitilen sınıflandırıcısı aynı dünya eşiği düzeninde 105 / 133
  buluyordu (keşif). Katalogla eğitim (gün başına ~50–75 olumlu) bundan zayıf kaldı. Bu dalın katkısı yöntemsel: öğrenen
  puanlayıcı artık çekirdeğin `Scorer` arayüzünden, kural tabanlıyla birleşik, gerçek veride eğitilmiş ve kalibre edilmiş
  olasılıklarla kova kararı veriyor.
- **Kırılganlık:** katlar arasında seçilen model farklı (lojistik / MLP); ön ölçümde sıcaklık arama sınırına dayandı; eşik
  57644 katında 0.998, 57645 katında 0.21 — puanlar katlar arasında karşılaştırılabilir değil.
- **İşletim modeli** `data/gercek/ogrenen/model_tum.json` (iki günün tamamıyla) **sınanmadı**; çapraz sınamanın dışında.

---

## 26. dal — asimetrik yabancılık (ön kayıt Ek 1; kullanıcının önerisi, beyin fırtınası 9)

Sonuç dosyası: `data/gercek/ogrenen/asim_sonuc.json`; ön ölçüm `asim_on_olcum.json`. Kod: `cekirdek/ogrenme.py`
(`MahalanobisAcikKume.tavan`, `sinir_asimi`), `gercek/ogrenen_puanlayici.py` (`asimetrik_yap`, `asim_on_olcum`, `asim_sinama`).

**Ne değişti:** Açık küme uzaklığında yalnız "tayf_kesir"in artı yöndeki fazlası sayılmıyor. Model, özellikler, sınıflandırıcı
olasılıkları ve eşik yöntemi aynı; 23. dalın dondurulmuş kat modelleri yeniden eğitilmeden kullanıldı. Kuralsız çalıştırma 23.
dalın sayılarını birebir yeniden üretti (K1 91, K3 0.0022, K4 p = 0.87); eşikler değişmedi (0.998 / 0.210).

| Ölçüt (ön kayıtlı) | Sonuç | Karar |
|---|---|---|
| E1 güvenlik: C dünyalarında "aday"a dönen | 0 / 1391 (sınır ≤ 1) | TUTTU |
| E2 kayıp yok: bulunan katalog darbesi | 91 (≥ 91) | TUTTU |
| E3 K3 ve K4 korunur | ikisi de tutar | TUTTU |
| E4 amaç (betimleyici): S/N ≥ 40 darbede BİLİNMİYOR | 2 → 0 (n = 3) | — |

- Yaklaşık 3000 adayın (ileri + C) yalnız **2'sinin** kovası değişti: 57645'teki S/N 108 ve S/N 43 katalog darbeleri,
  BİLİNMİYOR → aday. Hiçbir gürültü/kontrol adayının kovası değişmedi.
- "Eğitim sınırı aşımı" bayrağı: katalog darbelerinde 12, katalog dışı ileri adaylarda 1, C dünyalarında 1 kez kalktı (bayrak
  kovayı değiştirmeden BİLİNMİYOR payını düşürdüğü durumlar da dahil).
- **Dürüstlük:** Ek 1 sorun görüldükten sonra yazıldı; E4 kanıt değil, amaçtır. Asıl kanıt E1–E3: değişiklik başka hiçbir
  kararı bozmadı. Parlak darbenin yan lobları (S/N ~6, farklı genişlik) canlı taramada BİLİNMİYOR kalıyor; bu beklenen.
- Kural benimsendi: canlı arayüzde varsayılan (`canli_puanlayici(asimetrik=True)`); kart "asimetrik kural olmasaydı
  BİLİNMİYOR payı X olurdu" diye gösterir.
- MATLAB çapraz doğrulaması: `matlab/ogrenen_dogrulama.m` asimetrik kısmı da hesaplar (tavan, U, dağılımlar, bayrak).
- **Ek 2 (MATLAB'ın yakaladığı hata):** "BİLİNMİYOR payı yalnız azalabilir" iddiası Mahalanobis'te ilişkili özellikler yüzünden
  yanlıştı (57644'te 2 adayda en çok +0.0014; kova etkilenmedi). Kural "uzaklık = min(kırpılmamış, kırpılmış)" olarak
  düzeltildi; sınama aynı ölçütlerle yeniden çalıştırıldı, sonuçlar değişmedi (E1 0 / 1391, E2 91, E3 tuttu, 2 kova değişti).
- **MATLAB çapraz doğrulaması GEÇTİ (Ek 2 sonrası; 12 Kasım 2026):** iki katta da olasılık, U, öğrenen ve birleşik dağılımda
  (kuralsız ve asimetrik) en büyük fark 3.1e-15; bayrak uyuşmayan 0 (bayraklı 10 ve 4); asimetrik U hiçbir adayda artmadı.
