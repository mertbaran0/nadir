# 0. Dal — Çekirdek İskelet ve Modül Mekanizması: Tasarım

Tarih: 8 Kasım 2026 · Durum: kullanıcı incelemesinde · İlgili: `docs/proje-tanimi.md` (bölüm 3–7, 10)

## 0. Bağlam ve durum düzeltmesi

- `docs/proje-tanimi.md` bölüm 9, Python (18 test) ve MATLAB (22 test) sürümlerinin var olduğunu söylüyor.
  **Bu kod mevcut değil.** Sistem sıfırdan yazılacak. Bölüm 9, 0. dal bitince gerçeğe göre güncellenecek.
- Yol haritası yeniden çizildi (ağaç aşağıda). Proje tanımındaki eski "1. adım" (gerçekçi sentetik veriyle
  stres testi) yeni ağaçta 1. dal (üreteç) + 4. dal (stres testi) olarak ikiye ayrıldı.

### Yeni yol ağacı

```
0. TEMEL               ← BU BELGE
   0a İskelet · 0b Zarf/sözleşme · 0c Korunum · 0d Modül takma mekanizması
1. SENTETİK VERİ ÜRETECİ   1a temel (gürültü, pulsar, patlama) · 1b bozucular (kırmızı gürültü,
                           sürüklenme, kırpılma, yersel periyodik parazit)
2. MOTOR ÇEKİRDEĞİ         2a tür tanıma (önce kurallar) · 2b döngü · 2c kovalar
3. RF MODÜLÜ               3a arka plan + RFI · 3b DM + periyodiklik · 3c MATLAB çapraz doğrulama
4. STRES TESTİ             motor nerede bozuluyor
5. GERÇEK VERİ KANITI      FRB 121102, raporlanmış 133 olay
6. YAPAY ZEKÂ              6a imza tarayıcı · 6b yönetici · 6c hipotez üreteci + sınama
7. İKİNCİ GERÇEK ALAN      genelliğin kanıtı
8. CANLI ARAYÜZ + RAPOR
9. MAKALE                  özgünlük taraması, karşılaştırmalar, yazım
```

Not: 0. dal, 2. dalın iskeletini (döngü, kovalar, tür tanıma arayüzü) **yer tutucu mantıkla** kurar.
2. dal bu iskeleti gerçek davranışla doldurur.

## 1. Amaç

Veri türünden bağımsız bir çekirdek kurmak. Her veri türü (RF, parçacık dedektörü, ışık eğrisi...)
kendi ayrıştırma mantığını bir **modül** olarak getirir; çekirdek modülleri yükler, döngüyü yönetir,
her adımı denetler ve kaydeder. Yeni veri türü eklemek = yeni modül klasörü, çekirdeğe dokunmadan.

Ortak ilke: **veri olabildiğince kaybedilmez.** Kaybedilen yerde keşfedilmeyi bekleyen bir şey olabilir.

## 2. Sistemin akışı

```
Veri girer → ÇEKİRDEK tanır → ilgili MODÜL ayrıştırır
                    ↓
     ORTAK YAPAY ZEKÂ (çekirdekte; 0. dalda kural tabanlı yer tutucu)
     imza kontrolü · anomali testi · kovaya yerleştirme
                    ↓
     KOVALAR (sürekli yenilenir) ←── döngü: başka yöntem dene, tahmin et, sına
                    ↓
     Yeni imza → insan onayı → kitaplık sürümü artar
```

## 3. Klasör yapısı

```
C:\Makale Çalışmam\
├─ cekirdek/
│  ├─ zarf.py            veri + kimlik + meta (güven etiketli) + kayıp kaydı
│  ├─ modul_arayuzu.py   modülün sağlaması zorunlu 6 parça
│  ├─ kayit_defteri.py   modülleri kaydeder, eksik modülü reddeder, tanı yarışması
│  ├─ dongu.py           blok döngüsü + bütün döngüsü, bütçe, durma kuralı, deneme cezası
│  ├─ korunum.py         6 denetim, modülün birleştirme kuralını çağırır, rapor zorunlu
│  ├─ kovalar.py         güven × sınanma, hareket geçmişi, silme yok, yeniden puanlama
│  ├─ puanlayici.py      ortak yapay zekâ arayüzü + kural tabanlı yer tutucu
│  ├─ gunluk.py          çalıştırma kaydı (JSON), yeniden üretme
│  └─ bloklama.py        taşmalı bloklar, sahip blok kuralı, paralel çalışma, memmap
├─ moduller/
│  └─ oyuncak/           en basit modül; çekirdeğin türden bağımsızlığını kanıtlar
├─ testler/
├─ matlab/
└─ docs/  (proje-tanimi.md, nasil-calisir.md, superpowers/specs/)
```

