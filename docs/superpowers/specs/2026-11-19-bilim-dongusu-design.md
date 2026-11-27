# Bilim döngüsü — NADİR'i "kendi kendine düşünen deney aracına" dönüştürme (tasarım)

Tarih: 19 Kasım 2026 · Beyin fırtınası 11 (`docs/beyin-firtinalari.md`) · Literatür: `docs/literatur/2026-11-19-sentez.md`
ve dört ajan raporu · Durum: **ONAYLANDI (kullanıcı, 19 Kasım 2026)**.

Bu belge iki düzeydedir. **Bölüm A** programın tamamını (yedi alt proje) ve ortak mimariyi tanımlar. **Bölüm B** ilk alt
projeyi (kendini kalibre eden ve düzelten sıfır dünyalar) inşa edilebilecek ayrıntıda tanımlar. Diğer alt projeler sıraları
gelince kendi tasarım belgelerini alır.

---

# Bölüm A — Program

## A.1 Amaç ve neden

Proje tanımının çekirdek cümlesi "12 = 6 + ?". Bugünkü motor "6"yı, yani bilinen türü, güvenilir biçimde çıkarıyor: veri
kaybı yok, BİLİNMİYOR yarışıyor, yanılma payı sıfır dünyalarda ölçülüyor. "?" ise neredeyse hiç işlenmiyor. Kalıntıyı
incelemek, adlandırmak, kataloglarla ve diğer gözlemlerle karşılaştırmak, yeni açıklamalar üretip sınamak yok.

Kullanıcının vizyonu (beyin fırtınası 11, kendi sözlerinin özeti):
- Sistem veriyi tanır, atomlarına ayırır; gerekirse alana özgü yöntemleri birleştirir (hibrit).
- Kendi kendini kalibre eder; yanlış kalibrasyonu fark eder, siler ve düzeltir.
- Kataloglarda tarar: daha önce bulunmuş mu, aynı mı, katalogda hata var mı?
- Fikir üretir; bilinmeyenler kovalar boyunca ilerler. Her seferinde farklı çözüm yolu dener.
- Kataloglarda olmayanı yorumlar: "gezegen vardı, şimdi yok: patladı mı, yörünge mi değişti, önüne bir şey mi geçti?",
  "bu kütlede yeni bir parçacık mı?". Hipotez üretir, testler önerir.
- Yeni bulgularla kendini geliştirir; çok sayıda modül takılır.
- Her yeni veri setinde yapay zekâ **bizim tarafımızdan yeniden eğitilmez**; ana anomali tespitçisidir ve kendi fikrini
  üretir.
- Fikir üreten katman **iki biçimde** kurulur: dış dil modeline bağlı ve bağlı olmayan.

## A.2 Hedefler, hedef olmayanlar, karşı hedefler

**Hedefler**
1. Her koşuda otomatik, etiketsiz, kendini denetleyen kalibrasyon. Geçersizse kendini siler, alternatifle yeniden kurar.
2. Kalıntının ("?") veri düzeyinde istatistiksel olarak sınanması: bilinenler çıkınca geriye sıfır dünyalardakinden fazla
   bir şey kaldı mı?
3. Bilinmeyen için fikir üretimi. Her fikir bir **ad + ölçülebilir öngörü + yürütülebilir test** (çoğu zaman yeni bir
   ayrıştırıcı adayı) olarak motorda sınanır.
4. Katalog karşılaştırması: eşleşme, uyuşmazlık (katalog hatası olabilir), yenilik.
5. Bilinmeyenden imzaya terfi kuralı (insan onaylı) ve bununla kendini geliştirme.
6. Modüllerden bağımsız çekirdek: yeni veri türü = yeni modül; yapay zekâ katmanı yeniden eğitilmez.

**Hedef olmayanlar (şimdilik)**
- Tam canlı arayüzün yeniden yazılması (A9 ilerleyen adımlarda kartlara eklenir).
- Yönetici yapay zekâ (A2): en sona; tavanı ölçülmüş (+5/133), seçici yönetici olarak.
- Sıfırdan genel bir dil modeli eğitmek.

