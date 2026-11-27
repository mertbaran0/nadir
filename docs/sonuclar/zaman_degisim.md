# Alt proje 7, birinci parça — Çok dönemli değişim (47a)

Tarih: 24 Kasım 2026. Ön kayıt: `docs/superpowers/specs/2026-11-24-zaman-degisim-onkayit.md` (uygulama notlarıyla).
Çıktılar: `data/zaman/ozet.json`, `data/zaman/lovell_ozellik.json`. Komut: `python gercek/zaman_degisim.py ozellik` ve
`python gercek/zaman_degisim.py kapilar`. MATLAB çapraz doğrulama (`matlab/zaman_degisim_capraz.m`): **geçti** (τ² farkı
7e-18, S göreli farkı 5e-15, dönem ve p birebir).

## Kapılar

| Kapı | Ölçüt | Ölçülen | Sonuç |
|---|---|---|---|
| Z1 genel sıfırda herhangi bir red | ≤ 0.13 | 0.100 (200 kampanya) | T |
| Z2 FDR | ≤ 0.12 | 0.076 | T |
| Z3 basamak gücü ≥ 0.8; dönem ± 1 ≥ 0.8 | — | 0.888; 0.956 | T |
| Z4 doğru biçim | ≥ 0.80 | **0.554** (1514 saptama) | **X** |
| Z5 gerçek Lovell enjeksiyonu: tespit ve sınıf ≥ 0.8 | — | beliren 0.76 / 0.74; seviye 0.53 / 0.57 | **X** |
| Z6 korunum | ≤ 1e-9 | 5.6e-17 | T |

Tür başına güç (betimleyici): kaybolan 0.90, beliren 0.89, seviye 0.875, sürüklenme 0.995, **geçici 0.125**.

Z4 karışıklığı: yanlış sınıfların çoğu **"bilinmiyor"** (kaybolan 186/360, beliren 199/356, seviye 184/354); türler
arası karışma az (en çok basamak → sürüklenme, 8–17). Yani yöntem yanlış biçim söylemekten çok "emin değilim" diyor; kural
(BIC farkı < 2 ya da uyum p < 0.01 → bilinmiyor) beklenenden sık devreye giriyor. Hangi koşulun baskın olduğu ölçülmedi.

## Gerçek Lovell (betimleyici)

- 20 MJD, 31 dosya, ortak 672 kanal → 84 sınama: **hiçbir red yok** (q = 0.10). Bu bantlarda dönemler arası doğal saçılmanın
  ötesinde basamak, tümsek ya da sürüklenme saptanmadı.
- **Alet değişimi (başlıktan):** MJD 57636'dan sonra alt banttaki 128 kanal (1332–1396 MHz) kayıtlarda yok (800 → 672 kanal).
- Z5'in düşük gücü: gerçek seviye serilerinde dönemler arası saçılma (τ̂) büyük; enjeksiyon Δ = 3·√(τ̂² + se̅²) ve DL
  kestirimi basamağın kendisini de saçılma sayıyor (τ̂ büyür) — gerçek veride basamak gücü sentetikten düşük. Temiz doluluk
  bandı yalnız 5.
- Darbe listesi: listedeki dosyalar darbe içerdikleri için seçilmiş; dönem başına sayı dosya sayısını izliyor
  (bilgi taşımıyor).
- Sınama dışı tür (rastgele yürüyüş, p ≤ 0.01 olan 127): 67 bilinmiyor, 44 sürüklenme, 16 seviye.

## Yorum (bulgu değil)

Saptama katmanı (Z1–Z3) ön kayıtlı ölçütleri tuttu; biçim katmanı muhafazakâr: yanlış biçim yerine "bilinmiyor".
Geçici değişimler (2–6 dönem) bu büyüklükte neredeyse görülmüyor — tek basamaklı istatistik tümseğe duyarsız. Gerçek
veride DL saçılması basamağı yutuyor; saçılmanın değişim dışı kısımdan kestirilmesi (ör. basamak sonrası artıklardan) ayrı
ön kayıt ister.

---

# 47c — Işık eğrisinde çok dönemli değişim: KIC 8462852 (Kepler, 18 çeyrek)

