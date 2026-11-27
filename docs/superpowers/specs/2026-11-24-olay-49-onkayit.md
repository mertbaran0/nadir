# 49. Dal — Tek (ya da iki) dönemlik olay: sayım verisinde leave-one-out beta-binom (ön kayıt)

Tarih: 24 Kasım 2026. **Hiçbir 49 sonucu görülmeden yazıldı. KIC 3542116 verisi henüz indirilmedi.**

## Neden

47c'de motor KIC 8462852'nin bilinen sönümlerini bulamadı (P = 0.39). İki neden var:
1. Basamak istatistiği kalıcı değişim arar; olaylar tek çeyreklik.
2. Doluluğun se'si parçalar arası saçılmadan alındı. Olay tek parçaya düştüğü için se ≈ değer oldu.

Doluluk aslında bir **sayımdır**: n_e kadansın k_e'si eşiğin altında. 48'in dersine göre bir olay kendi referansını
şişirmemelidir.

## Yöntem (`cekirdek/olay.py`; alana bağımsız, girdi dönem başına (k_e, n_e))

- **Beta-binom momentler:** p̂ = Σk/Σn, taban 0.5/Σn. R = Σ (k − n p̂)² / (n p̂ (1 − p̂)) / (E − 1).
  n₀ = (Σn − Σn²/Σn)/(E − 1). ρ̂ = max(0, (R − 1)/(n₀ − 1)). ρ̂ = 0 ise binom kullanılır.
- **Blok:** tek dönem (L = 1) ya da iki komşu dönem (L = 2). Blok için k_B = Σk, n_B = Σn.
- **Leave-one-out kuyruk p'si:** p_B = P(K ≥ k_B), K ~ BetaBinom(n_B; p̂, ρ̂). (p̂, ρ̂) blok **dışındaki** dönemlerden
  kestirilir. α = p̂(1 − ρ̂)/ρ̂, β = (1 − p̂)(1 − ρ̂)/ρ̂.
- **İstatistik:** O = max_B (−log₁₀ p_B), tüm L = 1 ve L = 2 blokları üzerinde.
- **Genel p (parametrik önyükleme):** (p̂, ρ̂) **tüm** dönemlerden kestirilir; bu sıfır altında geçerli ve olay varsa tutucu
  bir seçimdir. 999 seri k*_e ~ BetaBinom(n_e; p̂, ρ̂) üretilir ve aynı O hesaplanır. p = (1 + #{O* ≥ O})/1000.
- **Olay dönemleri:** L = 1 p_e'lerine BH uygulanır (q = 0.10, dönemler üzerinde). Bu, yalnız genel p ≤ 0.05 ise raporlanır.
- **Korunum:** k_e = n_e p̂_{−e} + fazla_e, her dönem için.

## Modül

`moduller/isik/donem.py`'ye `ceyrek_sayim` eklenir. Aynı z < −5 tanımıyla k_e ve n_e döndürür (47c ile aynı kalite ve
normalizasyon).

## Sentetik üreteç

- E = 18; n_e KIC 8462852'nin çeyrek kadans sayılarıdır (desen olarak).
- p₀ ~ log-U(10⁻⁴, 3·10⁻³), ρ ~ U(0, 5·10⁻⁴). k_e ~ BetaBinom.
- Olay eklemesi: dönem başına Δk = round(f · n_e), f ~ U(0.01, 0.04). Tavan n_e'dir.

## Kapılar (sentetik)

- **E1 (sıfır):** 1000 olaysız seri (rng 70000 + i, önyükleme 71000 + i). Genel p ≤ 0.05 oranı ≤ 0.07 olmalı.
- **E2 (tek dönem):** 500 seri (72000 + i, önyükleme 72500 + i), rastgele bir dönemde olay.
  - Saptama (p ≤ 0.05) ≥ 0.80.
  - Saptananlarda argmax bloğu olay dönemini içermeli: ≥ 0.90.
- **E3 (iki komşu dönem):** 500 seri (73000 + i, önyükleme 73500 + i). Yarısında olay son iki dönemde (16–17), yarısında
  rastgele bir komşu çiftte.
  - Saptama ≥ 0.80.
  - argmax bloğu olay bloğuyla örtüşmeli: ≥ 0.80.
- **E4 (çok olay):** 500 seri (74000 + i, önyükleme 74500 + i), rastgele 3 dönemde olay.
  - Saptama ≥ 0.80.
  - Olay dönemlerinden BH ile işaretlenenlerin ortalama oranı ≥ 0.60.
  - Seri başına yanlış işaret ortalaması ≤ 0.5.
- **E5 (korunum):** ≤ 1e-9.

## Kör gerçek sınama (KIC 3542116; indirme kullanıcı onayıyla, kapılardan sonra)

