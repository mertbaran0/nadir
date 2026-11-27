# 14. Dal — Dava dosyası: tek tek aday için kalibre edilmiş kanıt birleştirme (ön kayıt)

Tarih: 10 Kasım 2026 · Dal: `dal-14-dava-dosyasi` · Kaynak: beyin fırtınası 3 (kullanıcının dedektif benzetmesi) + literatür (Foster ve ark. 2018, "Verifying and Reporting Fast Radio Bursts", arXiv:1808.07809).

Bu belge, kanıt testlerinin sonuçları görülmeden ÖNCE commit edildi.

## Soru

13. dal topluca güçlü kanıt verdi: 29 katalog dışı adayın 20'si DM penceresinde. Ama bir adaya tek başına "gerçek" denemedi.

Bu dalın sorusu: Birbirinden olabildiğince bağımsız kanıtları, gücü ölçülmüş biçimde birleştirerek tek tek adaylar için **gerçek / yanlış / bilinmiyor** kararı verilebilir mi?

## Gruplar (13. daldan, değişmeden)

- **G (gerçek):** svd_prizma + sınıflandırıcının kabul ettiği ve katalogla eşleşen adaylar.
- **Y (kesin yanlış):** ters zaman adayları. 13. daldaki aynı seçim: sınıflandırıcıyı en çok yanıltan 40 aday, artı S/N 6.5–10 arasından rastgele 40 aday, gün başına.
- **A (incelenen):** 29 katalog dışı aday.

Kalibrasyon yalnız G ve Y ile yapılır. A kalibrasyonda hiç kullanılmaz.

**S/N farkı.** G grubu, A grubundan daha parlak. Bu farkı azaltmak için kalibrasyonda yalnız tarama S/N'si ≤ 12 olan G ve Y adayları kullanılır.

## Kanıtlar (kullanıcının benzetmesi → test)

Hepsi ham 81.92 µs veride, adayın tam çözünürlükte bulunan zamanı ve DM'i (13. dal) etrafında hesaplanır. Y grubu ters yönde, yani zaman çevrilmiş kesitte hesaplanır.

| Kod | Benzetme | İstatistik |
|---|---|---|
| K1 | Kesilmemiş kamera kaydı | **a)** Hiç temizlenmemiş, yalnız normalleştirilmiş veride adayın DM'inde kutu S/N'si. **b)** SVD'nin çıkardığı bileşende aynı ölçüm. Rapor edilen: S/N_ham ve S/N_bileşen / S/N_temiz oranı. |
| K2 | Parmak izi | Aktif bant 8 alt banda bölünür; her alt bantta varış zamanı ölçülür. t(ν) = t0 + k(ν^α − ν_ref^α) ağırlıklı en küçük kareler ile uydurulur. İstatistik \|α + 2\| / σ_α. Ayrıca Δχ² (ν⁻² sabit ile α serbest karşılaştırması). Foster ve ark.'nın dağılım yasası model seçimine karşılık gelir. |
| K3 | Eşkal | Tam çözünürlükteki genişlik, tayfın Gauss uydurmasından merkez frekans ve FWHM bant genişliği. |
| K4 | Ses teşhisi | Dedisperse edilmiş dinamik tayf (8 alt bant × 64 zaman örneği, adaya hizalı, z-normalleştirilmiş), düz vektör olarak. Sınıflandırıcının 12 özelliğinden farklı bir temsil. |
| K5 | Mazeret | **a)** Aynı zamanda DM 0'daki S/N ile adayın DM'indeki S/N oranı. **b)** Negatif DM'de (−DM) aynı zamanda S/N. **c)** En parlak kanalın, toplam darbe enerjisindeki payı. Foster: DM deneme uzayı, özellikle negatif DM. |
| K6 | Kaydın öncesi/sonrası | ±30 s penceredeki kanal ortalaması std'sinin dosya geneli medyan değerine oranı. Foster: kazanç kararlılığı. |