- **Bağımlılık yönü:** modüller çekirdeği kullanır; çekirdek hiçbir modülü import etmez (testle zorlanır).
- **Dil:** Python ana dil. Kod içi isimler İngilizce, açıklamalar ve dokümanlar Türkçe.
  Dosya adları yukarıdaki gibi Türkçe-ASCII.
- **Paketler:** `numpy`, `scipy`, `pytest`. PyTorch 6. dala kadar yok.
- **Python sürümü:** Makinede Python 3.14 kurulu. Proje sanal ortamda (`.venv`) çalışır.
  PyTorch'un 3.14 desteği 6. dal başında kontrol edilecek; gerekirse 6. dal için ayrı ortam.
- Her modülün başında 2–3 satır açıklama: ne yapar, neden var, neye bağlı.

## 4. Zarf

| Alan | İçerik |
|---|---|
| `payload` | Modülün kendi veri yapısı. Çekirdek sayıları okumaz, yalnız modüle iletir. |
| `identity` | Kaynak yol, SHA-256, okuma zamanı, modül adı + sürümü |
| `meta` | Her alan: `value`, `status` ∈ {doğrulanmış, belgelenmiş, bilinmiyor, çelişkili}, `source`. Bilinmeyen tahmin edilmez. |
| `loss_record` | Sensörün bizden önce kaybettikleri: doyma/kırpılma maskesi, nicemleme bit sayısı, örnekleme, cihazın kapattığı kanallar |

- Orijinal yük **salt okunur** kilitlenir (`ndarray.flags.writeable = False`; tablo yükleri için
  eşdeğer donmuş yapı). Değiştirme girişimi hata verir.

## 5. Modül sözleşmesi (6 zorunlu parça)

```
Module
├─ name, version (anlamsal sürüm: MAJOR.MINOR.PATCH)
├─ 1. recognize(source)   → Recognition(score ∈ [0,1], reason)
├─ 2. read(source)        → Envelope
├─ 3. decomposers[]       applicable(residual) → (bool, reason)
│                         extract(residual)    → Component        (girdiyi değiştiremez)
├─ 4. signatures[]        features(component)  → vektör (ortak yapay zekâ kullanır)
│                         match(component)     → skor
├─ 5. conservation        combine(components, residual) → yeniden birleştirme (modülün birleştirme kuralı)
│                         check(original, components, residual) → modüle özel ek denetimler
└─ 6. noise_model(data)   → gürültü tahmini; sinyallerden etkilenmeyen sağlam yöntemle (ör. medyan tabanlı)
```

- Eksik parçası olan modül kayıt defterine **kabul edilmez**.

### Bileşen

| Alan | İçerik |
|---|---|
| `data` | Modül biçiminde; tam dizi **veya** parametrik temsil (yeniden üretilebilir) |
| `uncertainty` | Hata payı |
| `params` | Ör. DM, periyot, profil |
| `provenance` | Ayrıştırıcı adı, adım no, sıra, blok kimliği |

- **Parametrik saklama:** İfade edilebilen bileşen parametreleriyle tutulur; gerektiğinde yeniden üretilir.
  Yeniden üretim de korunum denetiminden geçer. Parametrik olmayan bileşenler ve kalıntı diskte
  `numpy.memmap` olarak tutulur.

## 6. Döngü

### İki katman

1. **Blok döngüsü:** Yerel olaylar (patlama, parazit). Her blok bağımsız ve paralel işlenebilir.
2. **Bütün döngüsü:** Blok kalıntılarını birlikte inceler (periyodiklik, zayıf tekrar eden sinyaller).
   Blok döngüsünün "gürültü" diye bıraktığı kalıntı bütün döngüsünün girdisidir.

### Bir döngü turu

```
1. TANI   tüm modüllere sor; en yüksek skor kazanır.
          skor < tanı eşiği (başlangıç 0.5, keyfi) veya beraberlik (ilk iki skor farkı < 0.1)
          → "bilinmiyor", insana sorulur; tahminle ilerlenmez.
2. kalıntı = orijinal
   a. uygun ayrıştırıcıyı seç (sıra kaydedilir)
   b. bileşen çıkar → yeni kalıntı
   c. korunum denetimi → geçmezse: adım geri alınır, kaydedilir, ayrıştırıcı + parametre
      "başarısız" işaretlenir ve aynı parametreyle bir daha denenmez
   d. bileşeni puanla → kovaya koy
   e. tanınmayan kaldıysa → kitaplıktan başka yöntem/parametre/sıra dene
   f. durma kuralı
3. kalan kalıntı → K4, silinmez
```