- **Bilinen cevap:** Rappaport ve ark. 2018 (MNRAS 474, 1453; doi:10.1093/mnras/stx2735) Tablo III'teki 6 sönüm
  (BKJD 139.98, 742.45, 792.78, 991.95, 1175.62, 1268.10). Bunlar veri okunmadan çıkarıldı. Çeyrek sınırları KIC 8462852
  başlıklarından alındı (TSTART/TSTOP aynı). Buna göre bilinen çeyrekler **{Q1, Q8, Q10, Q12, Q13}**. Derinlikler 491–1900 ppm,
  süreler yaklaşık 1 gün.
- **R1:** genel p ≤ 0.05.
- **R2:** BH ile işaretlenen çeyreklerin en az 3'ü bilinen kümede.
- **R3:** bilinen küme dışında işaretlenen çeyrek ≤ 1.
- Önyükleme tohumu 75000. Sayım modülü 47c ile aynıdır, eşik −5.

## Betimleyici (kör değil)

KIC 8462852'de aynı istatistik uygulanır: genel p, işaretlenen çeyrekler. 47c değerleri görüldüğü için **kapı değildir**.

## Çapraz doğrulama

MATLAB (`matlab/olay_capraz.m`) bağımsız olarak şunları hesaplar:
- beta-binom momentleri,
- leave-one-out blok p'leri,
- O ve BH işaretleri.

5 sabit seride fark ≤ 1e-9 olmalı. Önyükleme sayıları Python'dan aktarılırsa genel p eşit çıkmalı.

## Sınırlar

Ölçü hâlâ eşik altı kadans **sayısıdır**, derinlik değildir; çok sığ olaylar −5σ eşiğini aşmayabilir. Komşu olmayan çok
dönemli olaylar ayrı bloklar olarak görünür. Beta-binom momentler az dönemde gürültülüdür.

## Raporlama

Tutmayan kapılar olduğu gibi yazılır.

## Uygulama notu (24 Kasım 2026, hiçbir kapı sonucu görülmeden)

- **Maskeleme düzeltmesi.** Birim testi (3 olaylı seri) tasarım hatası gösterdi: genel p = 0.86. Nedeni: diğer olaylar her
  dönemin leave-one-out referansında ρ̂'yi şişiriyordu; önyükleme de tüm dönemlerden kestirildiği için aynı sorunu taşıyordu.
- **Eklenen yinelemeli kırpma.**
  - Başlangıçta k/n oranı medyanın üstündeki dönemler dışarıda tutulur.
  - Her turda, kırpılmayan dönemlerden kestirilen referansa göre L = 1 p'si < 0.01/E olan dönemler kırpılır. En çok 5 tur
    yapılır ya da küme değişmeyince durulur.
  - Blok p'leri ve beklenenler, blok ve kırpılan dönemler dışından kestirilir. Kalan dönem sayısı 3'ün altına düşerse
    yalnız blok dışarıda bırakılır.
  - Önyükleme (p̂, ρ̂)'yi kırpılmayan dönemlerden alır ve her önyükleme serisine aynı yordamı (kırpma dahil) uygular.
- **Geliştirme denetimi.** Kapı tohumlarından ayrı 100 sıfır seride (rng 900 + i, önyükleme 1900 + i, 199 önyükleme) red
  oranı 0.07 çıktı. Bu bir kapı değildir; E1 ayrıca ölçülür.
- **Hız.** Sentetik kapılar 6 süreçle, düşük öncelikte koşulur. Sayım `ceyrek_sayim` ile parçasız yapılır (k = z < −5 kadans
  sayısı).

## Hata düzeltmesi (24 Kasım 2026, ilk koşu sonuçları GÖRÜLDÜKTEN sonra)

- **Ne oldu:** MATLAB çapraz doğrulaması kaldı (O farkı 284, 2 blok farkı). Neden: `scipy.stats.betabinom.sf` küçük kuyrukta
  1 − cdf iptaline uğruyor ve ≈ 8.5·10⁻¹² tabanına takılıyor (gerçek değer ör. 10⁻²⁴). Bu, ön kayıttaki tanımdan
  (p_B = P(K ≥ k_B)) bir **uygulama sapmasıdır**; yöntem değişmez.
- **Düzeltme:** kuyruk log-toplamla hesaplanır (MATLAB ile aynı tanım).
- **İlk koşunun sonuçları** (`data/olay/*_v1.json`) saklanır ve raporlanır:
  - E1 0.097 (X), E2 0.99/1.00, E3 0.994/1.00, E4 0.996/0.996/0.464, E5 0.
  - Kör KIC 3542116: p = 0.001, işaretli {1, 8, 10, 12, 13}.
- **Kapılar aynı tohumlarla yeniden koşulur.** Ön kayıtlı karar düzeltilmiş koşudan verilir; iki koşu yan yana yazılır.