Tarih: 24 Kasım 2026. Ön kayıt: `docs/superpowers/specs/2026-11-24-isik-egrisi-47c-onkayit.md` (9b18138; kod 279dfac,
ikisi de sonuç görülmeden). Veri: MAST, 18 llc.fits (≈ 7.5 MB, SHA-256 `data/kepler/indirilen/sha256.txt`). Koşu:
`py -I gercek/isik_egrisi.py` → `data/isik/ozet.json`. Çekirdek 47a ile aynı, değiştirilmedi.

| Kapı | Ölçülen | Eşik | Sonuç |
|---|---|---|---|
| C1 en yüksek iki çeyrek ⊂ {Q8, Q16, Q17} | Q17 (0.110), Q1 (0.055) | — | **TUTMADI** |
| C2 sönüm doluluğunda değişim | p = 0.387 | ≤ 0.05 | **TUTMADI** |
| C3 merkez kontrolü | p = 1.0; merkez doluluğu her çeyrekte 0 | p > 0.05, tepe farklı | **TUTTU (bilgisiz)** |
| C4 korunum | 5.8e-11 | ≤ 1e-9 | **TUTTU** |

Çapraz doğrulama: MATLAB (`matlab/isik_capraz.m`, R2015a) 18 çeyrekte en büyük fark 1.4e-17 → geçti.

Çeyrek başına sönüm doluluğu (betimleyici; modül): Q0 0 (24), Q1 0.055 (24), Q2 0.004 (10), Q3 0.030 (2), Q4–Q7 0,
Q8 0.027 (16), Q9–Q11 0, Q12 0.003 (16), Q13 0.004 (24), Q14–Q15 0, Q16 0.035 (16), Q17 0.110 (24). Seviye (log₁₀ SAP)
modülle birlikte değişiyor; beklendiği gibi alet etkisi taşıyor, sınanmadı.

**Yorum.**
- Sönüm taşıyan çeyrekler bilinenlerle büyük ölçüde örtüşüyor: Q8, Q16 ve Q17 sıfırdan büyük. Ama ölçü sönümün
  **derinliğini değil süresini** sayıyor. Q8'deki derin ve kısa olay beşinci sırada kaldı; Q1 ikinci çıktı. Literatürde
  Q1'de küçük bir sönüm bildirilmiştir; bu eşleşme burada doğrulanmadı, hipotezdir.
- C2'nin tutmamasının iki nedeni var. (1) Olaylar seyrek ve tek çeyrekliktir, oysa 47a'nın basamak istatistiği kalıcı bir
  değişim arar. (2) Olay tek bir parçaya düştüğü için se ≈ değer olur ve ağırlıklar olayı bastırır. Ön kayıtta yazılan sınır
  (biçim dağarcığında tek dönemlik olay yok) yalnız biçimde değil, saptamada da geçerli çıktı.
- C3 bilgi taşımıyor: merkez ölçüsü hiçbir çeyrekte eşiği aşmadı. Bu nedenle "sönüm yıldızdan" sonucu bu kapıdan çıkarılamaz.
- Ders (hipotez, yeni ön kayıt ister): çekirdeğe "tek dönemlik olay" istatistiği ve biçimi eklenmeli (ör. en büyük tek dönem
  aşımı, permütasyon sıfırıyla) ve doluluk yerine derinlik × süre ölçüsü denenmeli.

---

# 47b — Breakthrough Listen ON/OFF dizisi: Voyager-1 (GBT, 6 tarama)

Tarih: 24 Kasım 2026. Ön kayıt: `docs/superpowers/specs/2026-11-24-bl-47b-onkayit.md` (73a5e00; kod faa2890, ikisi de sonuç
görülmeden). Veri: 6 × .h5 (≈ 302 MB, SHA-256 `data/bl/indirilen/sha256.txt`). h5py yerelde Windows Uygulama Denetimi'nce
engellendiği için saf Python bitshuffle/LZ4 okuyucu yazıldı (`moduller/bl/okuyucu.py`). Koşu: `py -I gercek/bl_cadence.py`
→ `data/bl_sonuc/ozet.json` (20 s). ON/OFF düzeni (ABACAD) başlıktan doğrulandı.

