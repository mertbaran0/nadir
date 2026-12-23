# Ön kayıt — P4: tam çekirdek, teşhisin ek değeri, görülmemiş sinyal

Tarih: 23 Aralık 2026. Üç pencere süre ölçümü için koşuldu; yalnız süreler okundu. Veri Lovell geliştirme verisidir: hiçbir sonuç kör
ya da dış test sayılmaz. Kod: gercek/p4_cekirdek.py. Tohum 1903. H1-H4'ten biri değildir; bütün testler ikincildir.

## Pencereler
1120 pencere x 8 s, DM 20-650, S/N eşiği 6. Eklenen S/N 8, 12, 20, 40; arka planın yarısı ileri veri, yarısı sıfır dünya.
- Bilinen: darbe (dört biçim, 192), parazit (dar bant ton, anlık geniş bant; 96), işlem kalıntısı (kesinti; 80), gürültü (400 boş; 300 dünya).
- Eğitimde hiç görülmeyen (her biri 64): ters süpürme, kayan dar ton, darbe dizisi, parabolik gecikme, beş bileşenli karmaşık sinyal.
- 32 gerçek Lovell patlaması yalnız betimleyicidir.
- Sıfır dünya ailesi: P2 sertifikası geçersiz olmayan ilk aile (sıra C8, C16, C5).

## Madde 7: doğrudan zincir ve tam çekirdek
Aynı pencerede ikisi de koşar. Aday sayısı, ortak aday, geri alma, korunum hatası, kova dağılımı, süre. Beklenti: adaylar aynı olmalıdır,
çünkü çekirdek aynı aramayı çağırır; fark çıkan her pencere incelenir. Korunum hatası 1e-9'u aşarsa çekirdek iddiası geri çekilir.

## Madde 9: teşhis
- On kanıt, dört eğitim kutusu ve "ölçülemedi"; naif Bayes, bağımlılık üssü eğitim içinde seçilir. Beş kat, dosya bazında.
- Kaynak DM'si verilmez. Kıyas: S/N, DM >= 100 + S/N, ince ayarlı CNN, eski tablo.
- Ek değer var denir: %5 yanlış geçişte teşhisin H1 yakalaması hem S/N'yi hem DM+S/N'yi 0.05'ten çok geçer ve Brier'i eski tablodan
  düşüktür. Aksi hâlde teşhis kapı değil etiketleme katmanı olarak yazılır. Gerçek darbeyi yanlış dışlama oranı her durumda verilir.

## Madde 10: open-set
- PCA ve otokodlayıcı yalnız sıfır dünya karolarıyla eğitilir; eşik ayrı dünyalardan, dosya yarıları çapraz. Uyarı düzeyi %5 (birincil), %1.
- Kollar: S/N, S/N + negatif DM, CNN, PCA, otokodlayıcı, NADIR (arama ile PCA'nın en küçük p'si).
- Başarı: S/N 20'de beş ailenin en az dördünde NADIR uyarısı >= %80, dünya pencerelerinde uyarı oranının Wilson aralığı %5'i içerir ya da
  altındadır ve görülmemiş sinyallerin en az yarısı UNKNOWN'a atanır. Ölçütler ayrı ayrı yazılır.
- Ters süpürmedeki kazanç negatif DM'li klasik aramayla da çıkıyorsa öğrenen modele değil negatif DM taramasına yazılır.
- Bu, eklenmiş sinyallerle bir uyarı sınamasıdır; yeni fiziksel sinyal keşfi iddiası kurulmaz.
