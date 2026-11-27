# 1. Dal — Sentetik Veri Üreteci: Tasarım

Tarih: 8 Kasım 2026 · Durum: kullanıcı incelemesinde · Önkoşul: 0. dal (`dal-0-cekirdek`)
İlgili: `docs/literatur/2026-11-08-ayristirma-yontemleri.md`, `docs/literatur/2026-11-08-ozgunluk-taramasi-1.md`,
`docs/fikirler/2026-11-08-bakis-acisi-degistirme.md`

## 1. Amaç

Gerçek değeri bilinen, katman katman kurulmuş radyo zaman-frekans verisi üretmek:

1. **Kıyaslama:** Hombal ve ark. (2026, arXiv:2601.08351) deney düzenini yeniden üretebilmek. İlk makale hedefi:
   ZDMF'nin kaybettiği DM < 100 darbeleri sistemimizin kaybetmediğini göstermek (özgünlük taraması 1, bölüm 3).
2. **Stres testi:** Gerçekçi bozucularla (kırmızı gürültü, sürüklenme, kırpılma, yersel periyodik parazit) motorun
   nerede bozulduğunu bulmak (4. dal).
3. **Çoklu görüş:** Çoklu hüzme ile G1 stratejisini ve "ayrıştırılamaz → şu görüş çözer" iddiasını (aday katkı C)
   gerçek değeri bilinen veriyle sınamak.

Bu dalda yazılmayanlar: RF modülü ve ayrıştırıcılar (3. dal), kıyaslama koşusu (4. dal).

## 2. Verilen kararlar

| Karar | Seçim |
|---|---|
| Ölçek | Parametreli üreteç; geliştirme küçük ölçekte, makale koşusu tam ölçekte (Colab/sunucu) |
| Çıktı | Kendi biçimimiz (`.npz` + JSON) **ve** 8 bit SIGPROC `.fil` |
| Bozucular | İki katman: "Hombal uyumlu" + "gerçekçi"; her bozucu ayrı açılır/kapanır |
| Çoklu görüş | N hüzme (varsayılan 1) |
| Adalet | Ana karşılaştırmada herkes aynı 8 bit veriyle çalışır; kayıpsız veriyle koşu ayrı deney |
| Saklama | "Üret → kullan → sil" varsayılan; diziler yalnız seçilen vektörler için diske yazılır |

## 3. Fiziksel düzeltme: güç verisinde sönümleme yoktur

Filterbank verisi güç (genliğin karesi) ölçer; kaynaklar toplanır, birbirini söndürmez. "−sin + sin" sönümlemesi
yalnız ham gerilim verisinde olur ve bu dalın kapsamı dışındadır. Filterbank'te ayrıştırılamazlığın karşılığı
**örtüşmedir**: aynı zaman-frekans bölgesinde üst üste binen iki kaynak. Çoklu hüzme senaryosu bunun üzerine kurulur.

## 4. Katmanlı üretim

Katmanlar sırayla uygulanır. Her katman kendi katkısını kaydeder: **Δₖ = (k. katmandan sonra) − (k. katmandan önce)**.

| # | Katman | Tür | Katman grubu |
|---|---|---|---|
| 1 | Beyaz gürültü (σ = 1, float64) | toplamsal | temel |
| 2 | Darbeler: periyodik dizi (Hombal), tek FRB, pulsar | toplamsal | temel |
| 3 | Parazit K1: dar bant, geniş bant, periyodik (Hombal türleri ve şiddetleri) | toplamsal | K1 (Hombal uyumlu) |
| 4 | Parazit K2: 50 Hz şebeke harmonikleri, radar darbeleri, frekansta kayan uydu benzeri dar bant | toplamsal | K2 (gerçekçi) |
| 5 | Kırmızı gürültü: güç yasası tayfı `P(f) ∝ f^(−α)`, kanallar arası ortak kısım oranı ρ | toplamsal | K2 |
| 6 | Kazanç: durağan bant geçirgen `g₀(ν)` × zamanla sürüklenme `(1 + ε(t))` | **çarpımsal** | K2 |
| 7 | Kırpılma (ADC doyması) | **doğrusal değil** | K2 |
| 8 | 8 bit nicemleme (yalnız `.fil` için) | **doğrusal değil, kayıplı** | çıktı |