| Kapı | Ölçülen | Eşik | Sonuç |
|---|---|---|---|
| V1 bilinen cevap (Voyager taşıyıcısı) | bant 1288–1289 (8419.543 MHz) reddedildi, hedefe bağlı; z ≈ 26, 24 | ≥ 1 bant | **TUTTU** |
| V2 pencere ve DC dışında red | 0 | ≤ 2 | **TUTTU** |
| V3 enjeksiyon (yalnız ON) saptama + hedefe bağlı | 0/100 = 0.00 | ≥ 0.80 | **TUTMADI** |
| V4 her taramaya enjeksiyon hedefe bağlı; DC | 0.00; DC hedefe bağlı değil | ≤ 0.10 | **TUTTU (enjeksiyon kısmı bilgisiz)** |
| V5 korunum | 0 | ≤ 1e-9 | **TUTTU** |

Çapraz doğrulama: MATLAB (`matlab/bl_capraz.m`) bağımsız DL τ², 19 atamanın işaretli z'si, havuzlanmış p ve BH; 2047 bantta
fark 0, red kümesi aynı (2 bant) → geçti.

**Betimleyici.**
- DC bantları (1023–1024, y ≈ 3400–6500) altı taramanın hepsinde yüksek. Reddedilmedi ve "her yerde" sayıldı; motor aleti
  hedefe bağlamadı.
- Taşıyıcının iki yanında ±22.9 kHz'de (bant 1272–1273 ve 1303–1305) Voyager yan bantları hedefe bağlı desende göründü:
  z 6–8, p ≈ 3.5·10⁻⁴. BH eşiğini (≈ 1.5·10⁻⁴) geçemedi. Literatürdeki taşıyıcı + iki yan bant yapısıyla uyumlu; burada
  yalnız betimlemedir.

**Neden V3 tutmadı (tanı, sonuçtan sonra; kapı değişmedi).**
- Tek bir enjeksiyon incelendi (bant 500, sürüklenme 0.3 Hz/s). Ton doğru eklenmiş: ON y ≈ 7.8–8.1, OFF y ≈ 3.5–3.7.
  Ama işaretli z yalnız 3.0–3.6.
- Neden: DL τ² altı taramanın hepsinden kestiriliyor, ON/OFF farkının kendisi saçılma sayılıyor ve varyans şişiyor. 47a'da
  Z5'i (gerçek veride enjeksiyon) düşüren mekanizma da aynı.
- İkinci etken: havuzlanmış sıfırın kuyruğunda taşıyıcının kendi alternatif atamaları var. Bu, yan bantların p'sini de
  sınırlıyor.
- Sonraki adım (hipotez, yeni ön kayıt ister): τ²'yi yalnız grup içi saçılmadan kestirmek (ON içi + OFF içi). Havuzlanmış
  sıfırdan güçlü bantların alternatif atamalarını dışarıda bırakmak (ör. sıfırı yalnız reddedilmeyen bantlardan kurmak).

---

# 48 — Grup içi saçılma (τ²_iç): 47a ve 47b yeniden

Tarih: 24 Kasım 2026. Ön kayıt: `docs/superpowers/specs/2026-11-24-tau-ic-48-onkayit.md` (6121a95; kod 0de678e, ikisi de
sonuç görülmeden). Koşu: `py -I gercek/zaman_degisim.py kapi ic` → `data/zaman/ozet_ic.json`;
`py -I gercek/bl_cadence.py ic` → `data/bl_sonuc/ozet_ic.json`. Tohumlar 47a'nınkine +6000, BL enjeksiyonu 62000 + i.

| Kapı | 47a/47b (τ² DL) | 48 (τ²_iç) | Eşik | Sonuç |
|---|---|---|---|---|
| D1 genel sıfırda red | 0.100 | 0.080 | ≤ 0.13 | **TUTTU** |
| D2 FDR | 0.076 | 0.085 | ≤ 0.12 | **TUTTU** |
| D3 basamak gücü / dönem ± 1 | 0.888 / 0.956 | 0.911 / 0.956 | ≥ 0.80 | **TUTTU** |
| D4 gerçek Lovell enjeksiyonu: beliren / seviye (saptama, sınıf) | 0.76, 0.74 / 0.53, 0.57 | 0.95, 1.00 / 0.71, 0.79 | ≥ 0.80 | **TUTMADI** (seviye) |
| D5 BL: taşıyıcı / dışarıda red / ON enjeksiyonu / her taramada | T / 0 / 0.00 / 0.00 | T / 0 / **1.00** / 0.00 | V1–V4 | **TUTTU** |
| D6 korunum | 5.6e-17 | 5.6e-17 (BL 0) | ≤ 1e-9 | **TUTTU** |

