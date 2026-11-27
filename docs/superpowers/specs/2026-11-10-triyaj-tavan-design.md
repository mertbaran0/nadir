# Triyaj yöneticisi — tavan ölçümü (ön kayıt)

Tarih: 10 Kasım 2026 · Dal: `dal-15-sifir-dunyalar` · Kaynak: beyin fırtınası 4 (`docs/beyin-firtinalari.md`; kullanıcının triyaj fikri).

Bu belge, sıfır dünyaların hiçbir analiz sonucu görülmeden ÖNCE commit edildi (taramalar sürüyor).

## Soru

Yanlış alarm bütçesini zaman parçalarının riskine göre dağıtan bir yönetici, tek küresel eşiğe göre **en fazla** ne kadar kazanabilir? Bu bir üst sınır ölçümüdür: kazanç küçükse yönetici kurulmaz.

## Ölçüm

Sınıflandırıcı: 15. dalın "yeni" sınıflandırıcısı (öbür günün A dünyalarıyla eğitilmiş). Gün başına:

1. **Parça:** 8 saniyelik zaman dilimleri.
2. **Risk:** parçanın B ∪ C dünyalarındaki (16 dünya, maskeli) aday sayısı.
3. **Sınıf:** parçalar riske göre sıralanır. En riskli %5 kırmızı, sonraki %15 sarı, kalan %80 yeşil.
4. **Bütçe:** B ∪ C'de saatte ≤ 1 yanlış alarm; yani izin verilen toplam aşım sayısı ⌊T_BC⌋.
5. **Taban:** tek küresel eşik (aynı bütçe).
6. **Kâhin:** sınıf başına ayrı eşik. Üç sınıfın izinli aşım sayıları toplamı bütçeyi geçmeyecek biçimde, katalogdan bulunan darbe sayısını en çok yapan dağıtım seçilir.
7. Bulunan darbe: ileri adaylar katalogla bir kez eşleştirilir (±50 ms); eşleşen aday kendi sınıfının eşiğini aşarsa darbe bulunmuş sayılır. Taban da aynı eşleştirmeyle sayılır.

**Neden üst sınır:** risk, yanlış alarmın sayıldığı aynı dünyalardan hesaplanıyor ve eşikler doğrudan katalogla seçiliyor. Gerçek bir yönetici bunların ikisini de yapamaz.

## Karar kuralı (önceden yazılı)

- Kâhinin kazancı (iki gün toplamı) **≥ 5 darbe** ise: triyaj yöneticisi için ayrı, taze dünyalarla ön kayıtlı bir deney tasarlanır.
- Kazanç < 5 ise: triyaj yöneticisi bu veride kurulmaz; sonuç olumsuz bulgu olarak yazılır.

Yalnız raporlanır: sınıf başına parça sayısı, sınıf başına yanlış alarm payı (küresel eşiği aşan B ∪ C adayları), gün başına kazanç.

## Dosyalar

- `gercek/triyaj_tavan.py`, `testler/gercek/test_triyaj_tavan.py` (önce test).
- Sonuç: `docs/sonuclar/triyaj_tavan.md`.
