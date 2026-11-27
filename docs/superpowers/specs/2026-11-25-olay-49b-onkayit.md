# 49b. Dal — Olay istatistiğinin kalibrasyonu: sıkı eşikli önyükleme referansı (ön kayıt)

Tarih: 25 Kasım 2026. **Hiçbir 49b kapı sonucu görülmeden yazıldı.** Aşağıdaki geliştirme sonuçları kapı tohumlarından ayrı
tohumlarla (90000–95999) alındı ve görüldü; kapı tohumları (80000–84999) hiç kullanılmadı.

## Neden

49'da E1 tutmadı. Olay yokken genel p ≤ 0.05 oranı 0.097, p ≤ 0.01 oranı 0.060 çıktı (`docs/sonuclar/zaman_degisim.md` §49).

**Tanı** (geliştirme, 400 sıfır seri, rng 90000 + i):
- Önyükleme (p̂, ρ̂)'yi 0.01/E eşikli kırpmadan sonra kalan dönemlerden alıyordu.
- Olay yokken de serilerin yaklaşık %11'inde kırpma en uç dönemleri çıkarıyor. Bu dönemler R'ye en çok katkıyı verdiği için
  ρ̂ gerçeğin 0.73'üne iniyor (tüm dönemlerden 0.90).
- Sonuç: önyükleme dünyası gerçekten daha az dağınık, gözlenen O uç görünüyor.

**Denenen seçenekler** (geliştirme; önyükleme 199; sıfır 300–400, tek olay 60, üç olay 60–150 seri):

| Önyükleme referansı | Sıfır p ≤ 0.01 / 0.05 / 0.10 | Tek olay saptama (0.05) | Üç olay saptama (0.05) |
|---|---|---|---|
| 0.01/E kırpma (49) | 0.030 / 0.067 / 0.107 | 1.00 | 1.00 |
| Tüm dönemler (49 ön kaydının ilk metni) | 0.000 / 0.023 / 0.073 | 0.03 | 0.03 |
| **10⁻⁶ eşikli kırpma** | **0.008 / 0.030 / 0.072** | **0.98** | **0.95** |

İleri arama (dönemleri tek tek geri ekleme) 10⁻⁶ eşikle aynı ρ̂ oranını verdi (0.88). Daha karmaşık olduğu için seçilmedi.

## Yöntem değişikliği (yalnız önyükleme referansı)

- O istatistiği, blok p'leri, 0.01/E kırpması ve BH işaretleri **49 ile aynıdır**.
- Önyükleme referansı için kırpma 10⁻⁶ eşikle yapılır (aynı sağlam başlangıç, en çok 5 tur):
  T₆ = `kirp(k, n, esik=1e-6)`; (p̂₀, ρ̂₀) = `bb_moment(k[~T₆], n[~T₆])`. Kalan dönem sayısı 3'ün altındaysa tüm dönemler
  kullanılır.
- 999 önyükleme serisi k*_e ~ BetaBinom(n_e; p̂₀, ρ̂₀). Her seriye 49'daki O yordamı uygulanır (0.01/E kırpma dahil).
- `sina_olay(..., ref_esik=1e-6)`. 49 sonuçlarının yeniden üretilebilmesi için `ref_esik=None` eski davranışı verir.

## Sentetik üreteç

49 ile aynıdır: E = 18, n_e KIC 8462852 deseni, p₀ ~ log-U(10⁻⁴, 3·10⁻³), ρ ~ U(0, 5·10⁻⁴), olay Δk = round(f·n_e),
f ~ U(0.01, 0.04).

## Kapılar (yeni tohumlar)

- **F1 (sıfır):** 1000 olaysız seri (rng 80000 + i, önyükleme 81000 + i).
  - p ≤ 0.05 oranı ≤ 0.07, **ve**
  - p ≤ 0.01 oranı ≤ 0.02.
- **F2 (tek dönem):** 500 seri (82000 + i, önyükleme 82500 + i). Saptama (p ≤ 0.05) ≥ 0.80; saptananlarda argmax blok olay
  dönemini içerir ≥ 0.90.
- **F3 (iki komşu dönem):** 500 seri (83000 + i, önyükleme 83500 + i); yarısı son iki dönemde (16–17), yarısı rastgele çiftte.
  Saptama ≥ 0.80; argmax blok olay bloğuyla örtüşür ≥ 0.80.
- **F4 (üç olay):** 500 seri (84000 + i, önyükleme 84500 + i). Saptama ≥ 0.80; BH ile işaretlenen olay dönemi oranı ≥ 0.60;
  seri başına yanlış işaret ≤ 0.5.
- **F5 (korunum):** ≤ 1e-9.

## Çapraz doğrulama

MATLAB (`matlab/olay_capraz.m`) 5 sabit seride 10⁻⁶ eşikli kırpma kümesini ve (p̂₀, ρ̂₀)'yu bağımsız hesaplar.
Küme aynı, (p̂₀, ρ̂₀) farkı ≤ 1e-12 (göreli) olmalı. 49'daki O ve blok denetimi de yinelenir.

## Gerçek veri (betimleyici, kapı değil)

KIC 3542116 ve KIC 8462852 aynı tohumlarla (75000, 75001) yeniden koşulur. KIC 3542116'nın cevabı 49'da görüldüğü için bu
**kör değildir**. Yalnız işaretlenen kümenin değişip değişmediği raporlanır.

## Sınırlar

- 10⁻⁶ eşiği sentetik olay büyüklüklerine (f ≥ 0.01) göre seçildi. Daha zayıf olaylarda olay referansta kalabilir ve
  önyükleme tutucu olur; bu güç kaybı demektir, yanlış alarm değil.
- Beta-binom moment kestiricisi 18 dönemde hâlâ aşağı yanlı ve gürültülü (ρ̂/ρ ≈ 0.9). Kalibrasyon yalnız bu üreteç ailesi
  için ölçülür.

## Raporlama

Tutmayan kapılar olduğu gibi yazılır. 49 sonuçları silinmez; 49b yan yana raporlanır.
