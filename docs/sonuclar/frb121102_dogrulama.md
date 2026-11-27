# FRB 121102 — katalog dışı adayların doğrulaması

Sınıflandırıcıdan bağımsız testler, ham 81.92 µs veride (seyreltme yok). Kod: `gercek/dogrulama.py`, `gercek/dogrulama_calistir.py`. Testlerin gücü, cevabı bilinen iki kontrol grubunda ölçüldü: **katalog** (sınıflandırıcının kabul ettiği ve katalogla eşleşen = gerçek darbe) ve **ters** (ters zaman adayları = kesin yanlış; sınıflandırıcıyı en çok yanıltanlar + S/N 6.5–10 arası rastgele).

**"Tutarlı" ölçütü (sonuçlardan önce sabitlendi):** tam çözünürlükte S/N ≥ 6.5, |ΔDM| ≤ 5.0 pc/cm³, en az 1 alt bantta (4 parça) S/N ≥ 5.

## 1. Testlerin gücü (kontrol grupları) ve katalog dışı adaylar

| Grup | n | Tutarlı | Tam çöz. S/N (medyan) | \|ΔDM\| medyan | ≥ 1 alt bant | ≥ 2 alt bant |
|---|---|---|---|---|---|---|
| katalog (gerçek darbe) | 80 | 96% | 11.9 | 0.7 | 100% | 90% |
| ters (kesin yanlış) | 160 | 68% | 8.2 | 0.9 | 89% | 36% |
| **katalog dışı** | 19 | 79% | 9.8 | 0.6 | 100% | 84% |

## 2. DM kümelenmesi — ampirik boş dağılım

Yanlış adayların DM dağılımı varsayılmadı, ölçüldü: tutulan günün en yüksek puanlı %10 ters adayının (637 aday) DM'lerinin 8.0%'i 560–575 penceresinde. Katalog dışı 19 adaydan 10 tanesi pencerede; yanlış olsalardı beklenen 1.5; P(≥ 10) ≈ 5e-07. Fazlalık (≈ 8) gerçek darbe sayısının kaba bir tahminidir.

## 3. Aday bazında

| Gün | t (s) | DM | S/N | Tam çöz. S/N | DM (tam) | Alt bant S/N | Anlamlı | Tutarlı |
|---|---|---|---|---|---|---|---|---|
| 57644 | 2852.28 | 564.3 | 7.7 | 8.4 | 564.0 | 2.9, 8.5, 7.8, 2.9 | 2 | evet |
| 57644 | 3286.18 | 545.7 | 10.8 | 15.5 | 560.2 | 9.0, 8.8, 4.3, 9.4 | 3 | hayır |
| 57644 | 3286.92 | 536.6 | 14.3 | 16.7 | 534.5 | 11.3, 3.1, 4.4, 17.7 | 2 | evet |
| 57644 | 3287.40 | 456.1 | 14.0 | 14.0 | 470.8 | 7.0, 15.5, 4.7, 5.4 | 3 | hayır |
| 57644 | 3297.00 | 637.4 | 9.8 | 17.4 | 638.4 | 9.7, 10.4, 9.0, 16.0 | 4 | evet |
| 57644 | 3298.34 | 586.8 | 11.0 | 13.4 | 587.3 | 9.6, 6.6, 5.9, 8.0 | 4 | evet |
| 57644 | 3486.33 | 464.2 | 19.8 | 21.2 | 451.4 | 28.3, 6.8, 6.5, 8.4 | 4 | hayır |
| 57644 | 4527.04 | 566.6 | 6.9 | 7.6 | 567.2 | 3.6, 8.2, 3.7, 2.6 | 1 | evet |
| 57644 | 5803.40 | 535.6 | 8.4 | 10.3 | 535.4 | 11.9, 5.5, 3.7, 4.7 | 2 | evet |
| 57644 | 5838.83 | 535.3 | 11.1 | 12.6 | 535.5 | 13.4, 4.6, 6.9, 7.9 | 3 | evet |
| 57645 | 127.92 | 567.2 | 7.3 | 7.7 | 568.7 | 3.2, 6.6, 7.8, 3.0 | 2 | evet |
| 57645 | 931.81 | 572.2 | 6.6 | 7.2 | 572.5 | 6.1, 4.1, 2.4, 2.9 | 1 | evet |
| 57645 | 1373.98 | 564.5 | 7.7 | 8.0 | 564.2 | 6.7, 5.3, 3.2, 3.0 | 2 | evet |
| 57645 | 2226.55 | 565.8 | 7.1 | 7.5 | 568.6 | 2.8, 6.7, 5.9, 3.4 | 2 | evet |
| 57645 | 3560.62 | 570.5 | 6.9 | 7.4 | 570.4 | 6.8, 5.2, 2.9, 3.0 | 2 | evet |
| 57645 | 3582.53 | 570.5 | 8.0 | 8.1 | 570.6 | 2.7, 4.2, 7.5, 8.7 | 2 | evet |
| 57645 | 3657.56 | 565.2 | 9.2 | 9.8 | 568.1 | 5.1, 4.2, 7.4, 4.5 | 2 | evet |
| 57645 | 3990.70 | 599.5 | 15.2 | 21.3 | 599.6 | 3.3, 21.7, 13.8, 9.7 | 3 | evet |
| 57645 | 4511.48 | 568.2 | 6.0 | 6.2 | 567.1 | 4.0, 5.3, 3.4, 3.6 | 1 | hayır |