### Durma kuralı (biri yeterli)

- Bütçe doldu (en fazla N deneme; ayarlanabilir, başlangıç N = 50, keyfi).
- Kalıntı, gürültü modeline göre gürültüden ayırt edilemiyor (istatistik testi).
- Son adımda çıkarılan bileşen gürültü düzeyinin altında.

### Deneme cezası

Toplam deneme sayısı (yöntem × parametre × sıra) kaydedilir; anomali anlamlılığı buna göre düzeltilir
(çoklu deneme düzeltmesi). Amaç: sistemin gürültüden desen "uydurmasını" önlemek.

### Hata yönetimi

Bir ayrıştırıcı ya da modül istisna fırlatırsa: adım başarısız sayılır, yarım durum geri alınır,
istisna günlüğe yazılır, döngü bir sonraki seçenekle devam eder. Sessiz yutma yok.

## 7. Korunum

Kalıntı "orijinal − bileşenler" diye tanımlanırsa toplam her zaman tutar ve kontrol anlamsız olur.
Bu yüzden korunum, **gerçek kayıp yollarını** ayrı ayrı denetler:

| # | Denetim | Yakaladığı |
|---|---|---|
| 1 | Orijinal hash'i değişmedi | Orijinalin bozulması |
| 2 | Bileşen + kalıntı boyutları orijinalle aynı; örnek/kanal/olay atılmamış | Sessiz kırpma, seyreltme |
| 3 | Çekirdek, modülün `combine` kuralıyla float64'te bağımsız yeniden birleştirir | Hesap hatası |
| 4 | Yeni NaN / sonsuz yok | Sayısal patlama |
| 5 | Maskelenmiş veri silinmemiş, maskeyle duruyor | Atılan keşif adayı |
| 6 | Aşırı çıkarma yok: kalıntının gürültüsü artmadı, kalıntıda bileşenin ters izi yok | Kendi hatasını anomali sanma |

- **Tolerans (çekirdek içi):** `max|orijinal − yeniden birleştirme| ≤ 1e-10 × max|orijinal|`, tüm hesap float64.
- **Tolerans (Python ↔ MATLAB):** başlangıç 1e-7; kalibre edilecek.
- **Toplanamayan etkiler:** birleştirme kuralı modülündür. Ör. RF kırpılması: kayıp kaydına işlenir,
  bu örnekler anomali aramasında "güvenilmez" işaretlenir, atılmaz.
- **Olay listeleri:** korunum = her olay kimliği bileşenler + kalıntı içinde tam olarak bir kez geçer.
- Denetim 6'nın eşikleri (gürültü artışı, ters iz korelasyonu) başlangıçta keyfidir; kalibre edilecek.

## 8. Bloklama

- Veri taşmalı bloklara bölünür. Her örneğin bir **sahip bloğu** vardır; taşma yalnız bağlam içindir.
- Bir olay, merkezinin düştüğü blokta sayılır (çift sayım yok, sınırda kayıp yok).
- Her bloğun rastgele tohumu ana tohumdan türetilir; paralel ve sıralı çalışma aynı sonucu verir.
- Bellek: büyük diziler `memmap` ile SSD'de.

## 9. Kovalar ve ortak yapay zekâ

### Aday kaydı

```
Candidate
├─ id, component_refs
├─ distribution: {imza_adı: olasılık, ..., UNKNOWN: olasılık}  (toplam = 1)
├─ confidence_band: high / medium / low
├─ test_status: untested / passed / failed
├─ calibrated: bool        (kalibrasyon yapılana kadar False ve her çıktıda görünür)
└─ history: [(zaman, eski kova, yeni kova, gerekçe, kod sürümü, kitaplık sürümü)]
```

### İki eksenli kova eşlemesi

| | Sınanmadı | Sınandı, geçti | Sınandı, kaldı |
|---|---|---|---|
| Yüksek güven | K3 | **K1** | K4 + çelişki işareti |
| Orta güven | K3 | K2 | K4 |
| Düşük / UNKNOWN baskın | **K4** | K2 (düşük) | K4 |

- Başlangıç eşikleri: yüksek ≥ 0.80, orta 0.50–0.80. **Keyfi; kalibre edilecek.**
- Hiçbir aday silinmez. Kova değişimi geçmişe yazılır.
- Kitaplık sürümü değişince tüm adaylar yeniden puanlanır; eski puanlar geçmişte kalır.

