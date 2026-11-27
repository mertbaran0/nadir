# SVD prizma + sınıflandırıcı — yorum (10 Kasım 2026)

Tablo: `svd_siniflandirici.md`. Bu yorum sonuçlar görüldükten sonra yazıldı; ön kayıtlı hipotezler değiştirilmedi.

## 1. Ön kayıtlı karar: H3 ve H4 kabul

| Sistem | Saatte ≤ 1 yanlış alarmda bulunan / 133 |
|---|---|
| zdmf + sınıflandırıcı (önceki en iyi) | 80 (%60) |
| svd_prizma, yalnız S/N | 76 (%57) |
| **svd_prizma + sınıflandırıcı** | **93 (%70)** |

- **H3 kabul (p = 0.005):** 23 darbeyi yalnız bir sistem buldu. Bunların 18'ini yalnız svd + sınıflandırıcı, 5'ini yalnız zdmf + sınıflandırıcı buldu.
- **H4 kabul (p = 2e-4):** Sınıflandırıcı, SVD prizmanın üstüne de değer katıyor. Prizma ile sınıflandırıcı birbirini tamamlıyor.

**Eşiğin tutarlılığı.** İki günde de tutulan günün ters adaylarından seçilen eşiği yalnız 1'er ters aday aştı. Yani yanlış alarm hızı planlandığı gibi saatte ≤ 1.

## 2. Katalog dışı adaylar (keşif niteliğinde, hipotez)

29 katalog dışı aday var. Ters kontrole göre bunların ~2'sinin yanlış alarm olması beklenir.

Raporlama sınırı: tabloda gün başına en güçlü 15 aday listeleniyor. 57645'te 23 aday vardı, bu yüzden tabloda 21 satır görünüyor.

**DM kümelenmesi.** 29 adayın 15'i FRB'nin DM penceresinde (560–575).
- Aynı sınıflandırıcının ters adaylarında bu pencerenin payı %7.7. Buna göre beklenen sayı ~2.2.
- Binom kuyruk olasılığı P ≈ 5e-10.
- Bu, adayların önemli bir kısmının gerçek ama katalogda olmayan darbeler olduğuyla tutarlı. Kanıt değil; bu test sonuçlar görüldükten sonra seçildi.

**Parazit kör noktası kapandı görünüyor.** 10. dalda görsel incelemede "parazit benzeri" işaretlenen 9 adayın hiçbiri yok.

**Önceki adaylarla kesişme.** Önceki "darbe benzeri" ve "belirsiz" adayların çoğu yine burada: 57644 2852.3 s; 57645 3582.5, 3657.6, 1374.0, 2226.6 s.

**Şüpheli olanlar.** 57644 5964.4 s ve 5860.7 s dosya sonuna yakın.

## 3. Sınırlar

- Tek veri seti (iki gün). Sınıflandırıcı bir günde eğitilip öbür günde sınandı; iki yönlü çapraz sınama yapıldı, ama başka gözlem yok.
- Kesitte (5 s) SVD'nin kip sayısı, taramadaki ~10 s parçadan farklı olabilir. Ön kayıtta belirtildi.
- Katalog (Aggarwal ve ark. 2021) farklı bir hatla üretildi. "Katalog dışı" demek "yanlış" demek değil.

## 4. Sıradaki adım önerisi

29 katalog dışı adayı 9. dalın doğrulama zinciriyle (tam çözünürlük, alt bant, ampirik DM p) ve dinamik tayf galerisiyle sınamak.

Bu adayların bir kısmı gerçek çıkarsa, bunlar makalenin "sistem yeni darbe buldu" iddiasının adayları olur. Bağımsız doğrulama gerekir; örneğin Heimdall/PRESTO ile.