Çapraz doğrulama: MATLAB (`matlab/tau_ic_capraz.m`) 5 seride τ²_c, S, c ve permütasyon p farkı ≤ 2.2e-15; BL aşama 2'de
z, p ve red kümesi birebir aynı (7 bant) → geçti.

**Betimleyici.**
- Z4 (biçim doğruluğu) 0.554'ten 0.738'e çıktı. Geçici hâlâ zayıf: güç 0.09, saptananların 12/36'sı doğru.
- **Rastgele yürüyüş (sınama dışı tür):** p ≤ 0.01 olan 121 seriden "bilinmiyor" 27, "seviye" 60 (DL ile 67 ve 16).
  τ²_iç yürüyüşü daha sık "basamak" sanıyor. Bu, düzeltmenin bedelidir: "bilinmiyor" yarışını yürüyüşe karşı güçlendirmek
  ayrı bir iş.
- **BL:** taşıyıcı z 26'dan 55–57'ye çıktı. ±22.9 kHz yan bantları (1272–1273 ve 1303–1305) artık reddediliyor ve hedefe
  bağlı. V1 penceresi [8419.50, 8419.58] MHz yan bantları da kapsıyor; pencere ve DC dışında red yine 0. DC bantları "her
  yerde" kalıyor.
- **Gerçek Lovell:** 84 sınamada 1 red (seviye, alt bant 2, p = 0.001). Sınıf bilinmiyor; en iyi model MJD 57611–57758
  arası tümsek. Alet kanal sayısının değiştiği MJD 57636 bu aralıkta. Bu bir alet etkisi olabilir; hipotezdir, sınanmadı.
- **D4 seviye notu:** enjeksiyon büyüklüğü Δ = 3·√(τ̂² + se̅²) ön kayıttaki gibi seçilen τ̂²'ye bağlı. τ²_iç daha küçük
  olduğu için 48'de enjekte edilen seviye basamakları 47a'dakinden küçüktür. İki koşu bu kapıda birebir karşılaştırılamaz.

**Yorum.** Hipotez (değişimin kendisinin saçılma sayılması) iki bağımsız alette doğrulandı. BL'de enjeksiyon saptaması
0'dan 1'e, Lovell'de beliren saptaması 0.76'dan 0.95'e çıktı. Yanlış alarm denetimi bozulmadı (D1, D2, BL'de dışarıda red
0). Kalan zayıflıklar: seviye basamağı (0.71) ve rastgele yürüyüşün basamak sanılması.

---

# 49 — Tek (ya da iki) dönemlik olay: sayım verisinde leave-one-out beta-binom

Tarih: 24–25 Kasım 2026. Ön kayıt: `docs/superpowers/specs/2026-11-24-olay-49-onkayit.md` (74562f3; kod ve uygulama notu
511224a, ikisi de kapı sonucu görülmeden). Hata düzeltmesi 70fcdc4 (ilk koşu görüldükten **sonra**; aşağıya bakın).
Koşu: `py -I gercek/olay_49.py sentetik` → `data/olay/ozet_sentetik.json`;
`py -I gercek/olay_49.py yildiz data/kepler_3542116/indirilen 75000` → `data/olay/yildiz_kepler_3542116.json`.

| Kapı | İlk koşu (v1, scipy kuyruğu) | Düzeltilmiş koşu (karar) | Eşik | Sonuç |
|---|---|---|---|---|
| E1 sıfırda genel p ≤ 0.05 oranı | 0.097 | 0.097 | ≤ 0.07 | **TUTMADI** |
| E2 tek dönem: saptama / yer | 0.99 / 1.00 | 0.99 / 1.00 | ≥ 0.80 / ≥ 0.90 | **TUTTU** |
| E3 iki komşu dönem: saptama / yer (son iki dönem) | 0.994 / 1.00 (0.988) | 0.992 / 1.00 (0.984) | ≥ 0.80 / ≥ 0.80 | **TUTTU** |
| E4 üç olay: saptama / işaret oranı / yanlış işaret | 0.996 / 0.996 / 0.464 | 0.998 / 0.998 / 0.466 | ≥ 0.80 / ≥ 0.60 / ≤ 0.5 | **TUTTU** |
| E5 korunum | 0 | 0 | ≤ 1e-9 | **TUTTU** |
| R1 kör KIC 3542116 genel p | 0.001 | 0.001 | ≤ 0.05 | **TUTTU** |
| R2 işaretlilerin bilinen kümede olanı | 5 | 5 | ≥ 3 | **TUTTU** |
| R3 bilinen küme dışında işaret | 0 | 0 | ≤ 1 | **TUTTU** |

