# 19. Dal — Kimlik ekseni ve yan bantlar: ileri verinin kendi yanılma hızı (yöntem ön kaydı)

Tarih: 12 Kasım 2026 · Dal: `dal-19-kimlik-yan-bant` · Kaynak: beyin fırtınası 6 (kullanıcının "kimlik" fikri).

## Durum ve dürüstlük notu

Bu yöntem, FRB 121102'nin iki gününde bir sorun (ileri verideki fazla yanlış alarm) görüldükten SONRA tasarlandı. Bu yüzden:
- Bu iki gündeki uygulaması **keşif niteliğindedir**.
- Aşağıdaki sabitler ve karar kuralı, yöntemin **yeni ve bakılmamış bir gözlemde** doğrulayıcı olarak kullanılacağı biçimiyle dondurulmuştur.

Sabitler, iki günün katalog dışı adaylarına yeniden bakılmadan, yalnız bilinen iki olguyla seçildi:
1. Katalogla eşleşen darbelerin DM dağılımı: 119 darbenin 118'i 540–600 aralığında.
2. Arama aralığı 450–650; aday kuralı sınırlara 2'den yakın olanları dışlar.

## Tanımlar (sabit)

- **Kimlik ekseni:** adayın DM'i. **Kimlik bölgesi:** K = [540, 600] pc/cm³.
- **Yan bantlar:** Y = [455, 530] ∪ [610, 645]. K'nin iki yanında 10 birimlik bir koruma payı bırakılır.
- **Sızıntı:** gerçek darbelerin Y'ye düşme oranı ℓ, katalogla eşleşen adaylardan ölçülür (bugün 0/119 Y'de, 1/119 K dışında). Y'deki beklenen gerçek sayısı ℓ·N_K; raporlanır, düzeltmede kullanılmaz.
- **Taşıma oranı:** r = (aynı eşiği aşan sıfır dünya adaylarından K'de olanlar) / (Y'de olanlar). Kalibrasyon dünyalarında (B ∪ C) iki gün birlikte ölçülür; düz dağılım varsayılmaz.
- **İleri verinin beklenen yanlışı:**
  - K'de beklenen yanlış: μ_K = r · N_ileri(Y).
  - Tüm DM aralığında saatlik yanlış hızı: (N_ileri(Y) + μ_K) / T. Sıfır dünya hızıyla karşılaştırılır.
  - Belirsizlik: N_ileri(Y) için Poisson %90 sınırları.
- **Aday başına yan bant q değeri** (K'deki her aday için, puanı s):
  - μ_K(≥ s) = r · N_ileri(Y, puan ≥ s).
  - q(s) = min_{s' ≤ s} μ_K(≥ s') / N_ileri(K, puan ≥ s').
  - Paydada K'deki tüm kabul edilmiş adaylar (katalogdakiler dahil) sayılır; hesap ayrıca yalnız katalog dışı adaylarla da raporlanır.

## Karar kuralı (yeni veride uygulanacak; ön kayıtlı)

1. **Yanılma ölçümü:** ileri verinin yan bant yanlış hızı, sıfır dünya hızıyla Poisson testinde karşılaştırılır. Çift yönlü p < 0.01 ise sıfır dünya hızı o veride geçersiz sayılır ve aday anlamlılığı yalnız yan bant q'suyla verilir.
2. **Destekli aday:** yan bant q ≤ 0.05 olan, K içindeki katalog dışı adaylar "destekli" sayılır. Yine de bağımsız doğrulama olmadan "keşif" denmez.

## Bu iki günde (keşif niteliğinde) raporlanacaklar

r, N_ileri(Y), μ_K, saatlik yanlış hızı (sıfır dünyayla oranı), yan bant q ≤ 0.05 olan katalog dışı aday sayısı ve listesi, Hewitt listesiyle çakışanları.

## Dosyalar

- `gercek/yan_bant.py`; testler önce: `testler/gercek/test_yan_bant.py`.
- Sonuç: `docs/sonuclar/yan_bant.md`.