**Karşı hedefler (teknik olarak çalışsa bile başarısızlık sayılır)**
- Dil modelinin söylediğinin kanıt yerine geçmesi. Hiçbir hipotez bulgu diye yazılmaz.
- Sınanamayan fikirlerin kovalarda ilerlemesi.
- Kalibrasyonun sessizce bozuk kalması ya da sonuç görüldükten sonra eşiklerin ayarlanması.
- Aynı verinin bir imzayı hem önermesi hem onaylaması (doğrulama döngüsü).
- Alana özel bir kısayolun çekirdeğe sızması (çekirdek fizik bilmez).

## A.3 Kısıtlar

- Proje kuralları (`CLAUDE.md`): korunum her adımda; hiçbir aday sessizce silinmez; BİLİNMİYOR hep yarışır; önce test;
  önemli algoritmalar MATLAB'la çapraz doğrulanır; eşikler kalibre edilmeden "doğru" sayılmaz; orijinal veri değişmez.
- Ön kayıt: her sınama sonuç görülmeden yazılır; tutmayan kapı olduğu gibi raporlanır.
- Donanım: dizüstü (8 mantıksal çekirdek), Colab T4. PyTorch yalnız Colab'da.
- Maliyet: dış dil modeli isteğe bağlıdır; bağlı olmayan biçim her zaman tek başına çalışmalıdır.
- Gizlilik: dış servise yalnız veri özeti ve sayısal öznitelik gider; kişisel bilgi gitmez.

## A.4 Yaklaşımlar (beyin fırtınası 11)

| Yol | Özü | Artı | Eksi | Karar |
|---|---|---|---|---|
| 1 · Kalıntı döngüsü | Sıfır dünyaları doğrula → "?" testi → hipotez = ayrıştırıcı → terfi; mühendislik işleri araya | Asıl amaca doğrudan hizmet; her adım ön kayıtlı; 2. makalenin motoru olur | En uzun yol; temel adım olumsuz çıkabilir | **Seçildi** (kullanıcı, 19 Kasım) |
| 2 · Aşamaları sırayla doldur | A0, A2, A5, A7, A8, A10 sırayla | Tablo hızla dolar | A2/A8/A0 düşük bilimsel getiri; "?" geç gelir | Elendi |
| 3 · Önce veri | Breakthrough Listen'a geç, gerekeni kur | Keşfe en hızlı | Sıfır dünya geçerliliği ve kalıntı testi olmadan güvenilmez iddia riski | Elendi; BL 2. makale hedefi olarak kalır |

## A.5 Mimari: bilim döngüsü

```
VERİ → 1 TANI (tür profili) → 2 AYRIŞTIR (modül ayrıştırıcıları, hibrit) → 3 KENDİNİ KALİBRE ET (Bölüm B)
     → 4 KATALOG (eşleşme / uyuşmazlık / yeni) → 5 KOVALAR K1–K4
     → 6 FİKİR MOTORU (K4 için: hipotez = ad + öngörü + test) → motor sınar → kova değişir
     → 7 YORUM (kataloglarda olmayan; "ne olmuş olabilir?" hipotez ağacı) → 8 TERFİ (insan onayı) → kitaplık
```

Çekirdek ilkeler:
- **Fikir kaynağı güvenilirliği değiştirmez.** Her fikir aynı motor kapısından geçer: korunum tam; gerçek veride kalıntı
  azalması; sıfır dünyalarda sahte bileşen oranı < α; ayırt edilebilir öngörü.
