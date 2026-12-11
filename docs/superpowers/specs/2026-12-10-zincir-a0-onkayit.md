# Ön kayıt — Zincir adım 1: A0 tanıma + A1 kilit motor yolunun başında (76. dal)

Tarih: 10 Aralık 2026. Bu belge sonuçlardan önce yazıldı ve commit edildi; sonradan değiştirilmez (yalnız tarihli düzeltme).

## Arka plan ve düzeltme

`docs/nasil-calisir.md`'deki aşama tablosu A2, A5, A7, A8, A10 için "yazılmadı" diyordu. Bu eskimişti:

- A2 yönetici: 56. dal.
- A5 fikir motoru: 44. dal.
- A0 tür profili ve A8 katalog bağlama: 45. dal.
- A7/A10 terfi (K4 kümeleme): 46b. dal.
- A0 tür tanıma: 54. dal.

Hepsi kendi ön kayıtlarıyla ayrı ayrı sınandı. Eksik olan, bu parçaların **tek bir motor yolunda art arda** çalışmasıdır.
75a'daki "bütün motor" yalnız A1 (okuma), A3, A4 ve A6'yı kullandı. Radyo modülü ve veri dosyaları elle verildi.

Bu dal zincirin ilk halkasıdır. Dosya motora girmeden önce üç şey yapılır:

1. **A0 tanıma:** kayıt defteri yarışması yapılır. Kazanan `rf` değilse ya da sonuç "bilinmiyor" ise dosya işlenmez ve
   sebebi yazılır.
2. **A0 tür profili:** başlık alanları veriyle denetlenir. "Çelişkili" bir alan varsa dosya işlenmez.
3. **A1 kilit:** orijinal dosyanın SHA-256'sı işten önce ve sonra alınır.

Ayrıca motorun okuyucusunun kullandığı geometri başlıkla karşılaştırılır. Denetlenen alanlar tsamp, fch1, foff ve nchans.
Uyuşmazlık "çelişkili" sayılır. Profile kaynak adı (`source_name`) "belgelenmiş" alan olarak eklenir. Bu alanı ileride A8,
kaynağı kataloğa bağlarken kullanacak; bu dalda başka hiçbir yerde kullanılmaz.

## Önceden söylenen

Bu halka tespiti **değiştirmemelidir**. Katkısı güvenliktir:

- tanınmayan ya da üst verisi çelişkili veri işlenmez;
- orijinal dosyaya dokunulmadığı kanıtlanır.

Lovell dosyalarında beklenen sonuç: hepsi geçer, adaylar 75a ile birebir aynı çıkar.

## Kapılar

| Kapı | Ölçüt |
|---|---|
| Z1 tanıma | 31 Lovell dosyasının 31'i `rf` olarak tanınır |
| Z2 profil | 31 dosyanın hiçbirinde "çelişkili" alan yok; okuyucu geometrisi başlıkla aynı |
| Z3 kilit | 31 dosyanın SHA-256'sı ileri işten önce ve sonra aynı |
| Z4 değişmezlik | Zincirden geçen ileri (dünyasız) iş, 31 dosyanın hepsinde 75a ile aynı aday listesini verir (t_s, dm, snr, karar, kova). 75a sonucu (24/24, eşik 6.911) bu yüzden zincirde de geçerli olur |
| Z5 tuzaklar | Üç tuzak dosyanın üçü de işlenmez |

Z5'teki üç tuzak:

- rastgele baytlı bir `.fil` → "bilinmiyor" beklenir;
- başlığında `nchans` 800 → 801 değiştirilmiş bir Lovell kopyası (ilk 8 MB) → "çelişkili" beklenir;
- bir JSON dosyası → "bilinmiyor" beklenir.

Tuzaklar geçici klasörde üretilir; orijinal veriye dokunulmaz.

Bilinen sınırlar: başlığı geçerli, içi düz gürültü olan dosya (katlamada yapı yok) "denetlenemez" kalır ve işlenir;
bu kurala göre doğrudur, çünkü gürültü de geçerli bir filterbank'tir. `tsamp` bağımsız olarak denetlenemiyor (Lovell başlığında nsamples yok). Başlıkta değiştirilmiş bir tsamp
yakalanmaz. Bu sınır olduğu gibi raporlanır, tuzak olarak sayılmaz.

## Çapraz doğrulama

MATLAB, `kanal_periyodu` katlama istatistiğini bağımsız olarak yeniden hesaplar: her dosyanın ilk 4 MB'ında n − 8 … n + 8
periyotları ve oran. Python ile fark ≤ 1e-9 (bağıl) olmalıdır.
