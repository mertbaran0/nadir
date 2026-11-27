# Dava dosyası v2 — yorum (10 Kasım 2026)

Tablo: `dava_dosyasi_v2.md`. Bu yorum sonuçlar görüldükten sonra yazıldı; ön kayıtlı H6 ve eşikler değiştirilmedi.

## 1. Ön kayıtlı karar: H6 RED (bu kez ters yönde)

v2 aşırı güveni düzeltti ama fazla temkinli oldu:

- **Kesin yanlışlar (Y′):** 209 kesin yanlışın **hiçbirine** "gerçek" demedi (0/209). Bu oranın %95 üst sınırı ≈ %1.4. Dengeli kesinlik 1.00 çıktı, ölçüt sağlandı.
- **Gerçekler (G′):** 33 "zor" gerçek darbenin yalnız 5'ine (%15) "gerçek" dedi. Ölçüt ≥ %30 olduğu için **tutmadı**.

Aynı ayrılmış kümede v1 (naif toplam) şunu verdi:
- TPR 0.61, FPR 7/209.
- Dengeli kesinlik **0.948**, ölçüt 0.95'in hemen altı.

Yani v1 aşırı güvenli, v2 aşırı temkinli. İkisi de ön kayıtlı ölçütü ters yönlerden kıl payı kaçırdı.

## 2. Bu ne demek

- **Ölçülebilen sınır.** Mevcut kanıtlarla tek tek adaylar için iki şeyi aynı anda sağlamak sınırda: "%95 kesinlik" ve "zor gerçeklerin en az %30'unu bulma". Bu, dürüstçe ölçülmüş bir sınırdır.
- **Öğrenilen ağırlıklar.** v2'nin lojistik ağırlıkları, hangi kanıtların gerçekten iş gördüğünü öğrendi:
  - Resim benzerliği (ses teşhisi, K4): +1.23.
  - Ham veride S/N (kesilmemiş kayıt, K1): +0.91.
  - Diğerlerinin katkısı küçük.
- **Sınav kümesi harcandı.** Bu ayrılmış küme artık kullanıldı. Üçüncü bir sürümü aynı kümede denemek, v1'in hatasını tekrarlamak olur. Bu yüzden **yeni sürüm denemeyi burada durduruyorum**. Yeni bir sınav ancak yeni, kullanılmamış kontrollerle yapılabilir; örneğin başka bir gözlem günü.

## 3. Adaylar (keşif niteliğinde, ama bir ölçüm dayanağı var)

v2'nin "gerçek" dediği 5 aday:

| Aday | Kullanıcının kör teşhisi | v1 |
|---|---|---|
| 57645 t = 3657.57 s | darbe | gerçek |
| 57644 t = 4078.74 s (DM 594.9) | emin değilim | gerçek |
| 57645 t = 347.65 s | darbe | gerçek |
| 57645 t = 1565.99 s (DM 582.9) | darbe | gerçek |
| 57645 t = 3214.26 s | darbe | gerçek |

Değerlendirme:
- **Ölçüm dayanağı.** v2 aynı kuralla 209 kesin yanlışın hiçbirine "gerçek" demedi. Bu, ayrılmış kümede ön kayıtlı biçimde ölçülmüş bir sayıdır.
- **Neden yine de bulgu değil.** H6'nın ikinci koşulu tutmadığı için bu 5 aday için "doğrulandı" denmez.
- **Makale için doğru ifade:** "Ayrılmış kontrol kümesinde 0/209 yanlış alarm veren temkinli birleştirme, katalogda olmayan 5 adayı gerçek olarak sınıflandırdı; dört bağımsız tanık (v1, v2, kör insan teşhisi, DM kümelenmesi) bu adaylarda büyük ölçüde uyuşuyor. Tek tek kesinlik iddiası için bağımsız arama aracıyla doğrulama gerekir."
- **DM'leri pencerenin dışında olan iki aday.** 4078.74 (DM 594.9) ve 1565.99 (DM 582.9) DM penceresi 560–575'in dışında. FRB 121102'nin bilinen DM'si ~560; karmaşık yapılı darbelerde S/N'yi en büyük yapan DM birkaç birim kayabilir. Ama +30 büyük bir sapma ve dikkat gerektirir.

## 4. Sonuç ve öneri

Dava dosyası çalışmasının kalıcı kazanımları:
1. Kanıtların gücünü ölçme yöntemi (AUC tablosu). Hangi kanıtın işe yaradığını gösteriyor.
2. Kör insan teşhisinin kalibre edilmesi: gerçek 23/25, yanlış 2/25.
3. Birleştirmenin hem aşırı güven hem aşırı temkin yönündeki sınırının ölçülmesi.

Tek tek kesinlik için sıradaki doğal adım bağımsız tanıktır: farklı bir arama aracı (Heimdall/PRESTO, Colab üzerinden). Bu, kullanıcının "bağımsız tanık; birlik olmasınlar" fikrinin kalan parçasıdır.
