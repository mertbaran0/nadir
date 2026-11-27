# Dava dosyası — yorum (10 Kasım 2026)

Tablo: `dava_dosyasi.md`. Bu yorum sonuçlar görüldükten sonra yazıldı; ön kayıtlı H5 ve eşikler değiştirilmedi.

## 1. Ön kayıtlı karar: H5 RED

Birini dışarıda bırakarak yapılan sınamada (LOO) sonuçlar şöyle:

| Ölçü | Sonuç | Ölçüt |
|---|---|---|
| "Gerçek" kararlarının kesinliği | 0.85 | ≥ 0.95 |
| "Gerçek" denen kesin yanlış (Y) sayısı | 8 / 129 | — |
| G'nin "gerçek" kararı alan oranı | 0.78 | ≥ 0.30 |
| G'den "yanlış" denen oranı | 0.03 | — |
| Y'den "yanlış" denen oranı | 0.81 | — |

Kesinlik ölçütü tutmadı. Dosya gerçekleri büyük ölçüde doğru yakalıyor ama bazen kesin yanlışlara da fazla güveniyor. **Ön kayıt gereği adaylara verilen kararlar yalnız keşif niteliğindedir ve bulgu olarak yazılmaz.**

## 2. Neden tutmadı (teşhis; sonuçtan sonra)

- **Aşırı güven.** 12 kanıtın hepsi dosyaya girdi. Grup içi ilişkileri |ρ| ≤ 0.5 çıktığı için hiçbiri elenmedi.
- **Zayıf kanıtlar da tam oy veriyor.** Bazı kanıtların gücü zayıf ya da hiç yok:
  - alfa_sapma: AUC 0.58
  - dchi2: AUC 0.50
  - negatif_dm_snr: AUC 0.50

  Bu zayıf kanıtlar, ağır kuyruklu dağılımlarda çekirdek yoğunluk kestiriminin ürettiği uç olabilirlik oranlarıyla sık sık ±log 20 sınırına dayanıyor. 12 kanıt üst üste toplanınca toplam log oran gerçek bilgiden çok daha büyük çıkıyor. Bu, naif Bayes birleştirmesinin bilinen zaafı.
- **Parmak izi beklendiği kadar ayırt etmedi.** alfa_sapma'nın zayıf çıkmasının olası nedeni şu: düşük S/N'de alt bant varışları az sayıda ve gürültülü, σ_α ise küçük tahmin ediliyor. Bu bir hipotez; incelenmedi.
- **Gerçekten güçlü olan kanıtlar:**
  - ham veride S/N (K1): AUC 0.95
  - ses teşhisi, yani resim benzerliği (K4): AUC 0.93
  - bant genişliği (K3): AUC 0.85
  - tek kanal payı (K5c): AUC 0.79
  - DM 0 oranı (K5a): AUC 0.76

## 3. Keşif niteliğinde: adaylar

**Otomatik dosya.** Kararlar şöyle dağılıyor: 16 gerçek, 8 bilinmiyor, 5 yanlış.

"Yanlış" denen 5 adayın 4'ü DM penceresinin dışında: 474, 537, 607 ve 458. Biri de dosya sonu kalıntısı (57644 5964.4 s). Bu, 13. daldaki doğrulamayla ve DM kümelenmesiyle uyumlu.

**Kör teşhis (kullanıcı, ayrı tanık).** Cevap anahtarını görmeden 79 resim işaretledi. İsabeti bilinen gruplarda ölçüldü:

| Kullanıcının cevabı | Bilinen gerçeklerde (25) | Bilinen yanlışlarda (25) | Olabilirlik oranı (+1 yumuşatma) |
|---|---|---|---|
| "darbe" | 23 | 2 | ~8 |
| "değil" | 0 | 15 | ~1/16 |
| "emin değilim" | 2 | 8 | ~1/3 |

Bu tanık otomatik dosyaya eklenince kararlar 17 gerçek, 7 bilinmiyor, 5 yanlış oluyor.

İki tanık büyük ölçüde aynı şeyi söylüyor:
- Otomatik dosyanın "yanlış" dediği 5 adayın hiçbirine kullanıcı "darbe" demedi.
- Otomatik dosyanın "gerçek" dediği 16 adayın 12'sine kullanıcı da "darbe" dedi.

Bu da keşif niteliğindedir. H5 tutmadığı için otomatik dosyanın olasılıkları fazla güvenli olabilir.

## 4. Doğru sonraki adım: dava dosyası v2, yeni ön kayıt ve ayrılmış sınav kümesiyle

Aynı G/Y kümesinde düzeltme yapıp yeniden ölçmek kendimizi kandırmak olur, çünkü bu kümenin sonuçları artık görüldü. Bunun yerine:

1. **Ayrılmış sınav kümesi.** Dava dosyasında hiç kullanılmamış iki grup var:
   - **G′:** svd_prizma taramasında S/N ≥ 6'da bulunan ama sınıflandırıcının reddettiği katalog darbeleri. Bunlar gerçek darbeler ve kullanılmadılar.
   - **Y′:** ters adayların bu dalda seçilmeyen kalanı. Toplam ~338 ters adayın 129'u kullanıldı.
2. **Aşırı güvene karşı düzeltmeler.** v2'de bu düzeltmeler önceden yazılacak:
   - Zayıf kanıtlar elenecek: LOO AUC'si 0.6'nın altında kalanlar.
   - log LR'ler basit toplanmayacak. Yerine G/Y'de öğrenilen bir lojistik birleştirme kullanılacak; böylece toplam ölçeklenmiş olur.
   - v2, G′/Y′'de H5 ile aynı ölçütle sınanacak.
3. **Kullanıcının kör teşhisi.** v2'nin sınavı geçip geçmediğini etkilemeyecek; ayrı bir tanık olarak raporlanacak.
