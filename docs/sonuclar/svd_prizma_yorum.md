# SVD prizma — yorum (10 Kasım 2026)

Tablo: `svd_prizma.md`. Bu yorum sonuçlar görüldükten sonra yazıldı; ön kayıtlı hipotezler ve eşikler değiştirilmedi.

## 1. Ön kayıtlı karar

**H1 kabul edildi.** Aynı yanlış alarm hızında (saatte ≤ 1) svd_prizma, eklenen 400 darbenin 296'sını buldu; zdmf yalnız 51'ini buldu.
- Eşleştirilmiş McNemar testi: p ≈ 2e-74.
- %50 bulma S/N'si zdmf'de 17.5, svd_prizma'da 7.6. Yani svd_prizma, zdmf'nin bulabildiğinin ~2.3 kat daha zayıfını yakalıyor.

**H2 reddedildi.** svd_zdmf zinciri daha az darbe buldu (265/400, S/N50 8.3). Ön kayıttaki kural gereği daha basit olan svd_prizma tercih edilir. ZDMF'yi SVD'nin arkasına eklemek fayda getirmiyor, darbenin bir kısmını da siliyor.

## 2. Ek gözlemler (yalnız raporlanır)

**Eşik kararlılığı.** Eşiği her gün için ayrı hesaplayınca:
- svd_prizma'da iki günün eşikleri birbirine yakın: 8.2 / 9.0.
- zdmf'de iki gün çok farklı: 22.3 / 15.2.

SVD prizmanın yanlış alarm davranışı günden güne daha kararlı. Bu, eşiğin başka gözlemlere taşınabilmesi için önemli. Yine de bu yalnız iki güne dayanan bir gözlem.

**Katalogla tutarlılık.** Bu sonuç katalog kıyasıyla (11. dal: eşikte 76'ya karşı 8) aynı yönde. Ancak bu sınav katalogdan bağımsız ve önceden kaydedilmişti.

**Bilinen bedel.** 11. dalın S/N 15 eklemelerinde svd_prizma darbe S/N'sinin ~%2'sini kaybediyordu. Eşik ~2.3 kat düştüğü için bu kayıp burada önemsiz kalıyor.

## 3. Sınırlar

**İdeal ve gerçek S/N.** Eklemeler ideal kutu S/N'si ile ölçeklendi; bir gerçek darbenin katalogdaki (Heimdall) S/N'si bununla aynı ölçekte olmayabilir.

**DM aralığı.** Eklemeler yalnız DM 455–645 aralığında. Düşük DM'li kaynaklarda (DM < 100) tablo ayrıca ölçülmeli. 11. dalda düşük DM için S/N kaybı küçük çıkmıştı (%2).

**Yalnız S/N eşiği.** Sınıflandırıcı kullanılmadı. ZDMF + sınıflandırıcı katalogda 80/133 buluyordu. SVD prizma + sınıflandırıcı henüz denenmedi; bu sonraki adım.

**MATLAB doğrulaması GEÇTİ (10 Kasım 2026).** İki gerçek parça (57644: k = 10, 57645: k = 6) ve bir sentetik veri (k = 1) kullanıldı. σ ve k Python'la aynı; bileşende en büyük göreli fark 1.4e-13.

## 4. Sıradaki adımlar

1. MATLAB doğrulaması: geçti.
2. Sınıflandırıcıyı svd_prizma adaylarıyla yeniden eğitmek ve iki gün arasında çapraz sınamak.
3. svd_prizmanın 13 katalog dışı adayını 9. dal doğrulama zinciriyle sınamak.
