# 43. Dal — Periyodiklik ayrıştırıcısı (FFA) ve zaman-blok (Z) sıfır dünya ailesi: tasarım

Tarih: 20 Kasım 2026. Program: `docs/superpowers/specs/2026-11-19-bilim-dongusu-design.md`, alt proje 3. Literatür:
`docs/literatur/2026-11-19-ajan-D-*.md` (3. bölüm). Kararları kullanıcı kuralı gereği Claude verdi (19 Kasım).

## Amaç

1. Uzun periyotlu ve dar darbeli sinyaller için FFT'den daha duyarlı olan FFA'yı kendi numpy kodumuzla yazmak.
2. Periyodikliği bir **ayrıştırma** olarak kaydetmek: x = taban + periyodik + kalan, korunum tam.
3. Yanlış alarm oranını varsayımla değil, veriden üretilen **Z sıfır dünyalarıyla** kalibre etmek. Literatürde bu
   kalibrasyon çoğunlukla sezgisel (beyazlatma, running median; ajan D, 4. madde). Özgünlük adayı burada.
4. "Tek parlak darbe" ve BİLİNMİYOR'u periyodikliğe karşı her zaman yarıştırmak (bir-darbe-çıkar sınaması).

## Bileşenler

**`moduller/rf/periyodiklik.py`**
- `taban_cikar(x, pencere)`: kayan medyan, pencere = 4 × aranan en uzun periyot. Taban bir bileşendir.
- `normalle(r)`: sağlam z (medyan, 1.4826·MAD).
- `ffa(x, p)`: Staelin FFA. Seri m = 2^k satıra (her satır p örnek) katlanır. Taban periyodu p ile p+1 arasında m deneme
  periyodu için profiller O(m p log m) işlemle çıkar. Profil k, satır i'yi i·k/(m−1) örnek (yuvarlanmış) kaydırarak
  toplar. Testte kaba kuvvet katlamayla birebir karşılaştırılır.
- `profil_snr(prof, m, genislikler)`: dairesel kutu süzgeci. S/N = (pencere toplamı − w·ort) / sqrt(m·w·(1 − w/p)).
  Birim varyanslı girdide gürültü için N(0,1) dağılır.
- `ffa_ara(x, tsamp, Pmin, Pmax)`: oktavlar. Oktav j'de seri 2^j ile seyreltilir (komşu toplamı / sqrt(2^j)), taban
  periyotları b … 2b−1 örnek (b = 64). Çıktı: periyot, S/N, genişlik, oktav.
- `bir_darbe_cikar(x, P, tsamp)`: en parlak tek olay (kutu S/N) penceresi sıfırlanıp yeniden katlanır. Katlanmış S/N
  oranı < 0.5 ise "tek parlak darbe".
- `PeriyodikFFA(Decomposer)`: 1B seri için bileşenler taban, periyodik (profil fazla yerleştirilir), kalan. 2B veri için
  ayrıştırıcı, DM ızgarasındaki en iyi seride arar ve her kanala kendi gecikmesiyle katlanmış şablonu koyar (`pulsar.py`
  ile aynı kalıp).

**Z ailesi (`moduller/rf/sifir_aileleri.py`)**
- `zaman_blok(x, Lmin, Lmax, rng)`: seri, uzunlukları [Lmin, Lmax] aralığında rastgele olan bloklara bölünür ve
  blokların sırası karıştırılır. Rastgele blok boyu, blok boyunun periyodun katı olmasıyla oluşabilecek sızıntıyı önler.
- Çok ölçekli: oktav [P, 2P) için Lmin = 0.5·P, Lmax = P. Böylece her blokta bu oktavdaki periyotlardan en fazla bir darbe
  kalır ve darbeler arası aralık bozulur. Blok içindeki kırmızı gürültü, tek darbe ve parazit patlaması korunur.
- Kalibrasyon: her oktav için 40 Z dünyası üretilir. Oktav p'si, verinin en büyük S/N'sinin o oktavın Z dünyalarındaki en
  büyük S/N'lere göre deneysel p'sidir. Genel p, 42. daldaki genel testle aynı kuruluşa sahiptir: en küçük oktav p'si,
  her Z dünyasının diğerlerine göre en küçük p'sinden oluşan dağılıma karşı değerlendirilir.

**Karar (`cekirdek` arayüzü değişmez):** adaylar periyodik / tek parlak darbe / BİLİNMİYOR. Genel p ≥ 0.05 ise "periyodik
değil". p < 0.05 olup bir-darbe-çıkar oranı < 0.5 ise "tek parlak darbe". Diğer durumda "periyodik", harmonik notuyla
(P, 2P, P/2, 3P, P/3).

## Sınama yatağı

`gercek/periyodiklik.py`. 1B sentetik seri: 64 s, tsamp 2 ms. Beyaz gürültüye AR(1) kırmızı gürültü (ρ = 0.999, eşit
varyans), yavaş taban sürüklenmesi ve Poisson sayıda (ortalama 3) geniş parazit patlaması (S/N 10–40, genişlik 20–200 ms)
eklenir. Aranan periyotlar 0.2–12.8 s (6 oktav). Karşılaştırma (betimleyici): beyaz gürültü varsayımıyla analitik eşik,
faz rastgeleleştirme yüzeyi ve mevcut FFT harmonik toplamı (`moduller.rf.arama.en_guclu_periyot`).

Gerçek veri: 4 Lovell Crab dosyası (M5'tekilerle aynı sınama grubu), girdi `lovell_kalinti` kalıntısı, DM 0–100
ızgarası (adım, bant boyunca gecikme ≤ 2 örnek), periyotlar 20 ms – 2 s.

## MATLAB

`matlab/ffa_dogrulama.m`: FFA profilleri kaba kuvvet katlamayla, profil S/N formülü ve Z blok karıştırmanın korunumu
(toplam ve değer çoklu kümesi) bağımsız olarak yeniden hesaplanır.

## Hedef olmayanlar

İvme araması, ikili sistem, alt harmonik toplamı, riptide'la karşılaştırma (riptide kurulumu indirme gerektirir;
ertelendi). Teşhis düzeltmesi (42. dal M3) bu dala girmez; ayrı bir ön kayıtla yapılır.