## 4. Keşifsel: S/N eşleştirilmiş karşılaştırma ve karışım tahmini

**Önceden sabitlenmedi** (sonuçlar görüldükten sonra yapıldı): katalog grubu daha parlak olduğundan S/N ≤ 10 alt kümeleri karşılaştırıldı. Katalog dışı grup gerçek (oran a) ve yanlış (oran b) adayların karışımıysa, gözlenen oran c için gerçek kesri f = (c − b) / (a − b).

| Ölçü (S/N ≤ 10) | katalog (a) | ters (b) | katalog dışı (c) | f = (c−b)/(a−b) |
|---|---|---|---|---|
| tutarlı | 0.97 (n=29) | 0.71 (n=135) | 0.92 (n=12) | 0.81 → ≈ 10 gerçek |
| ≥ 2 alt bant | 0.86 (n=29) | 0.25 (n=135) | 0.75 (n=12) | 0.82 → ≈ 10 gerçek |

## Yorum ve sınırlar

- **Önceden sabitlenen "tutarlı" ölçütünün gücü düşük:** geçen oranı kesin yanlışlarda %68, gerçek darbelerde %96. Bu yüzden tek tek adaylar bu testlerle **doğrulanamaz**.
- **Toplu kanıt güçlü:** ampirik boş dağılımla DM kümelenmesi P ≈ 5e-07; fazlalık ≈ 8 aday. Keşifsel karışım tahmini (yukarıda) de zayıf adayların kabaca yarısının gerçek olduğuyla uyumlu.
- Makale için doğru ifade: "yayımlanmış katalogda olmayan ~10 aday; DM dağılımları gerçek darbe nüfusuyla uyumlu (P ≈ 1e-9), tek tek doğrulanmadı".
- Bir aday "tutarlı" ise, testlerin gerçek darbelerde ve kesin yanlışlarda verdiği oranlar o adayın gerçek darbe olma olasılığını yükseltir ama kanıtlamaz; sonuç hâlâ **aday**dır. Bağımsız bir araçla (Heimdall/PRESTO) yeniden arama ve katalog yazarlarının görüşü gerekir.
- Testler ve sınıflandırıcı aynı veriyi kullanır; tam bağımsız değildir (ama farklı çözünürlük ve farklı istatistik).
- Bilinen ayrıntı: taramadaki `aday_ara`, dedisperse serinin eksik kanallı kuyruğunu σ hesabına katar (S/N hafif şişik; ileri ve ters adaylar aynı biçimde etkilenir). Doğrulama testlerinde bu bölge dışarıda.