### UNKNOWN nasıl yarışır

UNKNOWN skoru, adayın en yakın bilinen imzaya **uzaklığından** türetilir (açık küme tanıma).
Hiçbir imzaya yakın olmayan aday UNKNOWN'a gider; en yakın imzaya zorla atanmaz.

### Paylaşımlı atama

Aynı parçayı iki imza isterse zorla bölüştürülmez; olasılıkla ikisine bağlanır.

### Puanlayıcı

- 0. dalda: kural tabanlı yer tutucu, nihai yapay zekâyla **aynı arayüz**.
- 6. dalda: yer tutucunun yerine eğitilmiş model geçer; çekirdek değişmez.
- Sınama: 0. dalda yalnız `test_status` alanı ve sınama arayüzü. Sınama motoru 6c dalında.
- Yeni imza kitaplığa yalnız **insan onayıyla** girer; kitaplık sürümlüdür.

### Kalibrasyon

Sentetik veriye gerçek değeri bilinen sinyaller eklenip güvenilirlik grafiği çıkarılır (1. ve 4. dal).
O zamana kadar `calibrated = False`.

## 10. Günlük ve yeniden üretilebilirlik

Her çalıştırma bir JSON kaydı üretir: girdi hash'i; kod, modül ve kitaplık sürümleri; ana tohum;
her adımda ayrıştırıcı, sıra, korunum raporu, kova hareketi ve gerekçesi; toplam deneme sayısı.

- Aynı kayıt + **aynı makine/platform** → bit bit aynı sonuç.
- Farklı makine/platform → sonuçlar çekirdek toleransı içinde aynı (kayan nokta farkları yüzünden
  bit eşitliği garanti edilmez; bu açıkça yazılır).

## 11. Testler (önce test, sonra kod)

| Grup | Doğrular |
|---|---|
| Sözleşme | Eksik parçalı modül reddedilir |
| Kilit | Orijinali değiştiren ayrıştırıcı hata verir |
| Korunum | 6 denetimin her biri için bilerek bozuk ayrıştırıcı; denetim yakalar |
| Bağımlılık | Çekirdek modül import etmiyor |
| Bloklama | Sınırdaki olay kaybolmuyor, iki kez sayılmıyor; paralel = sıralı |
| Döngü | Saf gürültüde durur, sahte aday yok; bütçe aşılmaz; başarısız parametre tekrar denenmez; istisna yutulmaz |
| Kova | Aday silinmez; UNKNOWN her zaman dağılımda; yeniden puanlama geçmişi korur |
| Yeniden üretim | Aynı kayıt → aynı sonuç |
| Oyuncak uçtan uca | tanı → oku → ayrıştır → korunum → kova → günlük |

## 12. MATLAB

0. dalda çekirdek iskeletin MATLAB kopyası yazılmaz. Kullanıcıya korunum denetiminin
(denetim 3 ve 6) küçük bir MATLAB doğrulaması çalıştırılır. Tam çapraz doğrulama 1. ve 3. dalda.

## 13. Bitti ölçütü

1. Tüm testler geçiyor.
2. Oyuncak modül uçtan uca çalışıyor.
3. Aynı kayıtla yeniden çalıştırma birebir aynı sonucu veriyor.
4. `docs/nasil-calisir.md` yazıldı/güncellendi.
5. 5 dakikalık özet + makale için 3 soru-cevap hazırlandı.
6. `docs/proje-tanimi.md` bölüm 9 gerçeğe göre düzeltildi.

## 14. Kapsam dışı

RF modülü, sentetik veri, eğitilmiş yapay zekâ, hipotez sınama motoru, arayüz, internet erişimi (A8),
diğer gözlemlerle karşılaştırma (A7), tek dosyada birden fazla veri türü. Hepsi kendi dallarında.

## 15. Bilinen sınırlar (makalede açıkça yazılacak)

- Tam sönümleşen kaynaklar (ör. −sin + sin) tek ölçümden ayrılamaz; sistem bu durumda hangi ek
  ölçümün gerektiğini söylemelidir.
- Sensör neyi ölçüyorsa onu ayırabiliriz (RF verisinde kuark imzası yoktur).
- "Yeni ayrıştırma prensibi üretme" başlangıçta yöntem kitaplığından seçim + parametre aramasıdır.
- Ayrıştırma model bağımlıdır; sonuçlar "şu varsayıma göre" diye raporlanır.
- Anomali puanı keşif değildir; hipotezler bulgu olarak yazılmaz.