Kurallar:
- **Korunum:** Σₖ Δₖ = son veri, `≤ 1e-10 × max|son veri|` toleransla (8. katman hariç; o ayrı dosyadır).
- Çarpımsal/doğrusal olmayan katmanlarda Δ sıraya bağlıdır; `uretim.json`'da `"nonlinear": true` ile işaretlenir.
- Kırpılan örneklerin maskesi ve nicemleme bilgisi (bit sayısı, ölçek, ofset) gerçek değer kaydına ve ileride zarfın
  kayıp kaydına gider.
- **Tohum ayrımı:** Her katmanın kendi adlı tohum akışı vardır
  (`SeedSequence([ana_tohum, katman_kimliği, hüzme])`). Bir katmanı açıp kapatmak diğer katmanların verisini
  bit düzeyinde değiştirmez.

## 5. Fizik ayrıntıları

- **Band:** 1350–1670 MHz (Hombal: SKA-Mid band 2 benzeri). Kanallar azalan frekans sırasında (SIGPROC).
- **Dispersiyon gecikmesi:** `Δt = 4.148808e3 s × DM × (ν⁻² − ν_ref⁻²)`, ν MHz, `ν_ref` = bandın en üst kanal frekansı.
- **Kanal içi yayılma:** `t_DM = 8.3 µs × DM × Δν(MHz) × ν(GHz)⁻³`; darbe bu genişlikte kutuyla evrişilir.
- **Darbe biçimi:** Kutu (silindir), genişlik W. Hombal'in kutu süzgeçli aramasıyla uyumlu.
  K2'de isteğe bağlı (varsayılan kapalı): tayf indisi, basit sintilasyon (frekans boyunca çarpımsal desen),
  saçılma kuyruğu (üstel).