Kör sınama: işaretlenen çeyrekler **{Q1, Q8, Q10, Q12, Q13}**, yani Rappaport ve ark. (2018) Tablo III'ten veri okunmadan
çıkarılan kümenin **tamamı ve yalnızca kendisi**. En büyük blok Q12–Q13 (O = 102.3).

Çapraz doğrulama: MATLAB (`matlab/olay_capraz.m`, R2015a) 5 seride O ve L = 1 p'lerinde en büyük fark 7.5e-10, argmax blok
farkı 0 → geçti. İlk denemede kalmıştı (O farkı 284). Hatayı bu denetim yakaladı.

**Hata düzeltmesi.**
- `scipy.stats.betabinom.sf`, 1 − cdf iptali yüzünden ≈ 8.5·10⁻¹² tabanına takılıyordu. Yerine log-toplam kuyruğu kondu.
- Bu, ön kayıttaki tanımdan bir uygulama sapmasıydı; yöntem değişmedi.
- Kapılar aynı tohumlarla yeniden koşuldu. Karar düzeltilmiş koşudandır; iki koşu yan yana yazıldı.
- Kararlar değişmedi. Taban yalnız O > 11 iken etkiliydi; saptama (p ≤ 0.05) kararı çoğunlukla buna bağlı olmadığından fark
  yalnız E3–E4'te binde birkaç seride görüldü.

**E1 ayrıntısı (betimleyici).** 1000 sıfır seride genel p'nin dağılımı:

| α | 0.01 | 0.05 | 0.10 | 0.50 |
|---|---|---|---|---|
| p ≤ α oranı | 0.060 | 0.097 | 0.130 | 0.573 |

Sapma en çok küçük α'da: 0.01'de altı kat. Yöntem kuyrukta iyimser (anti-konservatif). Geliştirme denetimindeki 0.07
(100 seri, 199 önyükleme) bunu göstermemişti.

**Betimleyici (kör değil): KIC 8462852.**
- Genel p = 0.001 (tohum 75001; bu tohum ön kayıtta yazılı değildi).
- İşaretli çeyrekler {Q1, Q2, Q3, Q8, Q12, Q13, Q16, Q17}; en büyük blok Q3.
- 47c'nin basamak istatistiği aynı veride p = 0.387 vermişti.
- 47c değerleri görüldüğü için bu bir kapı değildir. Literatürdeki sönüm listesiyle biçimsel karşılaştırma yapılmadı.

**Yorum.**
- Tek dönemlik olaylarda güç ve yer bulma çok yüksek: 47c'nin kaçırdığı türü bu istatistik buluyor. Kör yıldızda bilinen
  cevap tam olarak geri geldi.
- Ancak yanlış alarm denetimi ön kayıtlı sınırı aşıyor (0.097). Bu nedenle 49'un p'leri **kalibre değildir**. Kör sonuçtaki
  p = 0.001 kanıt olarak değil, sıralamanın doğru olduğunun göstergesi olarak okunmalı. Gerçek sınamadaki O = 102, sıfırda
  görülen değerlerin çok üstünde.
- Olası neden (hipotez, sınanmadı): önyükleme (p̂, ρ̂)'yi **kırpılmamış** dönemlerden alıyor. Sıfırda bile kırpma en yüksek
  dönemleri çıkarabildiği için ρ̂ aşağı yanlı oluyor; önyükleme dünyası gerçekten daha az dağınık kalıyor ve gözlenen O uç
  görünüyor. Ön kayıtta önyükleme tüm dönemlerden yazılmıştı; maskeleme düzeltmesi bunu değiştirdi.
- Düzeltme yeni bir ön kayıt ister. Seçenekler: tüm dönemlerden önyükleme, ρ̂ için yanlılık düzeltmesi ya da
  kalibrasyonu sıfır dünyalarla (41. dal) dışarıdan yapmak.

---

# 49b — Olay istatistiğinin kalibrasyonu: sıkı eşikli önyükleme referansı

