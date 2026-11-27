# 67. Dal (E4) — Yayımlanabilir CNN ağırlıkları (raporlama notu, sonuçtan önce)

Tarih: 26 Kasım 2026. **Donmuş ağırlıklarla Arecibo puanları hesaplanmadan yazıldı.** Bu bir kapı değildir (ön kayıt sayımına
girmez); ne raporlanacağını önceden sabitler.

## Durum

18. dalın Arecibo ağları (manşet 119/133) Colab oturumunda eğitilip puanlandı; ağırlıkları kaydedilmedi. 40. dalda aynı
tarifle (tohum 18) yeniden eğitilen gün modelleri Drive'a kaydedildi (`ag_arecibo_57644.pt`, `ag_arecibo_57645.pt`) ve
Lovell'e donmuş olarak taşınan ağlar bunlardır (24/24). `ag_lovell_B.pt` Lovell'de yeniden eğitimdir (8/24).

## Yapılacak

`colab/agirlik_e4.py` (kullanıcı, Colab): `.pt` → pickle'siz `.npz` + SHA-256; Arecibo adayları bu donmuş ağırlıklarla gün
bazında çapraz puanlanır. Bilgisayarda `gercek/agirlik_e4.py` 18. dalın protokolüyle (gün eşiği, katalog, S5) değerlendirir.

## Raporlama kuralı

- Makalede manşet 119/133 kalır (ön kayıtlı koşu). Code availability'ye: yayımlanan ağırlıklar, aynı tarifle eğitilmiş Lovell
  aktarımı ağları; bunlarla Arecibo'da bulunan sayı (X/133) ve S5 sonucu, ne çıkarsa yazılır.
- X ile 119 arasındaki fark GPU eğitiminin belirlenimsizliğine bağlanır ve olduğu gibi raporlanır; hiçbir eşik değişmez.
- Ağırlıklar ve SHA-256 Zenodo'ya konur; depoda yalnız SHA-256 listesi.
