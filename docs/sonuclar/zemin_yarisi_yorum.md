# Zemin yarışı — yorum (10 Kasım 2026)

Tablo: `zemin_yarisi.md`. Bu yorum sonuçlar görüldükten sonra yazıldı. Önceden yazılı ölçüt değiştirilmedi.

## 1. Önceden yazılı ölçüte göre karar: kazanan yok

Hiçbir yöntem iki ölçütü birden geçmedi. Ölçüt 1 eşikte ZDMF'den fazla katalog darbesi bulmak, ölçüt 2 düşük DM eklemelerinde ZDMF'den yüksek S/N medyanı almaktı.

- **svd_prizma (fikir: prizma):** Ölçüt 1'i çok büyük farkla geçti, ölçüt 2'de kıl payı kaldı.
  - Ölçüt 1: ters kontrolde en yüksek S/N 32.1'den 10.8'e düştü, eşik 18.5'ten 8.2'ye indi. Sınıflandırıcı olmadan, yalnız S/N eşiğiyle bulunan darbe 8'den 76'ya çıktı. Bu sayı, ZDMF üzerinde eğitilmiş sınıflandırıcının 80/133 sonucuna yakın.
  - Ölçüt 2: düşük DM eklemelerinde S/N medyanı 14.2, ZDMF'de 14.4. Eşleştirilmiş fark −0.20 (bootstrap %95 GA [−0.32, −0.09]). Yüksek DM'de fark −0.33. Yani darbe gücünün yaklaşık %2'sini kaybediyor. Bu kayıp küçük ama istatistiksel olarak gerçek.
- **medyan_zemin (antikor)** ve **kalbur (koyun):** Ölçüt 2'yi geçtiler. Düşük DM'de ZDMF'ye göre fark medyanda +0.23; medyan_zemin eklemelerin %74'ünde önde. Ölçüt 1'de ise ham veriden farksızlar: ters kontroldeki en güçlü yanlışları silemiyorlar.
- **hızlı_avcı, etiketle:** Ham veriden farksız. Ters kontroldeki en güçlü yanlış alarmlar (S/N ~50) ortak zemin değil, başka yapıda; bu iki yöntem onlara dokunmuyor.
- **komsu_fark (diferansiyel):** Kaybetti. Düşük DM'de S/N'yi 14'ten 6.6'ya düşürüyor. Darbenin komşu kanallardaki hali neredeyse aynı olduğu için, fark alınca darbe de siliniyor.

## 2. Gözlem — keşif niteliğinde, ölçüt dışı, hipotez

svd_prizma eşikte 13 katalog dışı aday veriyor. Saatte ≤ 1 yanlış alarm varsayımıyla bunların ~3'ü yanlış olmalı.

- **Parazitten temiz:** 9. dalın sınıflandırıcı listesindeki 9 parazit benzeri adayın hiçbiri bu 13'ün içinde yok. Bunlar 57644'teki geniş/yavaş kümeler (3286–3298 s, 3486 s, 5803–5839 s) ve 57645'teki 3990.7 s.
  - Yani SVD prizma, sınıflandırıcının geniş/yavaş parazit kör noktasını kendiliğinden kapatıyor görünüyor.
- **DM kümelenmesi:** 13 adayın 10'u DM 556–583 aralığında. FRB 121102'nin DM'si ~560.
- **Önceki adaylarla kesişme:** Sınıflandırıcının 3 "darbe benzeri" adayı bu listede de var: 57644 2852.3 s; 57645 3582.5 s ve 3657.6 s.
- **Şüpheli olanlar:** 57645 5544.1 s (S/N 33) ve 57644 5961.8 s dosya sonuna 1–5 s uzaklıkta. Kurallar süpürmenin dosyaya sığmasını kontrol ediyor; yine de bu iki aday dosya sonu kalıntısı olabilir. İncelenmedi.

Bunlar bulgu değil. Doğrulama (alt bant, tam çözünürlük, dinamik tayf) yapılmadı.

## 3. Sonuç ve önerilen sıradaki adım

Karar dürüstçe şu: **ön kayıtlı ölçüte göre kazanan yok**.

Yine de svd_prizma, yanlış alarm tabanını yaklaşık 3 kat düşüren tek yöntem. Bedeli darbe S/N'sinde ~%2 kayıp. Ölçüt 2 bu takası hesaba katmıyordu: "daha yüksek S/N medyanı" şartı, eşiğin ne kadar düştüğünü görmüyor. Bu bir ölçüt tasarımı dersi.

Sonraki adım için öneri, ölçütü sonradan değiştirmeden:

1. **Yeni ön kayıt:** svd_prizma (gerekirse ZDMF ile zincir halinde) için yeni bir ön kayıtlı deney tasarla. Ölçütü "aynı yanlış alarm hızında bulunan darbe sayısı" ve "katalog dışı adayların doğrulama testleri" olarak yaz.
2. **Sınıflandırıcıyı yeniden eğit:** sınıflandırıcıyı svd_prizma adaylarıyla yeniden eğit ve iki günde çapraz sına.
3. **Doğrulama:** 13 adayı 9. dalın doğrulama zinciriyle sına.
4. **MATLAB çapraz doğrulaması:** SVD prizma önemli bir algoritma değişikliği olduğu için MATLAB'da çapraz doğrula. Bu işi kullanıcı çalıştıracak.