Tarih: 25 Kasım 2026. Ön kayıt: `docs/superpowers/specs/2026-11-25-olay-49b-onkayit.md` (0cec0ab; kod 6175449, ikisi de
kapı sonucu görülmeden). Koşu: `py -I gercek/olay_49.py --49b sentetik` → `data/olay/ozet_sentetik_49b.json` (her sonuçta
`ref = 1e-6` denetlendi). Tek değişiklik: önyükleme referansı (p̂₀, ρ̂₀) 0.01/E yerine 10⁻⁶ eşikli kırpmadan kalan
dönemlerden alınır. O, blok p'leri ve BH 49 ile aynıdır.

| Kapı | 49 (0.01/E referansı) | 49b (10⁻⁶ referansı) | Eşik | Sonuç |
|---|---|---|---|---|
| F1 sıfırda p ≤ 0.05 / p ≤ 0.01 | 0.097 / 0.060 | **0.033 / 0.009** | ≤ 0.07 / ≤ 0.02 | **TUTTU** |
| F2 tek dönem: saptama / yer | 0.99 / 1.00 | 0.972 / 1.00 | ≥ 0.80 / ≥ 0.90 | **TUTTU** |
| F3 iki komşu dönem: saptama / yer (son iki dönem) | 0.992 / 1.00 | 0.974 / 1.00 (0.984) | ≥ 0.80 / ≥ 0.80 | **TUTTU** |
| F4 üç olay: saptama / işaret / yanlış işaret | 0.998 / 0.998 / 0.466 | 0.950 / 0.950 / 0.434 | ≥ 0.80 / ≥ 0.60 / ≤ 0.5 | **TUTTU** |
| F5 korunum | 0 | 0 | ≤ 1e-9 | **TUTTU** |

