# Yorum — kıyas `hombal_kucuk_v1` (336 vektör, tamamlandı)

Tablolar ve grafikler: [`hombal_kucuk_v1.md`](hombal_kucuk_v1.md). Bu belge sonuçların okunuşudur.

## Deney

- Ölçek `kucuk` (256 kanal, 1.024 ms, 60 s, 1350–1670 MHz); Hombal ve ark. (2026) ızgarasından DM ∈ {10, 20, 100, 150,
  300, 500, 1000, 3000} × W ∈ {8, 40 ms} × S/N 42.4 × 21 parazit senaryosu; her vektörde 6 darbe; 5 yöntem.
- Herkes **aynı 8 bit veriyle** çalışır. Rakipler (ZDMF, IQRM) bizim yeniden uygulamamızdır.
- Ölçüt: darbenin bilinen yerinde S/N; referans = aynı tohumla parazitsiz verinin aynı ölçümü.

## Bulgular

1. **Hombal ve ark.'nın bulgusu yeniden üretildi.** W = 40 ms'de ZDMF ve IQRM+ZDMF, DM 10 ve 20'deki darbelerin
   %0–5'ini buluyor (Fp). DM 100–150'de buluyorlar ama S/N'yi bozuyorlar (doğru geri kazanım 0). Kayıp DM ≥ 300'de
   kayboluyor (ZDMF doğru geri kazanım 0.96–1.00). Fiziksel açıklama: darbe genişliği bant boyu dispersiyon kaymasını
   aştığında darbe "neredeyse geniş bant" görünür ve sıfır-DM süzgeci onu parazit sanar.
2. **Korumalı yöntemimiz** (dar parazit → maskeli arka plan → dispersiyon + alt bant sınavlı geniş bant parazit) aynı
   rejimde darbelerin %96'sını buluyor; doğru geri kazanım DM 10'da 0.70, DM 20'de 0.80, DM ≥ 100'de 0.92–1.00.
   Her DM ve W'de en yüksek ya da en yükseğe eşit doğru geri kazanım.
3. **Temizlemesiz (ham) ve yalnız IQRM** darbeyi buluyor (Fp ≈ 1) ama parazit S/N'yi bozduğu için doğru geri kazanım
   0.46–0.80. IQRM tek başına geniş bant paraziti temizlemiyor (tasarımı gereği dar bant odaklı).
4. **Bizim yöntemin bedeli:**
   - Şişme %0–10: darbenin üstüne düşen parazit "dispers olabilir" diye korunup bırakılıyor (örtüşme). 5. dalın
     çoklu hüzme ayrıştırması bu durumu çözüyor (örtüşme senaryosunda %118 → %95–98).
   - Hız: yoğun parazitte vektör başına ~50–70 s (ZDMF < 1 s).
   - DM 10'da hâlâ %4 tespit kaybı ve doğru geri kazanım 0.70: en zor rejim.

## Sınırlar

- Küçük ölçek: kanal içi yayılma Hombal'den farklı; sonuçlar eğilim olarak karşılaştırılmalı.
- Rakipler yeniden uygulama; resmî kodlarla (iqrm_apollo, PulsarX) tam ölçekte doğrulama gerekiyor.
- Parazit senaryoları Hombal'inkiyle birebir değil; tek S/N (42.4); W 80/800 ms ve S/N 9.1/14.1 koşulmadı.
- Eşikler keyfi; enjeksiyonla kalibrasyon yapılmadı.

## Makale için önerilen cümle (taslak)

"Hombal ve ark. (2026) düzeninden esinlenen, gerçek değeri bilinen sentetik veride (256 kanal), dispersiyon sınavlı
geniş bant parazit çıkarımı, W = 40 ms ve DM ≤ 20 darbelerde sıfır-DM eşleşmiş süzgecinin %0–5'lik tespit oranına
karşılık %96 tespit ve parazitsiz referansın 0.8–1.25 katı içinde %70–80 geri kazanım sağlamıştır; bedel, yoğun
parazitte %0–10 oranında ayrıştırılamayan örtüşmedir."
