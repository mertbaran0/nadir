# 43. Dal — Periyodiklik (FFA + Z ailesi): sonuçlar

Tarih: 20 Kasım 2026. Ön kayıt: `docs/superpowers/specs/2026-11-20-periyodiklik-onkayit.md` (uygulama notu ve düzeltme 2,
ikisi de sonuç görülmeden). Kod: `moduller/rf/periyodiklik.py`, `moduller/rf/sifir_aileleri.zaman_blok`,
`gercek/periyodiklik.py`. Koşular Colab'da (12 çekirdek) aynı kod paketiyle yapıldı. Ham çıktılar `data/periyodiklik/p43/`,
özet `data/periyodiklik/ozet.json` (`araclar/p43_degerlendir.py`). MATLAB çapraz doğrulaması (FFA kaba kuvvet, kutu S/N, Z
blok karıştırma): GEÇTİ.

## Özet

| Kapı | Ölçülen | Eşik | Sonuç |
|---|---|---|---|
| P1 yanlış alarm | genel p < 0.05 oranı 18/200 = 0.09; KS p = 2e-8 | ≤ 0.08; KS p ≥ 0.01 | **TUTMADI** |
| P2 güç | 50/100 = 0.50 | ≥ 0.8 | **TUTMADI** |
| P3 tek parlak darbe | tek darbede "periyodik" 7/50 = 0.14; dizide "tek darbe" 0/50 | ≤ 0.1; ≤ 0.1 | **TUTMADI** |
| P4 korunum | en büyük 1.8e-15 | ≤ 1e-9 | **TUTTU** |
| P5 Z geçerliliği | (a) sızıntı ≤ 0.5 oranı 0.18 (medyan oran 0.75); (b) tek darbe KS p = 2e-8 | ≥ 0.9; ≥ 0.01 | **TUTMADI** |
| P6 Lovell Crab | Crab periyodu 0/4 dosyada | ≥ 3/4 | **TUTMADI** |

Betimleyici karşılaştırmalar:
- Beyaz gürültü analitik eşiği (263 840 deneme, Bonferroni, eşik S/N 5.08) aynı 200 sıfır seride **1.00** yanlış alarm
  veriyor. Z kalibrasyonu 0.09 veriyor. Kırmızı gürültüde analitik eşik kullanılamaz; Z kalibrasyonu ondan çok iyi, ama
  ön kayıtlı sınırı tutturamadı.
- Aynı eklemelerde FFT harmonik toplamı (`en_guclu_periyot`) periyodu 3/100 kez buldu. Z-kalibre FFA 50/100 kez buldu.

## Ayrıntı ve tanı (betimleyici; nedenler hipotezdir)

**Periyoda göre güç (P2):**

| Periyot (s) | n | Bulundu | Z / veri katlanmış S/N (medyan) |
|---|---|---|---|
| 0.25–0.5 | 17 | 0.94 | 0.42 |
| 0.5–1 | 26 | 0.88 | 0.67 |
| 1–2 | 16 | 0.50 | 0.94 |
| 2–4 | 15 | 0.13 | 1.13 |
| 4–10 | 26 | 0.04 | 1.03 |

Yöntem 1 s'nin altında çalışıyor, üstünde çalışmıyor. Muhtemel neden: Z blokları (oktav [P, 2P) için 0.5P–P) kırmızı
gürültünün korelasyon süresinden (yaklaşık 2 s) kısa olunca blok sınırlarında sıçrama oluşuyor. Bu sıçramalar Z
dünyalarında sahte güç üretiyor ve Z dünyaları verinin gürültüsünü taşımıyor. Bu, P5b'de görülüyor (tek darbe S/N
dağılımları farklı) ve P1'de de görülüyor (genel p'ler yüksek değerlere yığılıyor, ortalama 0.62). Ajan D bu riski önceden
yazmıştı ("blok sınırlarında süreksizlik sahte güç üretebilir"). P5a'daki oran uzun periyotlarda ayrıca kırmızı gürültüyle
kirleniyor, çünkü doğrudan katlama oktav tabanını çıkarmıyor.

**P6 (Lovell).** Dört dosyanın dördünde de en anlamlı adaylar DM = 0'da çıktı: 20.0, 40.0, 80.0, 320.0 ms ve benzerleri.
Bunlar 50 Hz elektrik şebekesinin (Birleşik Krallık) harmonikleri. Sistem gerçek bir periyodikliği buldu, ama bu periyodiklik
gökyüzünden değil. Karar katmanında "dağılmamış periyodik parazit" adayı yok. Tasarımda bu iş C ailesine (kanal
karıştırma) bırakılmıştı, ama karara bağlanmadı. Bu yüzden şebeke paraziti Crab'ın önüne geçti. Crab hiçbir dosyada en iyi
aday olmadı.