(49 sütunu 49'un kendi tohumlarındandır; 49b yeni tohumlardır, 80000–84999.)

Çapraz doğrulama: MATLAB (`matlab/olay_capraz.m`) 5 seride O ve L = 1 p'leri 7.5e-10, argmax blok ve 10⁻⁶ kırpma kümesi
farkı 0, (p̂₀, ρ̂₀) göreli farkı 9.4e-16 → geçti.

**Koşucu hatası (raporlanır).** İlk 49b koşusu, koşucunun `sys.argv`'den `--49b`'yi silmesi yüzünden 49'u eski tohumlarla
yeniden koştu (Windows'ta işçi süreçler argümanları yeniden okur). 2 500 serinin 2 500'ünde p 49 ile aynı çıktı: bu, 49'un
birebir yeniden üretilebildiğini gösterir (`data/olay/*_49_yeniden.json`). 49b kapı tohumları bu koşuda kullanılmadı.
Düzeltme bd86448; işçi sonuçlarına sürüm denetimi eklendi.

**Betimleyici (kapı değil).** KIC 3542116 (tohum 75000, artık kör değil): p = 0.001, işaretli {Q1, Q8, Q10, Q12, Q13},
49 ile aynı. KIC 8462852 (75001): p = 0.001, işaretli {Q1, Q2, Q3, Q8, Q12, Q13, Q16, Q17}, 49 ile aynı.

**Yorum.**
- Yanlış alarm artık sınırın altında ve küçük α'da da tutucu: 0.05'te 0.033, 0.01'de 0.009. 49 kalibre değildi; 49b bu
  üreteç ailesinde kalibre.
- Bedel küçük bir güç kaybı: üç olaylı serilerde saptama 0.998'den 0.95'e düştü. Neden: bazı serilerde sıkı eşik bir olayı
  referansta bırakıyor, ρ̂₀ şişiyor ve önyükleme tutucu oluyor (MATLAB'a giden 5. seri buna örnek). Bu güç kaybıdır, yanlış
  alarm değil.
- Kalibrasyon yalnız ön kayıttaki üreteç ailesi için ölçüldü (beta-binom, 18 dönem, ρ ≤ 5·10⁻⁴). Başka bir dağılım
  (ör. dönemler arası ilişkili saçılma) yeni bir sınama ister.

---

# 48b — Seviye basamağı: 8 bit nicemleme tabanı ve permütasyon çözünürlüğü

Tarih: 25 Kasım 2026. Ön kayıt: `docs/superpowers/specs/2026-11-25-seviye-48b-onkayit.md` (99c9614; kod 411cea3, ikisi de
kapı sonucu görülmeden). Koşu: `py -I gercek/zaman_degisim.py ozellik 48b` ve `kapilar 48b` → `data/zaman/ozet_48b.json`
(yalnız gerçek Lovell; 9 999 permütasyon, kural 1/(B + 1) ≤ q/(10·84)).

| Kapı | 48 | 48b | Eşik | Sonuç |
|---|---|---|---|---|
| H1 seviye: saptama / doğru sınıf | 0.71 / 0.79 | **0.71 / 0.93** | ≥ 0.80 / ≥ 0.80 | **TUTMADI** (saptama) |
| H2 beliren: saptama / doğru sınıf | 0.95 / 1.00 | 0.92 / 1.00 | ≥ 0.80 / ≥ 0.80 | **TUTTU** |
| H3 korunum | 5.6e-17 | 1.7e-18 | ≤ 1e-9 | **TUTTU** |

Çapraz doğrulama: MATLAB (`matlab/nicem_capraz.m`) 5 sabit 8 bitlik dizide seviye ve seviye_se farkı 2.8e-17 → geçti.

**Betimleyici (kapı sonrası, kapı tohumlarıyla).**
- **Saptama değişim noktasına göre:**
  - Ortada (5–14. dönem, 67 enjeksiyon): 0.85.
  - Kenarlarda (3–4. dönem, 14 enjeksiyon): 0.43.
  - Kenarlarda (15–17. dönem, 19 enjeksiyon): 0.42.
- **Geliştirme ile fark:** geliştirme tohumlarında saptama 0.84'tü. Fark büyük ölçüde değişim noktalarının dağılımından
  gelir; bu tohumlarda kenar payı 33/100.
- **Kaçanlar:** p medyanı 0.0025. Kaçanlar birkaç bantta toplanıyor (alt bant 14: 5, 28: 5, 27: 4).
- **Enjekte edilen Δ medyanı:** 0.011.
- **Gerçek Lovell sınaması:** 84 dizide 0 red. 48'deki tek red (seviye, alt bant 2, p = 0.001) se tabanıyla ve 9 999
  permütasyonla kayboldu. O red büyük ölçüde nicemleme yüzünden sıfıra inen se'den kaynaklanıyordu. MJD 57636'daki alet
  değişimi hipotezi bu nedenle zayıfladı.

**Yorum.**
- Nicemleme tabanı sınıflandırmayı düzeltti: seviye basamakları artık "bilinmiyor"a düşmüyor (0.79 → 0.93).
- Saptama gücü değişmedi. Kalan sınır yapısaldır: bir yanında yalnız 3–4 dönem olan 3σ'lık bir basamak 84 sınamada BH'yi
  zor geçer.
- Bu bir kalibrasyon hatası değil, güç sınırıdır. Kenar basamakları için güç ancak daha çok dönemle ya da sınama sayısını
  azaltan bir ön seçimle artar; bu yeni bir ön kayıt ister.
- 48'in gerçek veride bildirdiği tek "değişim" nicemleme yapıntısıydı. Bu, düzeltmenin yan kazancıdır.

---

# 48c — Biçim yarışında kalıntı öz-ilişki sınaması: rastgele yürüyüş "bilinmiyor"a

Tarih: 25 Kasım 2026. Ön kayıt: `docs/superpowers/specs/2026-11-25-yuruyus-48c-onkayit.md` (e8f031e; kod e170588, ikisi de
kapı sonucu görülmeden). Koşu: `py -I gercek/yuruyus_48c.py kapilar` → `data/zaman/ozet_48c.json` (tür başına 300 seri,
p ≤ 0.01 olanlar; α = 0.05).

| Kapı | Ölçülen | Eşik | Sonuç |
|---|---|---|---|
| Y1 yürüyüşte "bilinmiyor" artışı | 0.213 → 0.521 (+0.308; 169 seri) | ≥ +0.15 | **TUTTU** |
| Y2 dört gerçek biçimde doğru sınıf düşüşü | 0.765 → 0.735 (−0.030; 1 133 seri) | ≤ 0.06 | **TUTTU** |
| Y3 doğru modelde p_oz < 0.05 oranı | 0.039 (867 seri) | ≤ 0.07 | **TUTTU** |
| Y4 korunum | 5.6e-17 | ≤ 1e-9 | **TUTTU** |

Çapraz doğrulama: MATLAB (`matlab/oz_capraz.m`, R2015a) 5 seride r₁ ve p_oz birebir aynı (p farkı 0) → geçti.

**Betimleyici.**
- Yürüyüş sınıfları (169 seri):
  - Sınamasız: seviye 66, sürüklenme 53, geçici 14, bilinmiyor 36.
  - Sınamalı: seviye 44, sürüklenme 30, geçici 7, bilinmiyor 88.
- Geçici tür (30 saptanan): doğru 9 → 8.

**Yorum.**
- Sözlükte olmayan bir tür (rastgele yürüyüş), artık yarıdan fazla "bilinmiyor"a gidiyor. Önceden beşte biri gidiyordu.
- Bedel yaklaşık α kadar: gerçek biçimlerin %3'ü "bilinmiyor"a kaydı.
- Y3, sınamanın doğru modelde düzeyini tuttuğunu gösteriyor (0.039 ≤ 0.05). Sabit tasarım model seçimini yok saydığı için
  sınama beklendiği gibi biraz tutucu.
- Yürüyüşlerin yaklaşık yarısı hâlâ bir biçime atanıyor. 20 dönemde tek bir örneğin yürüyüş olduğunu ayırt etmenin sınırı
  budur.
- 48'deki "rastgele yürüyüş daha sık seviye sanılıyor" bedeli büyük ölçüde giderildi.

---

# 65. dal (F5) — Olay istatistiği 20 olaysız kontrol yıldızında (sonuç, 26 Kasım 2026)

Ön kayıt: `docs/superpowers/specs/2026-11-26-kontrol-yildizlari-f5-onkayit.md` (02f3c88; veri indirilmeden, katalogdan seçim
`araclar/f5_kontrol_sec.py`). Kod: `gercek/kontrol_yildizlari.py`, test `testler/test_kontrol_yildizlari.py` (3; 49b yolu kör
yıldızın kaydını birebir üretir). Veri: `py -I araclar/indir_47bc.py f5` (kullanıcı; 18 yıldızda 18, iki yıldızda 17 çeyrek).
Çıktı: `data/f5/sonuc.json`.

**Y1** (genel P ≤ 0.05 olan yıldız ≤ 3/20): **2/20 → TUTTU** (Bin(20, 0.05)'te P(X ≥ 2) = 0.26).

| KIC | genel P | işaretli çeyrek | not |
|---|---|---|---|
| 7777516 | 0.001 | Q6 | Q6'da 13 kadans eşik altında (3 732'de); öteki çeyreklerde 0 |
| 8241074 | 0.001 | Q15 | Q15'te 6 kadans (3 873'te); öteki çeyreklerde 0 |
| 6468146 | 0.338 | — | toplam 1 kadans |
| 10464997 | 0.414 | — | toplam 1 kadans |
| öteki 16 | 1.0 | — | hiç eşik altı kadans yok |

Betimleyici: yıldız başına işaretli çeyrek ortalaması 0.10. Genel P'ler düzgün değil (KS P = 6e-6), ama sapma tutucu yönde:
16 yıldızda hiç eşik altı kadans olmadığı için P = 1 (istatistik bu yıldızlarda sessiz, sınanmış değil).

**Yorum.**
- Sessiz F yıldızlarında istatistik çoğunlukla hiçbir şey görmüyor; görünen iki olay tek çeyreklik ve kısa (6–13 kadans).
  Bunların yıldıza ait gerçek sönümler mi yoksa aletsel mi olduğu bu sınamayla ayırt edilemez (ön kayıttaki sınır);
  hipotez olarak: 8241074, 8241071'in gökyüzünde komşusu (KIC numaraları ardışık) ve Q15'te ortak bir aletsel olay
  olabilir; sınanmadı.
- Kör yıldızdaki beş çeyrek, bu taban oranının (20 yıldızda 2 tek çeyrek) çok üstünde.
- MATLAB: `olay_capraz(fullfile(pwd,'data','matlab_olay_f5'))` (girdi `py -I gercek/kontrol_yildizlari.py matlab`; 26 Kasım,
  kullanıcı): **GEÇTİ** — 20 yıldızda en büyük fark 3.0e-14, blok ve kırpma kümesi farkı 0, referans farkı 0.
