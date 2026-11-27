# 3. Dal — RF Modülü: Tasarım

Tarih: 9 Kasım 2026 · Durum: kullanıcı incelemesinde · Dal: `dal-3-rf` (`dal-1-sentetik` üstüne)
İlgili: `docs/literatur/2026-11-08-ayristirma-yontemleri.md`, `docs/literatur/2026-11-08-ozgunluk-taramasi-1.md`,
`docs/superpowers/specs/2026-11-08-sentetik-uretec-design.md`

Kullanıcı tercihi (8 Kasım): ara sorular yok; kararlar burada gerekçesiyle verildi, tasarım + plan tek seferde onaylanır.

## 1. Amaç

Radyo zaman-frekans verisini çekirdeğe takılan bir **alan modülü** (`moduller/rf/`) ile ayrıştırmak: arka plan,
dar bant parazit, geniş bant parazit, periyodik zaman paraziti, tek darbe (FRB) ve pulsar bileşenlerine; her adım
çekirdeğin korunum denetiminden geçer, hiçbir şey atılmaz.

Makale hedefiyle bağı: Hombal ve ark. 2026'da ZDMF düşük DM'li (DM < 100) darbeleri yok ediyor. Bu modülün
**geniş bant parazit ayrıştırıcısı**, çıkarmadan önce olayın dispers olup olmadığını sınar ("korumalı" çıkarım).
Bu dal, bunun küçük ölçekli kanıtını (bir test olarak) içerir; tam kıyaslama 4. dalda.

Kapsam dışı: çoklu hüzme (G1) ile ortak ayrıştırma (çekirdekte "gözlem grubu" yok — ayrı dal), FFA (bkz. §6),
IQRM/ZDMF'nin resmî kodlarıyla kıyaslama (4. dal), yapay zekâ (6. dal), gerçek teleskop verisi (5. dal).

## 2. Çekirdek değişikliği: iki isteğe bağlı kanca

Sorun: Döngünün iki gürültü kararı **örnek başınadır** (`residual_is_noise`: en büyük örnek sapması;
`below_noise`: bileşenin en büyük örnek değeri). Dispers bir darbe örnek başına gürültünün altındadır
(S/N 42.4, 256 kanal, 39 örnek → genlik ≈ 0.42σ); yalnız kanal ve zaman boyunca toplanınca görünür. Çekirdek
gerçek darbeleri reddederdi.

Çözüm (geriye uyumlu): `Module`'e iki isteğe bağlı yöntem.

| Yöntem | Varsayılan (bugünkü davranış) | RF modülünde |
|---|---|---|
| `kalinti_gurultu_mu(residual) -> bool` | çekirdeğin mevcut `residual_is_noise` kuralı | hızlı tek darbe taraması + geniş bant olay taraması eşik altındaysa True |
| `bilesen_onemi(component, residual) -> float` | `max|bileşen| / gürültü düzeyi` | bileşenin eşleşmiş süzgeç S/N'si (kanal ve zaman boyunca toplanmış) |

`below_noise` kuralı `bilesen_onemi < 1` olur (varsayılan için birebir aynı). 0. dalın tüm testleri değişmeden geçmeli.

## 3. Veri sözleşmesi

- **Yük:** `(n_kanal, n_ornek)` float64 dizi, kanal 0 = en üst frekans. Tek hüzme.
- `length` = n_ornek; `take/concat/place` **zaman ekseninde** (eksen 1). Çekirdeğin blokları zaman blokları olur.
- **Okuyucu (`oku`)** iki biçimi tanır:
  - `.fil` (SIGPROC 8 bit; `sentetik.sigproc.fil_oku`): tanı skoru 0.9 başlık geçerliyse. uint8 → float64,
    `(x − 128)/16` ile σ ≈ 1 birimine. **Kayıp kaydı:** "nicemleme 8 bit" + 0/255 değerlerinin maskesi (doyma).
  - Sentetik vektör klasörü (`veri.npz` + `uretim.json`): skor 0.95. Kayıpsız float64. Kayıp kaydı: üretim
    kırpma maskesi varsa (`katmanlar.npz`).