- **Varış zamanı:** bandın üst frekansında tanımlanır. Darbeler, frekans boyunca kayan izlerinin tamamı pencere
  içinde kalacak biçimde yerleştirilir (DM 3000'de kayma ≈ 2.4 s).
- **S/N tanımı ("istenen"):** yayılmadan önce, dedispers edilmiş ve bant boyunca toplanmış seride en uygun kutuyla:
  kanal başına genlik `A = S/N · σ / √(N_kanal · W_örnek)`.
- **"Gerçekleşen" S/N:** son veride (tüm katmanlardan sonra), bilinen DM ve genişlikle eşleşmiş süzgeçten ölçülür ve
  gerçek değer kaydına yazılır. Kıyaslamada bu kullanılır.
- **Parazit K1 parametreleri (Hombal):** şiddet σ biriminde (0.5, 1, 2), etkilenen kanal/örnek oranı (%5, %10, %25),
  8 tür birleşim. Katman 2'nin örnek değerleri: 50 Hz ve harmonikleri, radar darbe tekrar aralığı, uydu dar bandının
  MHz/s kayma hızı — hepsi ayar dosyasında.
- **Şiddet birimi:** "kσ" parazit = kanal-örnek başına genlik, beyaz gürültü σ'sının k katı (σ = 1 olduğundan genlik k).
- **8 bit ölçekleme:** ortalama 128, σ = 16 (0–255 ≈ ±8σ). Güçlü parazit doğal olarak doyar. Nicemlemenin
  0/255'te kestiği örneklerin maskesi, ADC kırpmasından (katman 7) **ayrı** kaydedilir.
- **Darbe–parazit örtüşmesi:** her darbe için izinin parazitli kanal-örneklere düşen oranı gerçek değer kaydına
  yazılır (`parazit_ortusme_orani`).

### Ölçek ön ayarları

| Ön ayar | Kanal | Örnekleme | Süre | Hüzme başına float64 |
|---|---|---|---|---|
| `kucuk` | 256 | 1.024 ms | 60 s | ~120 MB |
| `orta` | 1024 | 256 µs | 60 s | ~1.9 GB |
| `tam` (Hombal) | 4096 | 64 µs | 60 s | ~30 GB → yalnız 8 bit `.fil` + parametrik kayıt |

Not: `kucuk` ve `orta`da kanal içi yayılma Hombal'den büyüktür; bu ölçeklerde sonuçlar Hombal ile **eğilim**
olarak karşılaştırılır, birebir değil.

## 6. Çoklu hüzme

- N hüzme altıgen düzende (N = 1, 3, 7), varsayılan 1. Her hüzmenin gökyüzü konumu bilinir.
- Hüzme kazancı: Gauss hüzme deseni, `G = exp(−r² / 2σ_b²)`; r kaynak–hüzme merkezi açısal uzaklığı.
  (İsteğe bağlı: σ_b ∝ 1/ν.)
- Gökteki kaynaklar (katman 2) hüzme kazancıyla ölçeklenir. Yersel parazit (katman 3–4) tüm hüzmelerde, hüzme başına
  ≈ 1 civarı küçük rastgele kazanç farkıyla görünür. Gürültü (1, 5) hüzmeler arasında bağımsızdır; kazanç sürüklenmesi
  (6) hüzme başına ayrı.
- **Örtüşme senaryosu:** FRB ile dar bant parazit aynı hüzmede aynı zaman-frekans bölgesine konur.
  Gerçek değer kaydında `"ortusme": true` işareti.

## 7. Çıktı

```
data/sentetik/<deney>/<vektor_id>/
├─ uretim.json      ayarlar, ana tohum, katman tohumları, kod sürümü, her dosyanın SHA-256'sı
├─ gercek.json      darbeler (varış, DM, W, istenen ve gerçekleşen S/N, hüzme kazançları),
│                   parazit (tür, şiddet, etkilenen kanal/örnek listeleri), kırpılma ve nicemleme bilgisi
├─ katmanlar.npz    her katmanın Δ'sı, hüzme hüzme (yalnız saklama açıksa ve ölçek kucuk/orta)
├─ veri.npz         son veri (float64), hüzme hüzme (yalnız saklama açıksa)
└─ huzme_<k>.fil    8 bit SIGPROC (yalnız saklama açıksa ya da kıyaslama koşusu sırasında geçici)
```

- **Belirleyicilik:** veri = f(ayarlar, ana tohum, kod sürümü). Silinen her vektör aynen yeniden üretilebilir.
- **Saklama modları:** `sil` (varsayılan: üret → kullanıcı işlevi çalışsın → diziler silinsin, JSON'lar kalsın),
  `sakla` (seçilen vektörler için her şey diske).
- **Izgara:** DM × W × S/N × parazit seçenekleri × gerçekleştirme sayısı tek bir JSON ayar dosyasında; üreteç bunu
  vektör listesine açar. Hombal ızgarası hazır ayar dosyası olarak gelir:
  DM {10, 20, 100, 150, 300, 500, 1000, 3000}, W {8, 40, 80, 800 ms}, S/N {9.1, 14.1, 42.4, 84.9, 141.4},
  21 parazit gerçekleştirmesi, periyodik dizi (8 s periyot, 6 darbe).
- **SIGPROC başlığı:** `fch1` = en üst kanal, `foff` < 0, `nchans`, `tsamp`, `nbits` = 8, `nifs` = 1,
  `data_type` = 1, `tstart` (MJD), `source_name`, hüzme başına `src_raj`/`src_dej`.
- Bağımlılık: yalnız numpy (scipy yok — Windows Akıllı Uygulama Denetimi engeli). JSON için standart kütüphane.

## 8. Kod yapısı

```
sentetik/
├─ __init__.py
├─ ayar.py          ayar sınıfları, ön ayarlar, ızgara açma, JSON okuma/yazma
├─ tohum.py         katman/hüzme başına adlı tohum akışları
├─ fizik.py         dispersiyon gecikmesi, kanal içi yayılma, S/N → genlik, hüzme kazancı
├─ katmanlar/       her katman ayrı dosya: gurultu, darbe, parazit_k1, parazit_k2, kirmizi, kazanc, kirpilma
├─ uretec.py        katmanları sırayla uygular, Δ'ları ve gerçek değerleri toplar
├─ sigproc.py       8 bit nicemleme, .fil yazıcı ve bağımsız okuyucu
├─ olcum.py         gerçekleşen S/N, tayf eğimi (testler ve gerçek değer kaydı için)
└─ calistir.py      ızgarayı dolaşır; sil/sakla modu
ayarlar/hombal2026.json
matlab/sentetik_dogrulama.m
```

`sentetik/` çekirdeği import edebilir; çekirdek `sentetik/`i import etmez (bağımlılık testi genişletilir).

## 9. Testler

| Test | Kanıtladığı |
|---|---|
| Σ Δₖ = son veri (1e-10) | Üreteç kayıpsız, gerçek değerler eksiksiz |
| Bir katmanı aç/kapa → diğer katmanların Δ'sı bit düzeyinde aynı | Tohum ayrımı; tek tek bozucu etkisi ölçülebilir |
| Bilinen DM ile dedispersiyon → darbe tek zaman noktasında hizalı (± 1 örnek + yayılma) | Gecikme formülü |
| Temiz veride (yalnız 1 + 2) gerçekleşen S/N, istenenin ±%10 içinde | Genlik hesabı |
| Kırmızı gürültü tayf eğimi istenen α'nın ±0.2 içinde | Gürültü modeli |
| Kırpılma maskesi = doyan örnekler; kırpılma kapalıyken maske boş | Kayıp kaydı |
| Gökteki kaynak komşu hüzmede beklenen kazançla zayıf; parazit tüm hüzmelerde | Çoklu hüzme fiziği |
| `.fil` yaz → bağımsız okuyucuyla oku → başlık alanları ve baytlar aynı | Rakip araçlara doğru veri |
| Aynı ayar + tohum → aynı hash | Tekrarlanabilirlik |
| Izgara açma: Hombal ayarı 8 × 4 × 5 × 21 = 3360 vektör üretir | Izgara doğru |
| `sil` modunda dizi dosyaları kalmıyor, JSON'lar kalıyor | Disk güvenliği |

**MATLAB (kullanıcı):** `matlab/sentetik_dogrulama.m` — seçilen bir vektörün `veri.npz` yerine dışa aktarılmış
CSV'sinde DM gecikmesi ve S/N bağımsız hesaplanır, Python ile karşılaştırılır (tolerans `CROSS_LANG_TOL`).

## 10. Bilinen sınırlar

- Basit sintilasyon/saçılma modelleri; gerçek yayılma etkilerinin yerini tutmaz.
- Uydu paraziti gerçek yörünge değil, doğrusal frekans kayması.
- `kucuk`/`orta` ölçekte kanal içi yayılma Hombal'den farklı (eğilim karşılaştırması).
- Ham gerilim verisi ve sönümleme senaryosu kapsam dışı.
- Uygulamada ertelenen: sintilasyon ve frekansa bağlı hüzme genişliği (σ_b ∝ 1/ν).
- "Gerçekleşen" S/N, uygulamada yerel taban (kayan medyan, 25 × kutu genişliği) çıkarılarak ölçülür; pencere keyfi, kalibre edilecek.
- Eşikler ve varsayılan şiddetler keyfi; Hombal değerleri dışındakiler kalibre edilmedi.

## 11. Bitti ölçütü

1. Tüm testler geçiyor (0. dalın 102 testi dahil).
2. Hombal ayarıyla ızgara açılıyor; `kucuk` ölçekte örnek vektörler üretilip `.fil`'e yazılıyor.
3. MATLAB doğrulaması kullanıcıda geçiyor.
4. `docs/nasil-calisir.md` güncellendi (sentetik üreteç bölümü).
5. 5 dakikalık özet + makale için 3 soru-cevap.
