# Derin ağ — yorum (11 Kasım 2026)

Tablo: `derin_ag.md`. Bu yorum sonuçlar görüldükten sonra yazıldı; ön kayıtlı kapılar değiştirilmedi.

## 1. Sonuç: derin ağ kazandı, kazancı sizin "röntgen" fikriniz getirdi

| Sistem (aynı eşik: saatte ≤ 1 yanlış alarm) | Katalog darbesi / 133 |
|---|---|
| ZDMF + sınıflandırıcı (10. dal) | 80 |
| SVD prizma + sınıflandırıcı (12. dal) | 93 |
| SVD + sıfır dünyalarla eğitilen MLP (15. dal; keşif) | 105 |
| CNN, yalnız frekans–zaman resmi | 100 |
| **CNN, frekans–zaman + DM–zaman (röntgen)** | **119** |

- **H12 kabul edildi** (p = 0.0007): CNN, MLP'den belirgin biçimde fazla darbe buluyor.
- **S5 kalibrasyonu tuttu:** eşik, hiç kullanılmamış dünyalarda da yaklaşık saatte 1 yanlış alarm veriyor.
- Kazancın tamamı DM–zaman resminden geliyor. Bu, beyin fırtınası 1'de sizin söylediğiniz ama o gün denemediğimiz "röntgen" fikri. Gerçek bir darbe DM–zaman düzleminde simetrik bir "papyon" çizer; parazit çizmez. Ağ bunu öğrenmiş görünüyor.

## 2. Katalog dışı adaylar: güçlü işaret, dikkatli yorum

CNN 97 katalog dışı aday kabul etti.

**Gerçek darbe nüfusu içerdiğine dair işaretler:**
- 68'i (%70) kaynağın DM penceresinde. Kesin yanlışlarda bu pay %9.
- 18'i, başka bir ekibin (Hewitt ve ark. 2022) ayrıca bulduğu 36 darbeyle çakışıyor. MLP'de bu sayı 11'di.

**Ama q değerlerine tam güvenilmemeli:**
- Sıfır dünya hızına göre 97 aday arasında ~4 yanlış beklenir.
- DM dağılımı daha fazlasını düşündürüyor: 11 aday kaynağın DM'inden çok uzakta (540–600 dışında).
- Kaba bir karışım tahmini, yanlışların kesin yanlışlardaki gibi DM'e düzgün yayıldığını varsayınca, birkaç düzine yanlış olabileceğini gösteriyor.
- Bu, ZDMF döneminde de gördüğümüz bir örüntü: ileri verideki yanlış alarm, kontrol dünyalarının öngördüğünden fazla olabiliyor.
- **Doğru ifade:** "katalog dışı 97 aday; çoğunluğu gerçek darbe nüfusuyla uyumlu; tek tek doğrulanmadı ve yanlış oranı q'nun gösterdiğinden yüksek olabilir."

## 3. Sınırlar

- Aynı iki gün, beşinci kez kullanılıyor. H12 bir model karşılaştırması olarak sağlam (aynı veri, aynı protokol, önceden yazılı). Ama 119 / 133'ün başka gözlemlere genellendiği gösterilmedi.
- CNN'in ne öğrendiği incelenmedi. Sonraki iş: hangi resim bölgelerine baktığını gösteren bir "dikkat haritası".
- İki günün modelleri arasında eşik farkı büyük (0.16 ve 0.46). Kalibrasyon günden güne değişiyor; bu da yeni veride yeniden ölçülmeli.

## 4. Makale için anlamı

Projenin yapay zekâ bölümü artık güçlü bir merkeze sahip: katalog ve insan etiketi kullanmadan, gözlemin kendi kontrol kopyalarıyla eğitilen bir derin ağ. Bu ağ, yayımlanmış kataloğun 133 darbesinin 119'unu aynı yanlış alarm hızında buluyor ve önceki her yöntemi geçiyor.