- **Meta:** `tsamp`, `fch1`, `foff`, `nchans` → DOCUMENTED (başlık/üretim dosyasından); `birim` → UNKNOWN;
  `kaynak_konumu` → DOCUMENTED (başlık) ya da UNKNOWN.

## 4. Ayrıştırıcılar (çalışma sırası = liste sırası)

| # | Ad | Kapsam | Ne çıkarır | Koruma (pulsu yememek için) |
|---|---|---|---|---|
| 1 | `arka_plan` | yerel | Kanal başına yavaş taban: zaman boyunca kayan medyan (pencere 2 s) + kanal ortalaması (bant geçirgen) | Pencere en geniş darbeden (0.8 s) ≥ 2.5 kat; aşırı çıkarma denetimi (çekirdek #6) |
| 2 | `dar_parazit` | yerel | IQR aykırı kanallar (kanal istatistiği: lag-1 öz-ilinti, IQRM'nin varsayılanı ACF1); bileşen = o kanallarda kayan medyan (kısa pencere 0.2 s) ile kestirilen parazit seviyesi | Dispers darbe tek kanalda kısa sürer; medyan onu almaz. Kanal içinde darbe ile ayrılamayan anlık parazit → "ayrıştırılamaz" notu (G1 gerekir) |
| 3 | `genis_parazit_korumali` | yerel | Sıfır-DM serisinde aykırı zaman örnekleri (≥ 5σ_MAD); bileşen = o anlarda kanal başına ZDMF ağırlıklı sıfır-DM katkısı (Men ve ark. 2019 kuralı) | **Dispersiyon sınavı:** olay penceresinde DM 0 ile DM ızgarası (0 < DM ≤ 3100) dedispersiyonu karşılaştırılır; en iyi DM > 0 S/N'si, DM 0 S/N'sinden ≥ %10 yüksekse olay **çıkarılmaz** (dispers = gökten olabilir), aday olarak bırakılır |
| 4 | `periyodik_parazit` | küresel | Sıfır-DM serisinin tayfındaki güçlü çizgiler (≥ 25 × medyan güç); bileşen = o periyotla katlanmış ortalama şablon, etkilenen kanallarda | Yalnız DM 0'da güçlü olan periyotlar (aynı periyot DM > 0'da daha güçlüyse pulsar sayılır, dokunulmaz) |
| 5 | `tek_darbe` | küresel | DM ızgarası × kutu genişliği ızgarası aramasında en yüksek S/N (≥ 7) olay; bileşen = parametrik kutu darbe (DM, t0, W) × kanal başına en küçük kareler genliği | Çıkarım parametrik ve yeniden üretilebilir; aşırı çıkarma denetimi |
| 6 | `pulsar` | küresel | En iyi DM'de dedisperse serinin FFT + harmonik toplamıyla periyot; bileşen = katlanmış profil şablonu, kanal gecikmeleriyle | Yalnız DM > 0'da anlamlı periyot |

Izgaralar:
- **DM:** 0'dan 3100'e; adım, bant boyunca gecikme farkı ≤ 1 örnek olacak biçimde (`kucuk`'ta ≈ 1.3 pc/cm³).
  Basit kaba-sonra-ince arama (kaba adım × 8, en iyi çevresinde ince) hesap süresini düşürür.
- **Kutu genişliği (örnek):** 1, 2, 3, 4, 6, 9, 14, 20, 30, 45, 68, 100, 150, 225, 340, 510, 770, 1150 —
  2'nin kuvvetinden sık (literatür: 2^n adımları dalgalanma kaybı yaratıyor).

Tüm eşikler (`IQR k = 3`, sıfır-DM 5σ, dispersiyon %10, tek darbe S/N 7, tayf 25×, pencereler) `moduller/rf/ayarlar.py`
içinde, "keyfi, kalibre edilecek" notuyla.

## 5. İmzalar, gürültü modeli, korunum

- **İmzalar** (parametrelere bakan kural tabanlı; 6. dalda yapay zekâ): `arka_plan`, `rfi_dar`, `rfi_genis`,
  `rfi_periyodik`, `frb_tek_darbe` (DM > 0, tek), `pulsar` (DM > 0, periyodik). Her bileşen kendi ayrıştırıcısının
  imzasına 1, diğerlerine 0 eşleşme verir; "DM 0 ama dispersiyon sınavını geçemedi" gibi belirsiz durumlarda iki
  imzaya da kısmi skor (ör. 0.5 / 0.5) → çekirdek UNKNOWN'u yarıştırır.
- **Gürültü modeli:** kanal başına birinci farkların MAD'i / √2 (yavaş taban ve kırmızı gürültüden az etkilenir);
  düzey = kanalların medyanı.
- **Korunum:** toplamsal (`combine` = toplam, `subtract` = fark). Ek denetim gerekmez; çekirdeğin 6 denetimi geçerli.
  `.fil` girdisinde nicemleme ve doyma kayıp kaydında → çekirdek bunları "güvenilmez" olarak taşır.

## 6. Ertelenen ve sınırlar

- **FFA** (Morello 2020) uzun periyotta FFT'den duyarlı; resmî paket (riptide) derlemeli ve Windows Uygulama
  Denetimi riski var. Bu dalda FFT + harmonik toplama; FFA ayrı iş.
- Dedispersiyon tamsayı kaydırmalı ve kaba-ince ızgaralı; ağaç/altbant hızlandırması yok (büyük veride yavaş).
- Çoklu hüzme ile ortak ayrıştırma yok; "ayrıştırılamaz" durumu yalnız not olarak kaydedilir.
- Tüm eşikler keyfi; 4. dalda enjeksiyonla kalibre edilecek.

## 7. Testler (sentetik üreteçle, gerçek değeri bilinen veride)

| Test | Kanıtladığı |
|---|---|
| Çekirdek kancaları yokken 0. dalın tüm testleri aynen geçer | Geriye uyumluluk |
| `.fil` ve sentetik klasör okunur; meta etiketleri, nicemleme kayıp kaydı doğru | Okuyucu |
| Arka plan: kazanç + kırmızı gürültülü veride çıkarılan taban darbe akısının < %5'ini alır | Darbe korunur |
| Dar parazit: K1 "dar" kanalları ≥ %90 doğrulukla bulunur; kalıntıda o kanalların ortalaması ≈ 0 | Dar bant temizliği |
| Geniş parazit: DM 0 geniş bant olaylar çıkarılır; **DM 20 ve DM 50 darbe korunur** (bileşene düşen akı < %5) | Korumalı çıkarım |
| **Mini kıyas:** aynı veride basit ZDMF (test yardımcısı) DM 20 darbeyi ≥ %50 bastırır, bizimki bastırmaz | Makale iddiasının küçük kanıtı |
| Periyodik parazit: 50 Hz şebeke kaldırılır, aynı veride pulsar periyodu korunur | Periyot ayrımı |
| Tek darbe: DM ±%5, varış ±2 örnek, genişlik bir ızgara adımı içinde bulunur | Arama doğruluğu |
| Pulsar: periyot ±%0.5 | Periyot bulma |
| Uçtan uca (çekirdek döngüsüyle): parazit + darbe vektörü → adaylar `rfi_dar` ve `frb_tek_darbe`; son korunum geçer; saf gürültüde aday yok | Bütünleşme |

**MATLAB (kullanıcı, dal sonunda):** tek darbe aramasının (DM ızgarası + kutu) bulduğu DM ve S/N bağımsız tekrarlanır.

## 8. Kod yapısı

```
cekirdek/modul_arayuzu.py   + kalinti_gurultu_mu, bilesen_onemi (varsayılanlı)
cekirdek/dongu.py           kancaları kullanır
moduller/rf/
├─ __init__.py, modul.py    RFModule (okuyucu, sözleşme, imzalar, gürültü)
├─ ayarlar.py               tüm eşikler (keyfi)
├─ arama.py                 DM ızgarası, kutu ızgarası, dedispersiyon araması (kaba-ince)
├─ ayristiricilar/          arka_plan, dar_parazit, genis_parazit, periyodik_parazit, tek_darbe, pulsar
└─ imzalar.py
matlab/rf_arama_dogrulama.m, araclar/rf_matlab_icin.py
```
