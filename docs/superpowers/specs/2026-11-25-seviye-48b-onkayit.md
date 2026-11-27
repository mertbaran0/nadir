# 48b. Dal — Seviye basamağı: 8 bit nicemleme tabanı ve permütasyon çözünürlüğü kuralı (ön kayıt)

Tarih: 25 Kasım 2026. **Hiçbir 48b kapı sonucu görülmeden yazıldı.** Aşağıdaki geliştirme sonuçları kapı tohumlarından ayrı
tohumlarla alındı ve görüldü:
- enjeksiyon dönemi ve bandı: 96000 + i,
- permütasyon: 97000 + i.

Kapı tohumları (OFS = 40000) hiç kullanılmadı.

## Neden

48'de D4 tutmadı: gerçek Lovell enjeksiyonunda seviye basamağı için saptama 0.71, doğru sınıf 0.79 (eşik 0.80).

**Tanı** (geliştirme, 60–100 enjeksiyon):
1. **Sınıf.** Yanlış sınıfların tamamı "bilinmiyor" çıktı. Seçilen model doğruydu ("basamak"), ama uyum sınaması p < 0.01
   verdi.
   - Kök neden: seviye dönem serilerinde se'lerin %31'i 10⁻⁶ tabanındaydı, oysa saçılma ≈ 3·10⁻³.
   - Seviye, 8 bitlik verinin alt bant **medyanından** (≈ 127 sayım) hesaplanıyor. Medyan tam sayıdır ve bir dosyanın 16
     parçasında çoğu zaman aynı çıkar. Parçalar arası saçılma 0, se 0, sonra taban 10⁻⁶.
   - Bu bir ölçüm modülü kusurudur: ölçü, 1 sayımlık nicemleme çözünürlüğünden daha kesin olamaz.
2. **Saptama.** 84 sınamada BH (q = 0.10) tek red için p ≤ 0.0012 ister. 999 permütasyonun en küçük p'si 0.001'dir.
   Enjeksiyonların %62'sinde p bu alt sınıra dayandı.

**Geliştirme sonuçları** (seviye / beliren; saptama, doğru sınıf):

| Ayar | Seviye | Beliren |
|---|---|---|
| 48 (taban 10⁻⁶, 999 permütasyon) | 0.75 / 0.76 | 0.95 / 1.00 |
| Yalnız 99 999 permütasyon | 0.77 / 0.70 | 0.92 / 1.00 |
| Yalnız nicemleme tabanı | 0.74 / 0.99 | 0.86 / 1.00 |
| **Taban + 9 999 permütasyon** | **0.84 / 0.96** | **0.93 / 1.00** |
| Taban + 99 999 permütasyon | 0.83 / 0.95 | 0.93 / 1.00 |

## Değişiklikler

1. **Nicemleme tabanı** (`moduller/rf/donem.py`, `dosya_ozellik(..., niceleme=True)`).
   - Alt bant b için parça medyanlarının ortalaması m_b; referans m_ref = medyan_b(m_b).
   - Taban: se_q,b = √((1/m_b² + 1/m_ref²)/12) / ln 10. Bu, 1 sayımlık tekdüze nicemlemenin log₁₀ seviyesine taşınmış
     belirsizliğidir.
   - seviye_se = max(istatistik se, se_q). Doluluk değişmez.
   - Varsayılan `niceleme=False`; 47a ve 48 sonuçları aynen yeniden üretilir.
2. **Permütasyon çözünürlüğü kuralı** (gerçek veri koşuları).
   - B, {999, 9 999, 99 999} içinden 1/(B + 1) ≤ q/(10·m) koşulunu sağlayan en küçük değerdir. m = sınama sayısı.
   - Lovell'de m = 84 için B = 9 999.
   - Permütasyon p'si her B için geçerlidir; kural yalnız çözünürlüğü belirler.
   - Sentetik kampanyalar (D1–D3) değişmez ve yeniden koşulmaz: tabana dokunmazlar ve permütasyon sınaması B'den bağımsız
     olarak geçerlidir.

## Kapılar (yeni tohumlar: OFS = 40000; enjeksiyon 92000 + i, yeniden sınama 94000 + i, gerçek sınama 93000 + j)

- **H1 (seviye):** gerçek Lovell enjeksiyonu (100). Saptama ≥ 0.80 ve doğru sınıf ≥ 0.80.
- **H2 (beliren):** aynı enjeksiyon döngüsü. Saptama ≥ 0.80 ve doğru sınıf ≥ 0.80. Düzeltme bunu bozmamalı.
- **H3 (korunum):** ≤ 1e-9.

Enjeksiyon büyüklüğü 48 ile aynı tanımdır: seviye için Δ = 3·√(τ̂² + se̅²), beliren için max(3·std, 0.05). Yeni se ile
seviye Δ'sı 48'dekinden **büyük** olabilir. Bu, 48 ile birebir karşılaştırmayı sınırlar ve raporda yazılır. Geliştirmede
Δ'nın medyanı da raporlanır.

## Betimleyici (kapı değil)

- Gerçek Lovell sınamasında (84 dizi) BH red sayısı ve sınıflar. 48'de 1 red vardı (seviye, alt bant 2, p = 0.001).
- Enjekte edilen Δ'nın 48 ve 48b'deki dağılımı.

## Çapraz doğrulama

MATLAB (`matlab/nicem_capraz.m`) küçük sabit 8 bitlik dizilerde (5 dizi) `dosya_ozellik(niceleme=True)` çıktısını
bağımsız hesaplar. seviye ve seviye_se farkı ≤ 1e-12 olmalı.

## Sınırlar

- Taban, 1 sayımlık tekdüze nicemleme varsayar. Medyanın gerçek örnekleme belirsizliği daha küçük olabilir; bu durumda
  taban tutucudur.
- Kural yalnız Lovell gerçek veri koşusuna uygulanır. BL (47b/48) zaten ayrı bir havuzlanmış sıfır kullanır.
- Rastgele yürüyüş ve "bilinmiyor" sorunu (48 betimleyici) bu dalın kapsamında değildir.

## Raporlama

Tutmayan kapılar olduğu gibi yazılır. 48 sonuçları silinmez; 48b yan yana raporlanır.
