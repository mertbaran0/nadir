# Sıfır dünyalar — yorum (10 Kasım 2026)

Tablo: `sifir_dunyalar.md`. Ön kayıt ve Ek 1: `docs/superpowers/specs/2026-11-10-sifir-dunyalar-design.md`. Bu yorum sonuçlar görüldükten sonra yazıldı; hiçbir ölçüt değiştirilmedi.

## 1. Ön kayıtlı kapılar

| Sınama | Sonuç | Not |
|---|---|---|
| S1 — ileri dünyalarda sızıntı | TUTTU (2 / 80) | Parlak darbeler kırıntı bırakıyor; maske bunun için |
| **S2a — karıştırma tarafsız mı (td ile)** | **TUTMADI** (oran 1.19; sınır 1.18) | Denetim dünyası hatalı tasarlanmıştı |
| S3 — eşik taze dünyalarda doğru mu | TUTTU (B'de 0.97, C'de 0.94 / saat) | |
| S4 — q değerlerinin denetimi | TUTTU (0 sahte anlamlı aday) | |
| **T1 (Ek 1) — teşhisin sayısal öngörüsü** | **TUTMADI** (15 / 40; öngörü ≥ 20) | Yön doğru, çıta tutmadı |
| S1′ (Ek 1) — tn dünyalarında sızıntı | TUTTU (3 / 80) | |
| S2a′ (Ek 1) — karıştırma tarafsız mı (tn ile) | TUTTU (oran 1.04; kuyruk p = 1.0) | |

**Karar (kurallar gereği):** özgün ön kayıtta S2a, Ek 1'de T1 tutmadı. **H7 ve H8 bu veride iddia edilmez.** Sayıları keşif niteliğinde raporlanır.

## 2. İki kapı neden tutmadı

**S2a — tasarım hatası (modelin hatası).** td dünyaları "ters zaman + blok içi kanal tersi" idi. İki ters çevirme birlikte darbeyi her bloğun içinde yeniden doğru yönde süpürür hale getiriyor; td dünyaları darbesiz değil. Ölçümler bunu gösteriyor:
- td'de S/N ≥ 8 adayların 44 / 55'i gerçek darbelerin ±2 s yanında (ters zamanda 3 / 5).
- Eklenen darbeler td'de S/N 20–28'e kadar geri geliyor; ileri (d) ve düzeltilmiş (tn) dünyalarda kırıntılar en fazla ~10.
- Önceki sınıflandırıcı td'de 3.25 / saat "yanlış alarm" veriyor: bunlar yanlış alarm değil, geri gelen gerçek darbeler.

**T1 — özensiz konmuş çıta (modelin hatası).** "S/N 15'lik eklemelerin en az yarısı td'de geri gelir" öngörüsü bir hesaba değil tahmine dayanıyordu. Gerçekte %38'i geri geldi. Geniş bantlı bir darbe 5 bloğa bölününce blok başına S/N eşiğin altına düşebiliyor; yalnız dar bantlı darbeler tek blokta toplanıp geri geliyor. Teşhisin yönü doğrulandı (td sızıntısı her düzeyde d ve tn'den çok ve çok daha güçlü), ama yazılı sayı tutmadı.

**Ders:** sayısal öngörüler tahminle değil, önceden yapılmış bir hesap ya da küçük bir benzetimle yazılmalı. Denetim dönüşümleri ön kayıttan önce sentetik bir darbeyle sınanmalı (bu test artık kod tabanında: `test_td_darbeyi_geri_getirir_tn_getirmez`).

## 3. Sağlam kalanlar (kapılardan bağımsız ya da kapıları geçenler)

