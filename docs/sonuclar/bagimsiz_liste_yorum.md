# Bağımsız liste karşılaştırması — yorum (11 Kasım 2026)

Tablo: `bagimsiz_liste.md`. Ön kayıt: `docs/superpowers/specs/2026-11-11-bagimsiz-liste-design.md`. Bu yorum sonuçlar görüldükten sonra yazıldı.

## 1. Ön kayıtlı karar: HİZALANAMADI (iddia yok)

Ön kayıt, iki listenin zamanlarının ortak darbelerde ≤ 10 ms saçılmayla hizalanmasını şart koşuyordu. Tutmadı: artıkların medyan mutlak sapması ~22 ms, ±50 ms içinde yalnız 11 ve 14 çift.

**Neden (modelin yanlış varsayımı).** İki listenin "varış zamanı" tanımı farklı ve fark darbeden darbeye değişiyor:
- Aggarwal kataloğunda kullandığımız zaman, Heimdall'ın tespit zamanı (bandın tepesinde, o darbe için en iyi DM'de).
- Hewitt'in zamanı, darbenin kendi ölçümüyle bulunan merkezi; güneş sistemi merkezine ve sonsuz frekansa indirgenmiş, sabit DM 560.5 ile.
- Doğrusal dönüşümden sonra bile fark ±0.25 s'ye kadar saçılıyor.

Ön kayıtta "≤ 10 ms" yazarken bu tanım farkını bilmiyordum; ölçüt veriye bakmadan konduğu için gerçekçi değildi. **Ön kayıt gereği B1 için iddia yapılmaz.**

## 2. Keşif niteliğinde sonuç (ön kayıt dışı)

Hizalama geniş toleransla (±0.5 s) yapıldığında tablo netleşiyor. Tolerans, aday eşleşmeleri sayılmadan önce sabitlendi.

**İki liste gerçekten farklı aramalar.** İki günde Hewitt 132, Aggarwal 133 darbe veriyor; sayıların yakınlığı rastlantı:
- 96 darbe ortak.
- 36 darbe yalnız Hewitt'te.
- 37 darbe yalnız Aggarwal'da (bunlar daha zayıf: katalog S/N medyanı 6.8; ortaklarınki 9–10).

Yani iki günde en az 133 + 36 = 169 farklı darbe bildirilmiş. İki yayımlanmış katalog da eksik.

**Adaylarımızın 11'i Hewitt'in yalnız kendisinde olan darbelerle çakışıyor.**
- Katalog dışı 45 adayımızdan 11'i; bunların 9'u q ≤ 0.05 listesinden.
- Rastlantı beklentisi: zaman kaydırmalı kontrolde 0.07 (40 kaydırmanın en kötüsünde 1 eşleşme).
- Toleransa duyarsız: ±0.3 s, ±0.5 s ve ±1.0 s için sonuç hep 11; rastlantı beklentisi 0.07–0.15.
- Eşleşen 11 adayın hepsi kaynağın DM penceresinde (561–571).

**Arama aşamamız Hewitt'in ek darbelerinin çoğunu görüyor.** Yalnız Hewitt'te olan 36 darbenin 31'i bizim S/N ≥ 6 ileri adaylarımız arasında. Sınıflandırıcı saatte ≤ 1 yanlış alarm eşiğinde bunların 11'ini kabul etti; 20'sini reddetti.

## 3. Ne anlama geliyor, ne anlama gelmiyor

**Gösterdiği:** başka bir ekip, başka bir yazılımla ve kendi elemesiyle, bizim 11 adayımızın olduğu anlarda darbe bildirmiş. Bu adaylar bizim hattımızın bir yan ürünü (temizleme kalıntısı, sınıflandırıcı yanlılığı) değil.

**Göstermediği:**
- İki arama aynı teleskop kaydını kullandı. Rastgele bir gürültü dalgalanması ikisinde de görünebilir; bu kanıt gürültüye karşı bağımsız değildir. Yine de Hewitt'in listesi insan gözüyle elenmiş ve 11 çakışmanın rastlantı beklentisi 0.07'dir.
- Geri kalan 34 adayımız hakkında bir şey söylemez. Hewitt'in listesinde olmamak yanlış olmak demek değildir: 37 Aggarwal darbesi de Hewitt'te yok.
- Ön kayıt dışı olduğu için doğrulayıcı sayılmaz.

**q değerleriyle tutarlılık (keşif).** q ≤ 0.05 olan 31 adayın 9'u, q > 0.05 olan 14 adayın 2'si Hewitt'le çakışıyor. Yön beklenen yönde; sayılar küçük.

## 4. Üç tutmayan ön kayıt kapısı: ortak ders

15. ve 16. dallarda üç sayısal kapı tutmadı (S2a, T1, hizalama ölçütü). Üçü de aynı türden: veriye ya da geleneğe bakmadan, tahminle konmuş sayısal çıtalar. Ön kayıt disiplini işini yaptı (sonradan ayar yapılmadı), ama çıtaların kendisi kötü konmuştu.

Bundan sonra: bir çıta yazılmadan önce ya sentetik bir denemeyle ya da cevabı etkilemeyen bir ön ölçümle (ör. yalnız ortak darbelerle hizalama saçılması) boyutu ölçülecek ve çıta o ölçüme dayanacak.

## 5. Makale için doğru ifade (bugünkü durumda)

> "Katalogda olmayan 45 adayımızın 11'i, aynı gözlemleri bağımsız bir hatla tarayan Hewitt ve ark. (2022) tarafından bildirilen ve Aggarwal ve ark. (2021) kataloğunda bulunmayan darbelerle çakışmaktadır (zaman kaydırmalı kontrolde beklenen rastlantı 0.07). Bu karşılaştırma ön kayıt dışıdır ve iki arama aynı veriyi kullandığından gürültüye karşı bağımsız bir doğrulama değildir."

## 6. Sıradaki adımlar

1. **Yazarlarla yazışma (kullanıcının kararı).** Bu sonuç yazışma için somut bir gerekçe: iki ekibin kataloglarının birleşimi 169 darbe ve bizim hattımız ek adaylar veriyor. İstenebilecekler: kampanyanın diğer günlerinin ham verisi (donmuş hattın temiz doğrulaması) ve adaylarımız hakkında görüş.
2. **Sınıflandırıcının kaçırdığı 20 Hewitt darbesi.** Arama aşaması bunları görüyor, sınıflandırıcı reddediyor. Neden reddedildikleri incelenebilir; ama bu iki gün artık "görülmüş" veri olduğundan, bulunan bir düzeltme ancak yeni veride sınanabilir.
3. **Birleşik katalog.** Sonraki sınamalarda "bilinen cevap" olarak 133 yerine A ∪ H (169 darbe) kullanılabilir; bu da yeni veride ya da ön kayıtla yapılmalı.
