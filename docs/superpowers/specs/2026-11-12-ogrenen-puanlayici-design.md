# 23. Dal — Öğrenen puanlayıcının gerçek veride eğitilmesi ve çekirdeğe bağlanması (ön kayıt)

Tarih: 12 Kasım 2026 · Yol haritası: 6a (imza tarayıcı) · Kod: `gercek/ogrenen_puanlayici.py`, `cekirdek/puanlayici.py`
(`BirlesikPuanlayici`) · Testler: `testler/test_ogrenen_gercek.py`.

## Durum ve dürüstlük notu

- Bu ön kayıt iki aşamada yazıldı: (1) yöntem ve ölçütler (bu bölümler), (2) eğitim kısmında yapılan **ön ölçüm** ve ondan
  türetilen sayısal eşikler (aşağıda "Ön ölçüm" bölümü). Asıl sınama bu iki bölüm yazıldıktan SONRA çalıştırılır;
  sonuç görüldükten sonra eşik değiştirilmez.
- Aynı iki gün (FRB 121102, 57644 ve 57645) önceki dallarda defalarca kullanıldı; özellikler, sıfır dünyalar ve katalog
  eşleşmesi yeni değil. Bu dalın sınaması bu yüzden **"aynı veride, ön kayıtlı, gün bazlı çapraz"** düzeyindedir; yeni ve
  bakılmamış bir gözlemde doğrulama değildir.