- **İleri dünyaların geçerliliğine dair kanıt birikti:** sızıntı küçük (S1), blok karıştırma aday sayısını değiştirmiyor (S2a′: 1.04), eşik hiç kullanılmamış dünyalarda tutuyor (S3), q değerleri sahte anlamlılık üretmiyor (S4).
- **İki bağımsız kontrol birbirini doğruluyor.** Ters zamanla eşiklenen önceki sınıflandırıcı, ileri dünyalarda 1.00 / saat veriyor; taze örnekte beklenen ~1.25 / saat. Yani ters zaman kontrolü ile kanal karıştırma kontrolü aynı yanlış alarm hızını ölçüyor.
- **H9 RED:** "önceki sınıflandırıcının ileri veride kör noktası var" hipotezi (modelin hipotezi) yanlış çıktı. 12. dalın 93 / 133 sonucu dünya eşiğiyle 94 olarak yeniden elde edildi.
- **H7b:** eğitime sınanan günün kendi dünyalarını katmak kazanç sağlamadı (102'ye karşı 105).

## 4. Keşif niteliğindeki sonuçlar (iddia edilmez)

**H7'nin sayıları.** Aynı dünya eşiğinde (saatte ≤ 1) yeni sınıflandırıcı 105 / 133, önceki 94 / 133; yalnız yeninin bulduğu 13, yalnız öncekinin bulduğu 2; McNemar p = 0.004. Fark, olumsuz örnek sayısının 150–188'den ~1 300–1 650'ye çıkmasıyla tutarlı.

**H8'in sayıları.** Yeni sınıflandırıcı 45 katalog dışı aday kabul ediyor.
- 36'sı DM 560–575 penceresinde.
- 31'inin q değeri ≤ 0.05. Bu listede beklenen yanlış sayısı ~1.
- 11 aday, ~25 saatlik arka plandaki bütün yanlış adaylardan daha yüksek puanlı (FAR ≤ 0.04 / saat).
- Önceki 29 adayın 27'si yine listede. Listeye girmeyen ikisi daha önce de "yanlış" görünenlerdi: dosya sonu kalıntısı (57644, 5964.4 s) ve DM 537'deki aday (57645, 2486.4 s).
- Dava dosyası v2'nin "gerçek" dediği 5 adayın 5'i de q ≤ 0.05 (q = 0.012–0.033).

**Dikkat gerektirenler:**
- 57645'te 4557.93 s ve 4558.05 s adayları 0.12 s arayla; aynı olayın iki kez sayılması ya da iki bileşenli bir darbe olabilir. İncelenmedi.
- q ≤ 0.05 listesinde kaynağın DM'inden uzak adaylar var (509.4, 534.8). Dar bantlı darbelerde DM belirsizliği büyük olabilir; yanlış alarm da olabilirler.
- Aşağı doğru süpüren bir parazit türü her kontrolde yok olur; bu sınır geçerliliğini koruyor.

## 5. Triyaj tavan ölçümü (beyin fırtınası 4)

`triyaj_tavan.md`: kâhinin kazancı +5 darbe (106 → 111), önceden yazılı sınırın tam üstünde.
- 57644'te küresel eşiği aşan yanlış alarmların %92'si zamanın en riskli %5'inde; kazancın 4'ü buradan.
- 57645'te yığılma yok; kazanç 1.

Kural gereği ayrı bir deney tasarlanabilir. Bu bir üst sınır olduğundan gerçek kazanç daha küçük olacaktır; öncelik düşük.

## 6. Bu sonuçlar nasıl temiz biçimde doğrulanır

Aynı iki günde yeni bir sınama tasarlamak artık inandırıcı olmaz; H7 ve H8'in sayıları görüldü.

Temiz yol: **donmuş hat + yeni gözlem.**
1. Hat bugünkü haliyle dondurulur: SVD prizma, ileri dünyalar, A/B/C rolleri, sınıflandırıcı, q değerleri.
2. Geçerlilik kapıları bu kez doğru denetimle yazılır: S1, S2a′ (tn), S3, S4. td kullanılmaz; sayısal öngörüler hesapla konur.
3. Hiç bakılmamış bir gözleme (aynı kaynağın başka bir günü ya da başka bir teleskop/kaynak, yayımlanmış darbe listesiyle) uygulanır.

Bu aynı zamanda yol haritasındaki "ikinci veri" adımının en ucuz biçimidir (`docs/fikirler/2026-11-10-ikinci-alan-adaylari.md`, 6 numara). Veri indirmek kullanıcının onayını gerektirir.

## 7. Makale için doğru ifade (bugünkü durumda)

> "Kanal bloklarını karıştırarak üretilen kontrol kopyaları, bağımsız bir kontrolle (ters zaman) aynı yanlış alarm hızını verdi ve hiç kullanılmamış kopyalarda kalibrasyonunu korudu. Bu kopyalarla eğitilen sınıflandırıcı keşif niteliğindeki analizde 133 darbenin 105'ini buldu (önceki 94) ve katalogda olmayan 31 adaya q ≤ 0.05 atadı; ön kayıtlı iki geçerlilik kapısı (biri hatalı tasarlanmış bir denetim, biri özensiz bir sayısal öngörü) tutmadığı için bu sonuçlar doğrulayıcı sayılmaz ve bağımsız veride sınanmalıdır."