**P3.** 50 tek darbe serisinin 7'sinde "periyodik" kararı çıktı. Bir-darbe-çıkar sınaması dizilerde doğru çalıştı (0/50
dizi "tek darbe" dendi). Tek darbeli serilerde yanlış "periyodik" kararlar büyük olasılıkla darbeden değil, yukarıdaki
kalibrasyon sorunundan geliyor.

## Ne çalışıyor, ne çalışmıyor

- **Çalışıyor:** FFA (MATLAB'la doğrulandı), korunumlu ayrıştırma (P4), 1 s altında güç (0.88–0.94), bir-darbe-çıkar
  sınamasının dizileri koruması, analitik eşiğe göre çok daha iyi yanlış alarm denetimi (1.00 → 0.09), FFT'ye göre çok daha
  yüksek güç (0.03 → 0.50). Gerçek veride 50 Hz şebeke harmoniklerini kör aramayla buldu.
- **Çalışmıyor:** Z ailesi kırmızı gürültüyü koruyamıyor (P5). Bu yüzden kalibrasyon (P1) ve uzun periyotta güç (P2)
  bozuk. Dağılmamış periyodik parazit karar katmanında ayrı bir aday olarak yarışmıyor (P6).

## Sonraki adım (yeni ön kayıt gerekir: 43b)

1. Z karıştırmasını oktavın yerel tabanı çıkarıldıktan **sonra** uygulamak. Böylece blok sınırlarında kırmızı gürültü
   sıçraması kalmaz; isteğe bağlı olarak blok uçlarını eşitlemek de denenebilir.
2. "Periyodik parazit" adayını karara eklemek: DM = 0'da en güçlü olan ve C ailesiyle (kanal karıştırma) korunan periyodiklik.
   Şebeke frekansının harmonikleri (50/60 Hz) bilinen parazit olarak işaretlenir.
3. P1–P6'yı yeni tohumlarla, aynı eşiklerle yeniden sınamak.

---

# 43b — Düzeltme sonuçları

Ön kayıt: `docs/superpowers/specs/2026-11-20-periyodiklik-43b-onkayit.md` (43'ün sonuçları görüldükten sonra, 43b'ninkiler
görülmeden; yeni tohumlar, 8 yeni Lovell dosyası). Ham çıktılar `data/periyodiklik/p43b/`, özet `data/periyodiklik/ozet_43b.json`.

| Kapı | 43 | 43b | Eşik | 43b sonucu |
|---|---|---|---|---|
| P1 yanlış alarm | 0.09; KS 2e-8 | 35/200 = 0.175; KS 4e-6 | ≤ 0.08; ≥ 0.01 | **TUTMADI** |
| P2 güç | 0.50 | 57/100 = 0.57 | ≥ 0.8 | **TUTMADI** |
| P3 tek parlak darbe | 0.14; 0.00 | 8/50 = 0.16; 0/57 | ≤ 0.1; ≤ 0.1 | **TUTMADI** |
| P4 korunum | 1.8e-15 | 1.8e-15 | ≤ 1e-9 | **TUTTU** |
| P5 Z geçerliliği | 0.18; KS 2e-8 | 0.58 (medyan oran 0.42); KS p = 1.00 | ≥ 0.9; ≥ 0.01 | **TUTMADI** (b tuttu) |
| P6b Lovell (kör, 8 yeni dosya) | 0/4 | 0/8 | ≥ 6/8 | **TUTMADI** |

Periyoda göre güç (43b): 0.25–0.5 s 0.89; 0.5–1 s 1.00; 1–2 s 1.00; 2–4 s 0.47; 4–10 s 0.00 (43'te sırasıyla 0.94, 0.88,
0.50, 0.13, 0.04).

**Ne düzeldi:** Z'yi hazırlanmış oktav serisine uygulamak, alet korunumunu sağladı (P5b: KS p 2e-8 → 1.00) ve sızıntıyı
azalttı (medyan Z/veri oranı 0.75 → 0.42). 2 s'nin altında güç 0.89–1.00 oldu.

**Ne bozuldu:** Kalibrasyon ters yöne kaydı. 43'te p'ler yüksek değerlere yığılıyordu; 43b'de 0.05'in altında fazlalık var
(0.175). Yanlış alarmlar tek bir oktavda toplanmıyor (oktav başına 3–9). Muhtemel neden (hipotez, sınanmadı): yerel taban
P_asgari/2'den kısa ölçekteki kırmızı gürültüyü bırakıyor. Bu yapı veride sürekli, Z'de ise [0.5·p0, p0] bloklarıyla kısmen
kesiliyor; bu yüzden Z dünyaları veriden biraz daha "sessiz" kalıyor.

**Uzun periyot:** 4–10 s'de güç 0. 64 s'lik seride bu periyotlarda yalnız 6–16 darbe var ve Z/veri oranı 0.86; blok boyu
(3.2–6.4 s) ile kayıt süresi birlikte, sinyali bozmaya yetmiyor.

**P6 hakkında betimleyici kontrol (kapıyı değiştirmez):** 12 dosyanın hepsinde bilinen Crab periyodu çevresinde (33.3–34.2
ms, 901 deneme) DM 50 ve 60 satırları doğrudan katlandı. En iyi S/N 4.0–5.0, gürültü düzeyinde ve periyotlar tutarsız.
Crab'ın periyodik ışınımı bu girdide (`lovell_kalinti`: SVD prizma kalıntısı, DM adımı 10) görünmüyor. Yani P6, sinyalin
bu girdide bulunmadığı bir sınama oldu; kör aramanın başarısızlığı yöntemden çok girdiden kaynaklanıyor olabilir. Bunun
önceden doğrulanması gerekirdi (ders: gerçek veri kapısından önce, bilinen parametrelerde görünürlük ölçülmeli). DM 0'da
33.3 ms ve 20/40/80 ms çevresindeki adaylar şebeke kökenli; 43b bunları "periyodik parazit" olarak ayırdı, ama FFA ile
doğrudan katlamanın DM seçimi her zaman uyuşmadığı için bazıları yine en iyi aday oldu.

## Durum

Periyodiklik ayrıştırıcısı **kalibre değil**: yanlış alarm oranı ön kayıtlı sınırı iki dalda da tutturamadı (bir kez
tutucu, bir kez iyimser). Proje kuralı gereği ("eşikler kalibre edilmeden doğru sayılmaz") periyodik adaylar terfi edemez;
FFA, Z ailesi ve korunumlu ayrıştırma altyapı olarak kalır. Sonraki düzeltme (43c) için adaylar: yerel tabanı Z blok
boyundan kısa seçmek ya da Z bloklarını rastgele değil kırmızı gürültü korelasyon süresine göre seçmek; daha uzun kayıtlar;
P6 için önce bilinen parametrelerde görünürlük doğrulaması.

---

# 43c — Genel p'nin simetrik birleştirilmesi

Ön kayıt: `docs/superpowers/specs/2026-11-25-periyodiklik-43c-onkayit.md` (a823055; kod d9d9ec5, ikisi de kapı sonucu
görülmeden). Koşu yerelde: 6 süreç, `py -I gercek/periyodiklik_43c.py kapilar` → `data/periyodiklik/p43c/`, özet
`ozet_43c.json` (`araclar/p43_degerlendir.py`). Her kayıtta `birlestirme = simetrik` denetlendi.

| Kapı | 43 | 43b | 43c | Eşik | 43c sonucu |
|---|---|---|---|---|---|
| P1 yanlış alarm | 0.09; KS 2e-8 | 0.175; KS 4e-6 | **10/200 = 0.050; KS p = 0.24** | ≤ 0.08; ≥ 0.01 | **TUTTU** |
| P2 güç | 0.50 | 0.57 | 50/100 = 0.50 | ≥ 0.8 | **TUTMADI** |
| P3 tek parlak darbe | 0.14; 0.00 | 0.16; 0.00 | **3/50 = 0.06; 0/50** | ≤ 0.1; ≤ 0.1 | **TUTTU** |
| P4 korunum | 1.8e-15 | 1.8e-15 | 1.8e-15 | ≤ 1e-9 | **TUTTU** |

Çapraz doğrulama: MATLAB (`matlab/simetrik_capraz.m`, R2015a) 5 sabit S matrisinde Gumbel puanı farkı 4.4e-15, genel p
birebir aynı → geçti.

**Periyoda göre güç (43c):** 0.25–0.5 s 1.00 (18); 0.5–1 s 1.00 (17); 1–2 s 0.61 (18); 2–4 s 0.15 (20); 4–10 s 0.04 (27).
FFT harmonik toplamı aynı eklemelerde 0.01 buldu.

**Yorum.**
- **Yanlış alarm sorunu kırmızı gürültüden değil, bir birleştirme hatasından kaynaklanıyordu.** Veri 40 dünyaya, dünyalar 39
  dünyaya karşı sıralanınca veri, eşit derecede uç dünyalardan "daha uç" sayılıyordu. Veri, Z dünyaları ve FFA değişmeden
  yalnız birleştirme simetrik yapılınca P1 tuttu: oran tam 0.05, p dağılımı düzgün.
- 43b raporundaki "Z dünyaları veriden biraz daha sessiz" açıklaması bir hipotezdi; geliştirmede çürüdü. IAAFT vekilleri
  (0.67) ve AR ön-beyazlatma (0.23) daha kötü çıktı.
- **P2 gücü 2 s üstünde yapısal olarak zayıf.** 64 s'lik seride bu periyotlarda 6–30 darbe var. Daha uzun kayıt ya da farklı
  bir Z blok kuralı gerekir; bu ayrı bir dal işidir.
- **Durum:** periyodiklik ayrıştırıcısı, sentetik kırmızı gürültülü yatakta yanlış alarm bakımından **kalibre**. Güç 2 s
  altında yüksek, üstünde düşük. Gerçek veride kalibrasyon ayrıca ölçülmedi (P6 girdisi uygun değildi).

---

# 57 — Periyodiklik gerçek veride: Kepler'de 12 gezegen (kör)

Ön kayıt: `docs/superpowers/specs/2026-11-25-periyodiklik-kepler-57-onkayit.md` (7606339; veri indirilmeden ve kod sonuç
görülmeden). Veri: `py -I araclar/indir_47bc.py kepler57` (yıldız başına 4 çeyrek, MAST). Koşu:
`py -I gercek/periyodiklik_kepler.py` → `data/periyodiklik/ozet_57.json`. Muayene 43c'nin kendisi, hiçbir ayar
değiştirilmedi.

| Kapı | Ölçülen | Eşik | Sonuç |
|---|---|---|---|
| K1 doğru periyot | **12 / 12** | ≥ 10 / 12 | **TUTTU** |
| K2 korunum | 3.5e-18 | ≤ 1e-9 | **TUTTU** |

| KIC | Gezegen | Bilinen P (gün) | Bulunan (gün) | Genel p | Katlanmış S/N veri | Z medyanı |
|---|---|---|---|---|---|---|
| 11446443 | Kepler-1 b | 2.470613 | 2.4705 | 1/41 | 4 533 | 199 |
| 10666592 | Kepler-2 b | 2.204735 | 2.2047 | 1/41 | 2 416 | 107 |
| 6922244 | Kepler-8 b | 3.522498 | 3.5227 | 1/41 | 961 | 43 |
| 9818381 | Kepler-43 b | 3.024093 | 3.0242 | 1/41 | 747 | 31 |
| 8191672 | Kepler-5 b | 3.548465 | 3.5486 | 1/41 | 1 152 | 59 |
| 10874614 | Kepler-6 b | 3.234699 | 3.2349 | 1/41 | 1 888 | 84 |
| 11804465 | Kepler-12 b | 4.437963 | 4.4389 | 1/41 | 2 055 | 138 |
| 9410930 | Kepler-41 b | 1.855558 | 1.8554 | 1/41 | 875 | 34 |
| 10619192 | Kepler-17 b | 1.485711 | 1.4857 | 1/41 | 1 390 | 57 |
| 11904151 | Kepler-10 b | 0.837491 | 0.8370 | 1/41 | 102 | 5 |
| 11853905 | Kepler-4 b | 3.213669 | 3.2138 | 1/41 | 645 | 40 |
| 5780885 | Kepler-7 b | 4.885489 | 4.8849 | 1/41 | 1 048 | 62 |

**Yorum.**
- **Gerçek ve boşluklu veride çalışıyor.** Değiştirilmemiş periyodiklik modülü, çeyrek boşlukları olan gerçek Kepler
  verisinde 12 gezegenin 12'sini doğru periyotta buldu. Bunlara 190 ppm derinlikli Kepler-10 b de dahil (veri S/N 102'ye
  karşı Z medyanı 5).
- **Periyot doğruluğu** yaklaşık 10⁻⁴ (göreli); FFA'nın taban periyot ızgarası bu çözünürlüğü belirliyor.
- **Genel p'nin hepsi en küçük değer (1/41).** Çözünürlüğü dünya sayısı sınırlıyor; sinyaller bu sınırın çok üstünde.
- **Kapsam:** Bu, modülün ayarsız çalıştığını gösterir; yeni gezegen iddiası değildir. Sıcak Jüpiterler kolay hedeflerdir.
  Gerçek veride yanlış alarm oranı burada ölçülmedi (temiz bir sıfır yıldız kümesi yok).

**43/43b P6 hakkında not.** Lovell'in 31 dosyasının hepsinin başlığı J0532+3305'tir (FRB 20121102A). Crab yaklaşık 11°
uzaktadır ve hüzmede değildir. P6, veride bulunmayan bir sinyali aradı; kurgusundan hatalıydı. Satırları silinmez; bu dal o
hatanın düzeltilmiş sınamasıdır.