Yalnız raporlanır, kanıta katılmaz: aşağı kayma ("hüzünlü trombon"; alt bant varışlarının ν⁻² sonrası kalıntı eğimi). Düşük S/N'de güvenilmez.

## Kalibrasyon ve birleştirme (önceden yazılı)

1. **Olabilirlik oranı.** Her kanıt için LR = p(x | G) / p(x | Y).
   - Tek boyutlu kanıtlarda (K1–K3, K5, K6 alt istatistikleri): çekirdek yoğunluk kestirimi. Bant genişliği Silverman kuralıyla seçilir. log LR, ±log(20) ile kırpılır; tek bir kanıt 20 kattan fazla ağırlık taşıyamaz.
   - K4 için: G ve Y'deki k = 7 en yakın komşu (kosinüs uzaklığı) arasındaki G oranından LR, (n_G + 1)/(n_Y + 1) düzeltmesiyle.
2. **Bağımsızlık.** G ∪ Y üzerinde kanıtların log LR'leri arasında Spearman |ρ| > 0.5 olan çiftler tek kanıt sayılır. Bu durumda daha yüksek AUC'lu olan kalır.
3. **Birleşik puan.** log LR toplamı + önsel log oran. Önsel 0.5 (log oran 0), bilgisiz. 13. daldaki toplu tahmin önsel olarak kullanılmaz; böylece sonuçlar ondan bağımsız kalır.
4. **Karar.**
   - Sonsal ≥ 0.95 → **gerçek**
   - Sonsal ≤ 0.05 → **yanlış**
   - Arada kalan → **bilinmiyor**
5. **Sınama.** G ve Y'de birini dışarıda bırakarak (leave-one-out): her öğe dışarıda bırakılır, kalibrasyon kalanlarla yeniden yapılır, öğeye karar verilir.

## Hipotez (önceden yazılı)

**H5.** Leave-one-out sınamasında "gerçek" kararı verilen G ∪ Y öğelerinin en az %95'i gerçekten G'dir (kesinlik ≥ 0.95). Ayrıca G öğelerinin en az %30'u "gerçek" kararı alır; yani dosya hep "bilinmiyor" diyerek kaçamaz.

- H5 tutarsa dava dosyası A grubuna uygulanır ve aday başına karar raporlanır.
- H5 tutmazsa A'ya verilen kararlar yalnız **keşif niteliğinde** raporlanır ve bulgu olarak yazılmaz.

## Ayrı tanık (sonra eklenecek)

Kör teşhis sayfası (kullanıcı): G, Y ve A'dan karışık, etiketsiz resimler. Kullanıcının G ve Y üzerindeki isabeti ölçülür ve bu bir LR'ye çevrilir. Dosyaya ayrı bir kanıt olarak, ayrı bir sürümde eklenir. Bu, H5'in ilk sınamasını etkilemez.

## Dosyalar

- `gercek/kanit.py`: K1–K6 hesapları.
- `gercek/dava.py`: kalibrasyon, bağımsızlık, birleştirme, LOO, rapor.
- `testler/gercek/test_kanit.py`, `testler/gercek/test_dava.py`: önce yazılır.
- Sonuçlar: `docs/sonuclar/dava_dosyasi.md`.

## Değişiklik notu 1 (10 Kasım 2026; gerçek veri kanıtları HİÇ hesaplanmadan, sentetik birim testinde fark edildi)

Bağımsızlık adımında Spearman |ρ| artık **grup içinde** hesaplanır: G içinde ve Y içinde ayrı ayrı bakılır, ikisinden büyük olanı alınır. Eski kural birleşik G ∪ Y kümesinde hesaplıyordu.

Gerekçe: birleşik kümede iki bağımsız ama bilgili kanıt, etiket yüzünden ilişkili görünür (ikisi de G'de yüksek). Bu yüzden eski kural her iyi kanıt çiftini tek kanıt sayardı. Naif log LR toplamının gerektirdiği şey koşullu bağımsızlıktır, yani grup içindeki bağımsızlık. Eşik (0.5) ve diğer her şey aynı kaldı.