- Ön ölçüm 57644 gününün eğitim kısmında yapılır (aşağıda). Bu, "57644'ü sına" katının 57644 kataloğunu bir kez görmüş
  olması demektir. Temiz kat "57645'i sına"dır (57644'le eğitilir); iki kat ayrı ayrı da raporlanır.

## Amaç

Çekirdeğin öğrenen puanlayıcısı (`OgrenenPuanlayici`, 7. dal) şimdiye dek yalnız sentetik bileşenlerle eğitildi. Bu dalda:
1. Puanlayıcı FRB 121102 adaylarının **gerçek özellikleriyle** eğitilir (12 özellik, `gercek/aday_ozellik.py`; mevcut
   kümelerden okunur, yeni özellik hesaplanmaz).
2. Kural tabanlı puanlayıcı ile öğrenen puanlayıcı tek bir `Scorer` olarak birleşir (`BirlesikPuanlayici`): kural, bileşenin
   türünü (provenance) söyler; öğrenen model yalnız kendi kapsamındaki imzalar (FRB tek darbe / yanlış alarm) arasında
   olasılığı dağıtır. BİLİNMİYOR her zaman yarışır. Çekirdek döngüsü (`cekirdek/dongu.py: run`) herhangi bir `Scorer` alır;
   değişiklik gerekmez. Geriye uyum: kapsam dışı bileşenlerde dağılım kural tabanlıyla birebir aynıdır.
3. Kova kararları (aday / bilinen yanlış alarm / BİLİNMİYOR) bu birleşik dağılımdan verilir; hiçbir aday silinmez
   (`BucketStore`'da durur, geçmişi yazılır).

## Veri ve etiketler

- **İleri adaylar:** `data/gercek/siniflandirici_svd_prizma/kume.csv`, `kaynak = ileri_aday` (SVD prizma, S/N ≥ 6,
  kurallardan geçen; 670 aday). Etiket: katalogla (Aggarwal ve ark. 2021) bire bir eşleşen (|Δt| ≤ 0.05 s,
  `gercek.kiyas.eslestir`) = **gerçek (1)**. Eşleşmeyenler **etiketsiz**: eğitimde kullanılmaz (bir kısmı katalogun
  kaçırdığı gerçek darbe olabilir), yalnız puanlanır.
- **Sıfır dünya adayları:** `data/gercek/dunya/kume.csv`, `kaynak = dunya_aday`, ileri dünyalar d1–d24 = **yanlış (0)**.
  Roller (15. daldaki gibi): d1–d8 eğitim (A), d9–d20 eşik (B), d21–d24 kontrol (C). td dünyaları kullanılmaz (Ek 1
  teşhisi: geçersiz kontrol). Parlak darbe maskesi 15. daldaki gibi (ileri S/N ≥ 15 adayların ±2 s'si dışarıda).
- **Eklenen darbeler (isteğe bağlı olumlu):** aynı dosyada `kaynak = ekleme` (A dünyalarına eklenen sentetik darbeler, 1).
  Kullanılıp kullanılmayacağı ön ölçümde seçilir (aşağıda).

## Yöntem (gün bazlı çapraz)

Her sınanan gün g için öbür gün h ile eğit:
- Olumlu: h'nin katalogla eşleşen ileri adayları (+ seçilirse h'nin eklenen darbeleri). Olumsuz: h'nin A dünya adayları.
- Model: `cekirdek.ogrenme` (lojistik regresyon ve MLP; %20 doğrulama NLL'siyle seçim, sıcaklık ölçekleme) — 8./15. daldaki
  `siniflandirici.egit` ile aynı tarif; ek olarak Mahalanobis açık küme (alt/üst yüzdelik 95 / 99.9, doğrulama örneklerinden).
- Model paketi `data/gercek/ogrenen/model_sina_<g>.json` olarak kaydedilir (git'e girmez).
- Eşik: g'nin B dünya adaylarının aday puanından, **saatte ≤ 1 yanlış alarm** (`siniflandirici.puan_esigi`, süre = 12 ×
  maskeli saat).
- Sınama: g'nin ileri adayları puanlanır; eşiği geçenler katalogla eşlenir.

**Aday puanı ve kova kararı.** Birleşik dağılım: {RF imzaları, `yanlis_alarm`, BİLİNMİYOR}. Aday puanı ön ölçümde
iki seçenekten seçilir: (a) P(frb_tek_darbe), (b) 1 − P(yanlis_alarm) (= FRB + BİLİNMİYOR; "bilinen yanlış değil").
Karar: BİLİNMİYOR ≥ en büyük bilinen imza → **BİLİNMİYOR**; değilse puan ≥ eşik → **aday**; değilse **bilinen** (yanlış alarm).
Geri kazanım ve yanlış alarm sayımında "kabul" = aday puanı ≥ eşik (incelemeye giden); eşik B dünyalarında aynı tanımla
seçildiği için yanlış alarm hızı tutarlıdır. Kova dağılımı ayrıca raporlanır.

**Kural tabanlı karşılaştırıcı.** `RuleBasedScorer` her tek darbe bileşenine aynı dağılımı verir (provenance = tek_darbe →
P(frb) = 1); kendi başına sıralayamaz. Hattın bugünkü kuralı bu kova kararının üstüne **S/N eşiği** koymaktır. Bu yüzden
karşılaştırıcı = RuleBasedScorer kovası + S/N sıralaması; eşiği aynı biçimde g'nin B dünyalarından seçilir.

## Ölçütler (sınamalar)

- **K1 — geri kazanım, aynı yanlış alarm hızında:** iki gün toplamında, öğrenenin bulduğu katalog darbesi kural tabanlıdan
  fazla (eşleştirilmiş McNemar, tek yönlü, p < 0.05) **ve** öğrenenin geri kazanım oranı (payda: ileri adaylar arasında
  katalogla eşleşenler) ≥ R_min. R_min ön ölçümden gelir.
- **K2 — kalibrasyon:** g'nin etiketli kümesinde (katalogla eşleşen ileri adaylar = 1, C dünya adayları = 0) ikili
  P(frb) için ECE (10 kutu, `cekirdek.ogrenme.ece`); iki katın örnekleri birlikte. ECE ≤ E_max. E_max ön ölçümden gelir.
- **K3 — BİLİNMİYOR'un açık küme davranışı (C dünyaları d21–d24):** C dünya adaylarında karar = BİLİNMİYOR oranı ≤ U_max
  (dağılım içi örneklerde BİLİNMİYOR seyrek kalmalı; açık küme sıradan yanlışları "bilinmiyor"a yığmamalı). U_max ön
  ölçümden gelir.
- **K4 — yanlış alarm hızının kontrolde korunması:** B eşiğini aşan C dünya adayı hızı B'dekiyle uyumlu (koşullu binom,
  çift yönlü p ≥ 0.01; 15. daldaki S3 ile aynı ölçüt; anlamlılık düzeyi, tahmin değil).

Yalnız raporlananlar (karar yok): katlara göre sayılar; BİLİNMİYOR oranı katalog adaylarında, katalog dışı ileri adaylarda;
katalog dışı kabul edilenlerin DM 560–575 payı (hipotez, bulgu değil); 15. dal "yeni" sınıflandırıcısıyla (eklemelerle eğitim)
yan yana sayı (keşif niteliğinde).

## Ön ölçüm (eğitim kısmında; tanım)

Yalnız 57644 günü ve yalnız d1–d8 dünyaları:
- Olumsuz: d1–d4 eğitim, d5–d6 eşik ("B"), d7–d8 değerlendirme ("C").
- Olumlu: 57644'ün katalogla eşleşen ileri adayları zamana göre sıralanıp tek/çift sıraya bölünür: çiftler eğitim,
  tekler değerlendirme. Eklenen darbeler (seçenekte) yalnız d1–d4'ten.
- Dört yapılandırma: olumlu ∈ {katalog, katalog + ekleme} × puan ∈ {P(frb), 1 − P(yanlış)}. Seçim: değerlendirme
  tekleri arasında saatte ≤ 1 yanlış alarm (d5–d6 eşiği) geri kazanımı en yüksek olan; eşitlikte daha basit olan
  (katalog, P(frb)).
- Türetilen eşikler (seçilen yapılandırmayla):
  - R_min = ön ölçüm geri kazanımının Wilson %95 alt sınırı.
  - E_max = ön ölçüm ECE'sinin 1000 bootstrap'lık %95 üst yüzdeliği.
  - U_max = d7–d8 adaylarında BİLİNMİYOR oranının Wilson %95 üst sınırı.

## Değişmez kurallar

Orijinal veri ve önceki kümeler değiştirilmez; çıktılar `data/gercek/ogrenen/`. Korunum: puanlayıcı veriye dokunmaz
(`run` sonuçları kural ve birleşik puanlayıcıyla aynı bileşen/kalıntıyı vermeli; testte sınanır). Sonuç görüldükten sonra
eşik ve yapılandırma değiştirilmez.

## Ön ölçüm sonucu ve türetilen eşikler

Ön ölçüm çalıştırıldı (`.venv/Scripts/python.exe gercek/ogrenen_puanlayici.py on_olcum`; çıktı
`data/gercek/ogrenen/on_olcum.json`). Asıl sınama bu bölüm yazıldıktan sonra çalıştırılır.

Küme: 57644'ün katalogla eşleşen ileri adayları 51 (26 eğitim, 25 değerlendirme; eğitime d1–d4 eklemeleri seçenekte 967); olumsuz d1–d4 / d5–d6 / d7–d8 =
eğitim / eşik / değerlendirme (d7–d8: 442 aday); eşik süresi 2 × maskeli saat; eklenen darbe (d1–d4) seçeneği.

| Olumlu | Aday puanı | Model | Sıcaklık | Bulunan / 25 | ECE (bootstrap %95 üst) | d7–d8 BİLİNMİYOR |
|---|---|---|---|---|---|---|
| katalog | P(frb) | mlp | 0.05 | 17 | 0.019 (0.030) | 2 / 442 |
| katalog | 1 − P(yanlış) | mlp | 0.05 | **18** | 0.019 (0.030) | 2 / 442 |
| katalog + ekleme | P(frb) | mlp | 1.39 | 18 | 0.027 (0.041) | 4 / 442 |
| katalog + ekleme | 1 − P(yanlış) | mlp | 1.39 | 16 | 0.027 (0.041) | 4 / 442 |

S/N kuralı aynı kümede: 16 / 25 (eşik S/N 7.70).

**Seçilen yapılandırma (kurala göre: en çok bulan; eşitlikte listede önce gelen):** olumlu = katalog, aday puanı =
1 − P(yanlış).

**Türetilen eşikler (dondu):**
- R_min = Wilson alt (18 / 25) = **0.524**
- E_max = **0.030**
- U_max = Wilson üst (2 / 442) = **0.016**

Ön ölçümde görülen zayıflıklar (sınamadan önce yazıldı): (1) yalnız katalog olumlularıyla doğrulama kümesinde ~5 olumlu
var; sıcaklık arama sınırına (0.05) dayandı, yani olasılıklar çok sivri ve eşik 1'e çok yakın. (2) ECE, olumsuzların
baskın olduğu (25'e karşı 442) bir kümede ölçülüyor; düşük ECE kolaylıkla çıkabilir, olumlu sınıfın kalibrasyonunu
tek başına göstermez. (3) Fark küçük: 18 / 25'e karşı S/N kuralı 16 / 25.

---

## Ek 1 — Asimetrik yabancılık (26. dal; 12 Kasım 2026; asıl sınamadan ÖNCE yazıldı)

**Neden (dürüstlük notu).** 23. dalın sonuçlarından ve 25. dalın canlı taramasından sonra görüldü: en parlak katalog
darbeleri (57645'te S/N 108 ve 41, ikisi de) BİLİNMİYOR kovasına düşüyor. Teşhis: "tayf_kesir" (darbenin belirgin
göründüğü kanal oranı) parlaklıkla büyüyor; S/N 108'de standart birimde +14.7, eğitim olumlularının merkezi +2.8.
Mahalanobis uzaklığı yönden bağımsız olduğu için "beklenenden daha darbe gibi" olmak da yabancılık sayılıyor. Bu ek,
**sonuç görüldükten sonra** yazılmıştır; parlak darbelerin düzelmesi bu yüzden kanıt değil, yalnız amaçtır. Asıl sınama,
değişikliğin başka hiçbir şeyi bozmadığını gösteren güvenlik ölçütleridir.

**Yöntem (kullanıcının önerisi, beyin fırtınası 9: "A ve D'nin melezi").**
- Model ağırlıkları, ölçek, sıcaklık, açık küme merkezleri/kovaryansı/yüzdelikleri ve özellik hesabı **değişmez**;
  23. dalın kaydedilmiş kat modelleri (`model_sina_*.json`) yeniden eğitilmeden kullanılır.
- Yalnız açık küme uzaklığında, `TEK_YONLU = ("tayf_kesir",)` özelliği için değer, sınıf merkezlerinin en büyüğüyle
  sınırlanır (`min(z, tavan)`). Öbür yön ve öbür 11 özellik aynen sayılır. Uzaklık yalnız azalabilir; BİLİNMİYOR payı yalnız
  azalabilir. Başka özellik eklenmez (ör. tayf_acf1, altbant_sayi da parlaklıkla artabilir, ama kapsam dışı bırakıldı).
- Eşik, 23. daldaki **aynı yöntemle** (sınanan günün B dünyalarında saatte ≤ 1) yeniden hesaplanır.
- **Etiket (D):** kova kararı ezilmez, dağılımdan çıkar. Ayrıca "eğitim sınırı aşımı" bayrağı verilir: kural olmasaydı
  BİLİNMİYOR payı kuralla olandan büyük olacaktı (`bilinmiyor_ham > bilinmiyor`). Bayrak, arayüzde ve raporda S/N ile birlikte
  gösterilir. (Önce "tavanı aştı" tanımı düşünüldü; ön ölçümde sıradan olumluların ~%44'ünde kalktığı için anlamsız
  bulundu ve sınamadan önce bu tanıma daraltıldı.)

**Ön ölçüm (yalnız eğitim verisi; `data/gercek/ogrenen/asim_on_olcum.json`).** Her katın modeli kendi EĞİTİM gününün
A dünyalarında (d1–d8) ve eğitim olumlularında, o katın dondurulmuş eşiğiyle, kuralsız ve kurallı puanlandı:
- A dünyaları: 2921 adaydan kovası değişen 0; "aday"a dönen **0 / 2921** (Wilson üst %95 = 0.0013).
- Eğitim olumluları: 126'dan 2'si değişti (ikisi de BİLİNMİYOR → aday).

**Ölçütler (asıl sınama: sınanan günlerin B, C dünyaları ve ileri adayları; eşikler dondu).**
- **E1 — güvenlik (ana ölçüt):** C dünyalarında (d21–d24, iki kat) kuralsızdan kurallıya geçince "aday" kovasına dönen
  aday sayısı ≤ ⌈0.0013 × n_C⌉ − 1, yani n_C ≈ 1391 için **≤ 1**.
- **E2 — kayıp yok:** saatte ≤ 1 yanlış alarmda öğrenenin bulduğu katalog darbesi **≥ 91** (23. dal değeri).
- **E3 — 23. dal ölçütleri korunur:** K3 (C'de BİLİNMİYOR ≤ U_max = 0.016) ve K4 (C yanlış hızı B'yle uyumlu, p ≥ 0.01)
  yine tutar. (K2 değişmez: ECE açık küme payını kullanmaz.)
- **E4 — amaç (betimleyici; kanıt değil):** S/N ≥ 40 katalog darbelerinde (n = 3) BİLİNMİYOR sayısı; beklenen 0.
- **Rapor:** bayrak kalkan aday sayısı (katalog içi / dışı / C), kovası değişen her aday listesi.

E1, E2 ya da E3 tutmazsa asimetrik kural **benimsenmez**; canlı arayüz 23. dal kuralıyla kalır ve bu yazılır.

## Ek 2 — Asimetrik kuralda uygulama düzeltmesi (MATLAB çapraz doğrulamasının yakaladığı; 12 Kasım 2026)

Ek 1, "uzaklık yalnız azalabilir; BİLİNMİYOR payı yalnız azalabilir" diyordu. Bu iddia **yanlıştı**: Mahalanobis uzaklığı
özellikler arası ilişkiyi (kovaryans) kullandığı için tek bir özelliği kırpmak, uzaklığı bazen biraz artırabilir.
MATLAB doğrulaması (`matlab/ogrenen_dogrulama.m`, "U hic artmadi" denetimi) bunu 57644 katında yakaladı: 29 kırpılan satırdan
4'ünde uzaklık arttı (en çok +0.034), 2'sinde BİLİNMİYOR payı arttı (en çok +0.0014). Hiçbir kova kararı değişmemişti.
Python birim testi ilişkisiz rastgele veriyle yazıldığı için yakalayamamıştı.

**Düzeltme (Ek 1'in niyetine uygun: kural hiçbir zaman yabancılık eklemez):** uzaklık = min(kırpılmamış, kırpılmış).
İlişkili özelliklerle yeni bir birim testi eklendi. Ölçütler (E1–E4) ve ön ölçüm yöntemi değiştirilmedi; ön ölçüm ve asıl
sınama düzeltilmiş kuralla yeniden çalıştırıldı: ön ölçüm yine 0 / 2921; E1 0 / 1391, E2 91, E3 tuttu; değişen kovalar yine
yalnız S/N 108 ve 43 katalog darbeleri. İlk çalıştırmanın dosyaları `asim_sonuc_ek1.json`, `asim_on_olcum_ek1.json`
olarak saklandı.