- **Dönüşüm parmak izi (eğitimsiz).** Kalıntıdaki her yapı, eksen bazlı dönüşümler altında (zaman tersi, zaman blok
  karıştırma, kanal blok karıştırma, frekans çevirme, ölçek değişimi) korunuyor mu, yok mu oluyor diye ölçülür. Bu vektör
  türden bağımsız bir tanımdır ve hipotez kalıplarını tetikler ("zaman bloklarında yok oluyor → periyodik olabilir → katla
  ve güçlenmeli"). Özgünlüğü ayrıca taranacak (alt proje 2).

## A.6 Fikir motoru — iki sistem, üç biçim

Tek arayüz: `fikir_uret(kalinti_ozeti, parmak_izi, katalog_sonucu, kitaplik) → [Hipotez]`.
`Hipotez = {ad, açıklama, öngörü (ölçülebilir), test (yürütülebilir: ayrıştırıcı adayı ya da istatistik), kaynak, maliyet}`.

| Biçim | Bağlı mı | İçerik | Maliyet |
|---|---|---|---|
| **Yerel kural motoru** | Bağlı değil | Dönüşüm parmak izi + modülün fizik tabloları (ör. RF: dağılma, periyodiklik, saçılma, sintilasyon; parçacık: PDG kütleleri, genişlikler) + hipotez kalıpları | Ücretsiz; her koşuda |
| **Açık model (Colab)** | Bağlı değil (toplu iş) | Ağırlıkları açık, hazır eğitilmiş bir dil modeli; K4 özetleri dışa aktarılır, Colab'da fikir üretilir, geri alınıp yerelde sınanır | Ücretsiz; Colab oturum sınırları |
| **Claude API** | Bağlı | En güçlü fikir kalitesi; yalnız K4 için; toplu gönderim seçeneği | Tahmin: veri seti başına ≈ $0,25 (Haiku 5.5) – ≈ $10 (Opus 5.5); ölçülecek |

Üç biçim aynı bilinmeyenler üzerinde yarıştırılabilir: hangi kaynağın fikirleri sınamadan sağ çıkıyor? Bu, ön kayıtlı bir
deney olarak alt proje 4'te yapılır.

## A.7 Alt projeler ve sıra

| # | Alt proje | Aşama | Özgünlük adayı | Ön koşul |
|---|---|---|---|---|
| 1 | **Kendini kalibre eden ve düzelten sıfır dünyalar** | 3 | Sıfır dünya üretecinin geçerlilik denetimi (ajan A, B1) | — |
| 2 | Kalıntı ("?") testi + dönüşüm parmak izi | A7 | Kalıntı düzeyinde veri–sıfır dünya testi (ajan A, B2) | 1 |
| 3 | Periyodiklik ayrıştırıcısı + zaman-blok (Z) sıfır dünya ailesi | 3b | FAR kalibrasyonu (ajan D) | 1 |
| 4 | Fikir motoru (iki sistem, üç biçim) + hipotez = ayrıştırıcı + körleştirilmiş yeniden keşif | A5 | Ajan B, aday 1 | 2, 3 |
| 5 | Katalog bağlama (köken kaydıyla) + tür profili | A8, A0 | Mühendislik | 1 |
| 6 | Terfi kuralı + kovalarda FDR denetimi + kendini geliştirme | A10 | Ajan B aday 2; ajan A B3 | 4 |
| 7 | Zaman boyutu (çok dönemli değişim: "vardı, şimdi yok") ve yeni modüller (BL, ışık eğrisi) | A7, modüller | — | 2, 4 |

Her alt proje: tasarım → ön kayıt → test önce → kod → MATLAB çapraz doğrulama (önemli algoritma ise) → sonuç belgesi →
`nasil-calisir.md` → 5 dakikalık özet + 3 soru.

## A.8 1. makaleye etkiler (ayrı iş)

Literatür sentezinin 1. bölümündeki düzeltmeler (Cordier 2004, GDE, Gajjar 2022, LHC Olympics / Finke 2021) motor
taslağına işlenecek. Bu iş bu programdan bağımsızdır.

---

# Bölüm B — Alt proje 1: kendini kalibre eden ve düzelten sıfır dünyalar

## B.1 Sorun (ölçülmüş)

- Arecibo: gerçek yanlış alarm hızı, sıfır dünya tahmininin yaklaşık 5 katı (yan bant: 9 gözlenen, 1.6 beklenen;
  p = 4e-5; `yan_bant.md`).
- Lovell, dondurulmuş ağ: eşik dünyalarında 0.75/sa, denetim dünyalarında 4/sa (p = 0.009; K2 tutmadı; `lovell_ag.md`).
- Bugün kalibrasyon tek bir dönüşüm ailesine (kanal blok permütasyonu, 5 blok) dayanıyor; geçersiz olduğunda sistem bunu
  kendisi fark etmiyor, insan sonradan buluyor.

## B.2 Ne yapacak

Her koşuda, her veri için:

1. **Birden çok sıfır dünya ailesi üret** (modül sağlar; çekirdek yalnız arayüzü bilir). Her aile hangi sinyal sınıfını
   yok ettiğini etiketiyle bildirir; dedektöre yalnız onun sınıfını yok eden aileler uygulanır. RF tek darbe için ilk küme:
   - C · kanal blok permütasyonu (mevcut; blok sayısı parametre),
   - R · süpürme yönünü çevirme (zamanın tersi **ya da** frekansın çevrilmesi; ikisi tek aile ve tek oy sayılır,
     birlikte uygulanmaları yasak: darbeyi geri getirir, 15. daldaki `td` hatası),
   - P · fiziksel boş (varsa: DM yan bantları, OFF gözlemi) — **karar döngüsüne girmez, yalnız dış cetveldir** (B.6-1).
   - Z · zaman blok karıştırma tek darbeyi yok etmez; periyodiklik sınıfının ailesidir, **alt proje 3'e taşındı**.
2. **Her aile için üç geçerlilik sınaması** (otomatik, etiketsiz):
   - (a) *Sinyal yokluğu:* eklenen bilinen sinyallerin o ailede bulunma oranı ≤ tavan (sızıntı).
   - (b) *Alet korunumu:* gerçek veri ile dünyalar arasında alet istatistikleri (kanal başına varyans ve basıklık,
     kanallar arası ilişki, sıfır-DM serisi dağılımı) önceden seçilmiş iki örnek testinde ayırt edilemez.
   - (c) *İç tutarlılık:* aynı ailenin bağımsız dünya kümelerinde (eşik / denetim) eşik üstü hız uyumlu (bugünkü K2).
3. **Aileler arası tutarlılık:** bir ailede kurulan eşiğin diğer geçerli ailelerde ve varsa fiziksel boşta verdiği hız.
4. **Karar ve düzeltme döngüsü:**
   - Geçerli aileler arasında hız uyumluysa → **geçerli kalibrasyon**; eşik ve güven aralığı.
   - Bir aile (a) ya da (b)'den kalırsa → o aile **silinir** (kayıtta kalır, gerekçesiyle), kalanlarla yeniden kurulur.
   - Aileler uyumsuzsa → **muhafazakâr kalibrasyon**: en yüksek hızı veren geçerli aile esas alınır ve sonuç "aralık"
     olarak bildirilir (ör. 0.75–4/sa). Uyumsuzluğun kendisi bir bulgudur (K4'e "kalibrasyon belirsizliği" bileşeni).
   - Hiçbir aile geçerli değilse → kalibrasyon **yok** ilan edilir; koşu yalnız betimleyici sonuç verir, kova K1/K2'ye
     terfi yapılmaz.
5. **Kalibrasyon sertifikası:** her koşunun çıktısında aileler, sınamalar, silinenler ve gerekçeleri, seçilen eşik,
   hız aralığı, durum (geçerli / aralıklı / yok). Kartta görünür.

## B.3 Sınama planı (ön kayıt ayrı belgede, sonuç görülmeden)

Mevcut verinin bildiğimiz iki başarısızlığı, sistemin kendi kendine yakalaması gereken "bilinen cevap"tır:
- **S1 (Arecibo):** sistem, yan bant fiziksel boşunu kullanarak tek-aile kalibrasyonunun hızı düşük tahmin ettiğini
  kendisi işaretlemeli ve muhafazakâr hızı yan bant hızının ön kayıtlı çarpanı içinde vermeli.
- **S2 (Lovell):** dondurulmuş ağın eşiğinde, sistemin bildirdiği hız aralığı, saklı tutulan dünya kümelerinde ölçülen
  hızı kapsamalı.
- **S3 (güvenlik):** sentetik, temiz veride (alet etkisi yok) sistem gereksiz yere "aralıklı" ya da "yok" dememeli;
  tek aile yeterli olmalı.
- **S4 (bozuk aile):** sinyal sızdırdığı bilinen bir aile (ör. 15. dalın ilk kontrol tasarımı) sisteme verildiğinde,
  sistem onu (a) sınamasıyla silmeli.
- Ölçütlerin sayısal eşikleri ön kayıtta, veriye bakmadan yazılır. Yeni sınama verisi gerekiyorsa daha önce
  kullanılmamış dünyalar ve dosyalar kullanılır.

## B.4 Kod sınırları

- `cekirdek/kalibrasyon_denetci.py` (yeni, alana bağımsız): aile arayüzü, üç sınama, karar döngüsü, sertifika.
- Modül tarafı: `moduller/rf/sifir_aileleri.py` (C, T, F, Z, P üreteçleri ve alet istatistikleri),
  `moduller/parcacik/` için olay karıştırma ve aynı-yük (ileride).
- Mevcut `gercek/dunya.py` ve `gercek/yan_bant.py` yeniden kullanılır, değiştirilmez.
- Testler önce: her aile için sızıntı ve alet korunumu sentetik testleri; karar döngüsünün tüm dalları.
- MATLAB: aile dönüşümleri ve iki örnek testi bağımsız uygulanır.

## B.6 Kurucu denetiminin soruları ve kararlar (19 Kasım 2026; Claude'un kararları, kullanıcı onayına tabi)

1. **Fiziksel boş (P) cetvel mi, yarışmacı mı?** Cetvel. P eşik kurmaz, aile seçmez; yalnız sonradan "sıfır dünya
   hızı fiziksel boşla uyumlu mu" diye karşılaştırılır. Böylece S1 kendiliğinden geçemez: sistem düşük tahmini P'siz
   (C ile R uyuşmazlığından ya da iç tutarsızlıktan) görmek zorundadır; göremezse S1 tutmaz ve öyle yazılır. Arecibo yan
   bandı 19. dalda keşif olarak görüldüğü için **S1 geriye dönük (retrospektif) bir sınamadır**; doğrulayıcı sınama yeni
   veride yapılır.
2. **Hangi dedektör, nerede?** Arayüz dedektörden bağımsızdır (`puan(aday) → sayı`). İlk sürüm yerelde, CPU'da, **ön uç
   S/N kuralı** ve çekirdek döngüsü içindeki NADİR puanlayıcısı üzerinde çalışır; kova terfisini kalibrasyon durumuna
   bağlar (durum "yok" ise K1/K2'ye terfi yok). Görüntü ağı (PyTorch) için aynı denetim, alt projenin sonunda tek bir Colab
   adımıyla yapılır (S2). Koşu başına hesap bütçesi: yerel taramanın yaklaşık 3 katı (C ve R aileleri).
3. **Z ailesi:** alt proje 3'e taşındı (yukarıda).
4. **Uyuşmazlıkta muhafazakârlık:** Eşik birincil aileden (C) kurulur ve sabit kalır, böylece tespitler değişmez. Hız,
   geçerli aileler üzerinden **aralık** olarak bildirilir. Kova terfisinde (q değeri, K1/K2) aralığın **üst ucu**
   kullanılır.
5. **(c) iç tutarlılıktan kalan aile:** silinmez (sızıntı değil). Durum "aralıklı" olur; hız aralığı o ailenin eşik ve
   denetim dünyası hızlarını da kapsar. S2 bu kurala göre değerlendirilir.
6. **(b) alet korunumu neyi sınar?** Havuzlanmış kanal istatistikleri değil (C, T ve F onları yapıları gereği değiştirmez),
   dedektörün **parazit tarafındaki davranışı**: gerçek veri ile dünyalar arasında sıfır-DM'e yakın (DM < sınır) aday hızı
   ve bu adayların S/N dağılımı. Sıfır dünyanın korumak zorunda olduğu şey tam olarak budur (yanlış alarmın kaynağı).
   Kanal konumuna bağlı karşılaştırma yapılmaz.
7. **T ve F:** tek aile (R), tek oy; bileşik dönüşüm yasak (yukarıda).
8. **S2 için saklı dünyalar:** d21–d24 K2'de kullanıldı. S2 için daha önce hiç üretilmemiş dünyalar (d25–d32) ve R ailesi
   gerekir. Bu, alt projenin son adımı olarak **bir Colab koşusu** gerektirir (kullanıcı çalıştırır). S1, S3 ve S4 yereldir.

## B.5 Kurucuya bırakılanlar

- İki örnek testinin seçimi (ör. Kolmogorov–Smirnov / Anderson–Darling / enerji uzaklığı) ve α, ön kayıtta gerekçesiyle.
- Zaman blok uzunluğunun ve kanal blok sayısının varsayılanları (ölçek taraması yapılabilir).
- Sertifikanın veri biçimi (JSON) ve karttaki gösterimi.
