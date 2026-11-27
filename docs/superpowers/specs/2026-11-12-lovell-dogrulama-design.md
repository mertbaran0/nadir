# 28. Dal — Donmuş hattın yeni bir teleskopta sınanması: Lovell, FRB 121102 (ön kayıt TASLAĞI)

Tarih: 12 Kasım 2026 · Durum: **taslak; veri indirilmedi, hiçbir dosyaya bakılmadı.** Veri indirildikten sonra yalnız başlıklar
okunur (aşağıdaki "Uyarlama"), ön ölçüm yapılır, bu belge tamamlanıp commit edilir; asıl sınama ancak ondan sonra çalışır.

## Neden

Şimdiye kadarki bütün FRB sonuçları aynı iki Arecibo gününde (57644, 57645) elde edildi: "aynı veride, ön kayıtlı, gün bazlı
çapraz". Makalenin en büyük eksiği, donmuş hattın **hiç bakılmamış** bir gözlemde sınanması. J1935+1616 atarca verisi bu iş
için uygun çıkmadı (her darbe S/N ~300; `docs/veri/dogrulama-verisi-adaylari.md`).

## Veri

- **Rajwade ve ark. 2020, "FRB 121102 detections from the Lovell Telescope"**, Zenodo 10.5281/zenodo.3974768, CC-BY-4.0.
- Dosyalar: `R1_filelist.txt` (1.3 kB; her darbe için dosya adı ve dosya içindeki zaman, en yüksek frekans kanalına göre),
  `R1_Lovell_files.tar` (4.1 GB; SIGPROC `.fil`, her dosya tek bir darbenin çevresinden kesit).
- Kaynak aynı (FRB 20121102A, DM ≈ 565), alet ve ekip farklı (Jodrell Bank Lovell 76 m, 1.4 GHz, başka arka uç, başka yıllar).
- **Bilinen cevap:** listedeki darbe zamanları (bizim hattan bağımsız bir ekip ve hatla bulunmuş).

**Sınırlar (önceden yazıldı):** Dosyalar sürekli kayıt değil, kesit. Yanlış alarm hızı yalnız kesitlerin darbe dışı
bölgelerinden ve sıfır dünyalarından ölçülebilir; toplam süre küçük olabilir. Liste yalnız Lovell'in bulduğu darbeleri içerir;
bizim bulup listede olmayan bir aday "yeni darbe" de olabilir, yanlış alarm da.

## Donmuş hat

- Hat: `main` üzerinde `hat-v2` etiketi (27. dal sonu, commit 3586772). Ayrıştırma (SVD prizma, Marchenko–Pastur sınırı),
  tek darbe araması (`aday_ara`, kutu genişlikleri `ADAY_KUTULARI`), DM aralığı **450–650**, S/N kayıt eşiği 6, sıfır dünya
  dönüşümü (5 blok, blok içi ters; `gercek/dunya.py`), kimlik penceresi K = 540–600, yan bantlar Y = 455–530 ∪ 610–645.
- **Kullanılmayanlar:** öğrenen puanlayıcı, CNN ve ayırıcı tanı Arecibo'nun 64 kanallı verisinde eğitildi/kalibre edildi;
  bu veride kullanılmaz (aksi bir aletin modelini başka alete taşımak olur). Sınanan, alete bağımsız ön uçtur.

## Uyarlama (veriye bakmadan yazılan kurallar)

Lovell verisinin kanal sayısı, bant ve örnekleme indirilmeden bilinmiyor. Yalnız BAŞLIKTAN okunup şu kurallarla uyarlanır:
1. **Seyreltme:** örnekleme ≈ 0.655 ms'ye en yakın tamsayı katla (Arecibo'da 81.92 µs × 8).
2. **Aktif kanallar:** dosyanın ilk 1 s'sinde hep sıfır ya da sabit olan kanallar dışarıda; öbürleri aktif.
3. **Sıfır dünya blokları:** aktif kanallar yine 5 bitişik bloğa bölünür (kural aynı).
4. **Parça:** 8 s (kesit 8 s'den kısaysa tüm kesit tek parça) ve örtüşme aynı formülle (`ortusme_ornek`).
5. Kanal sayısı 64'ten büyükse kanallar komşu ortalamayla **64'e yakın en büyük bölene** indirilir (SVD prizmanın Arecibo'daki
   kip oranı korunsun diye). Bu kural, sonuç görülmeden seçilmiştir; etkisi raporlanır.

## Ön ölçüm (asıl sınamadan önce; tanım)

- Dosyalar adlarına göre sıralanır; **ilk %25'i ön ölçüm kümesi**, kalan %75'i sınama kümesidir. Ön ölçüm kümesi asıl
  sınamada kullanılmaz.
- Ön ölçüm kümesinde: (a) darbe dışı toplam süre; (b) sıfır dünyalarda (d1–d20) S/N eşiği, saatte ≤ 1 yanlış alarm için;
  (c) bu eşikte listedeki darbelerin geri bulunma oranı r₀ ve Wilson %95 aralığı.
- Bu üçünden türetilen eşikler ön kayda yazılır ve commit edilir; asıl sınama ondan sonra çalışır.

## Ölçütler (asıl sınama; %75'lik küme)

- **L1 — geri bulma:** listedeki darbelerden ±50 ms ve DM 450–650 içinde bulunan oranı r. Geçme: r ≥ Wilson alt (r₀) (ön ölçümden).
  Ayrıca karşılaştırma: aynı dosyalarda SVD prizmasız (yalnız normalleştirme) hat; McNemar tek yönlü.
- **L2 — kalibrasyon taşınıyor mu:** sınama kümesinin d21–d24 dünyalarında eşik üstü sayı, ön ölçümdeki hıza göre binom
  sınamasıyla uyumlu (p ≥ 0.01).
- **L3 — kimlik:** listede olmayan, eşik üstü ileri adayların DM dağılımı; Y'deki sayıdan K'de beklenen yanlış sayısı (19. dal
  yöntemi, taşıma oranı bu verinin sıfır dünyalarından). **Betimleyici**; ileri verinin yanılma hızı / sıfır dünya hızı oranı raporlanır.
- **L4 — yeni darbe adayları (keşif):** K'de, listede olmayan, yan bant q ≤ 0.05 adaylar listelenir. Hipotezdir; bulgu değildir.

## Değişmez kurallar

- Orijinal arşiv ve dosyalar değiştirilmez; arşiv açılmadan önce listelenir, dosyalar sabit adlarla açılır (güvenilmeyen veri).
- Ön ölçüm sonrası eşik değiştirilmez. Tutmayan ölçüt raporlanır.
- Uyarlama kuralları yalnız başlık okunarak uygulanır; başka bir şey değişirse ek (Ek 1) olarak sonuç görülmeden yazılır.

## Riskler

- Kesitler çok kısaysa (ör. birkaç saniye) parça örtüşmesi (yüksek DM gecikmesi) kesitin büyük kısmını yer; darbe dışı süre
  çok az kalır ve L2/L3 anlamsızlaşır. Bu durumda yalnız L1 raporlanır.
- Lovell darbeleri çok parlaksa (Arecibo'dan ~4 kat küçük ayna, bu yüzden muhtemelen değil) sınama kolaylaşır; S/N dağılımı raporlanır.
- Listede DM ve S/N yok; geri bulmada DM koşulu yalnız arama aralığıdır.

---

## İndirme ve uyarlama kaydı (12 Kasım 2026; yalnız başlıklar okundu)

- **İndirme:** kullanıcı onayıyla. `R1_filelist.txt` 1 301 bayt (MD5 `ea305554…`), `R1_Lovell_files.tar` 4 141 197 005 bayt
  (MD5 `f283a921…`); ikisi de Zenodo'daki değerle aynı. `data/lovell/indirilen/` (değiştirilmez).
- **Arşiv:** açılmadan listelendi: 31 düz `.fil` + 1 sabit bağlantı (`57781_65987_…_000010.fil`, kendine; listede iki darbesi
  olan dosya arşive iki kez eklenmiş). Şüpheli yol yok. Yalnız düz `.fil`'ler `lovell_NNN.fil` adlarıyla `data/lovell/acik/`
  altına açıldı; eşleme `eslesme.json`.
- **Liste:** 31 dosyada 32 darbe (zamanlar 2.5–58.4 s).
- **Başlıklar:** her dosya 60 s, 256 µs, 8 bit, fch1 1732 MHz, kanal 0.5 MHz. 26 dosya 672 kanal (1396–1732 MHz), 5 dosya
  800 kanal (1332–1732 MHz). Başlıktaki konum 05:31:58, +33:08:04 (FRB 121102).
- **Kurallar uygulandı:** seyreltme 3 (0.768 ms); kanal 672 → 56 (12'li ortalama), 800 → 50 (16'lı ortalama).
- **Ön ölçüm kümesi:** özgün adlara göre ilk ⌈0.25 × 31⌉ = 8 dosya; sınama kümesi kalan 23 dosya.

## Ön ölçüm sonucu ve dondurulan eşikler (asıl sınamadan ÖNCE; `data/lovell/sonuc/on_olcum.json`)

Yalnız ön ölçüm kümesi (8 dosya, 8 darbe; 0.133 saat ileri veri; 20 sıfır dünya = 2.67 saat).

| Ölçü | Değer |
|---|---|
| d1–d20'de S/N ≥ 6 aday | 569 |
| Saatte ≤ 1 yanlış alarm eşiği (en az 6) | **S/N 8.58** (eşik üstünde 2 dünya adayı / 2.67 saat) |
| Bu eşikte geri bulunan liste darbesi | 5 / 8 → r₀ = 0.625 (Wilson %95: 0.306–0.863) |

**Dondurulan ölçütler:**
- **L1:** sınama kümesinde r ≥ **0.306**. (Zayıf bir alt sınır: ön ölçüm yalnız 8 darbeye dayanıyor; bu önceden yazıldı.)
- **L2:** sınama kümesinin d21–d24 dünyalarında eşik üstü sayı, ön ölçümdeki 2 / 2.67 saatle süre oranına göre kesin binomda
  uyumlu (p ≥ 0.01).
- **L3, L4:** betimleyici (yukarıdaki tanımlarla).
- Eşik **S/N 8.58** hem ileri hem dünya taramalarında aynen kullanılır.

Dürüstlük notu: Ön ölçümün ilk dosyası 800 kanallıydı (50'ye indirildi); kümede iki kayıt düzeni de var. Bu, sonuç görülmeden
yazılmıştır.

---

## Ek 1 — Dağılma sınırlı kanal kuralı (12 Kasım 2026; asıl sınama SONUÇLARI GÖRÜLDÜKTEN sonra, bu ekin ön ölçümünden ÖNCE)

**Neden (dürüstlük notu):** İlk sınamada (L1 13 / 24) kaçan 8 darbenin 7'si, keşif taramasında listedeki zamanla 2–9 ms içinde
ve kimlik DM'inde, S/N 5.4–5.9 ile göründü. Hipotez: kural 5 (672 → 56 kanal, 6 MHz) kanal içi dağılmayı ~8 ms'ye çıkarıp kısa
darbeleri yayıyor. Bu ek, sonucu gördükten sonra yazılmıştır; ilk sınamanın sonucu (`data/lovell/sonuc/`) silinmez ve aynen
raporlanır.

**Yeni kural (fizikten, veriye bakmadan):** kanal birleştirme katı, kanal içi dağılma Δt = 2·K·DM·Δf / f³ arama aralığının en
kötü durumunda (DM 650, en alt frekans) seyreltilmiş örneklemin 2 katını (1.54 ms) geçmeyecek en büyük bölendir
(`gercek/lovell.dagilma_kanal_kati`). Lovell'de (0.5 MHz, 1332–1396 MHz alt kenar) bu **1**'dir: ortalama yok, 672 / 800 kanalın
hepsi kullanılır. Diğer her şey aynı (seyreltme 3, SVD prizma, arama, sıfır dünyalar, bölme: ilk 8 dosya ön ölçüm).

**Yöntem:** Aynı ön ölçüm tanımı (d1–d20, saatte ≤ 1 → eşik; r₀ ve Wilson) bu kuralla yeniden yapılır; türetilen eşikler
otomatik olarak bu belgeye yazılıp commit edilir ve asıl sınama ondan sonra çalışır (`gercek/lovell_deney.py ek1`).

**Ölçütler:**
- **E1 (ana hipotez):** sınama kümesinin 24 darbesinde, yeni kuralla eşik üstünde bulunanlar ilk sınamada bulunanlardan çok
  (McNemar tek yönlü, her iki taraf kendi ön ölçümlü eşiğiyle) — p < 0.05.
- **E2:** L1 ölçütü yeni kuralla: r ≥ Wilson alt (yeni r₀).
- **E3:** L2 ölçütü yeni kuralla (p ≥ 0.01).
- L3/L4 betimleyici, aynı tanımlarla.

### Ek 1 ön ölçüm sonucu ve dondurulan eşikler (asıl sınamadan ÖNCE; otomatik; `data/lovell/sonuc_ek1/on_olcum.json`)

| Ölçü | Değer |
|---|---|
| Kanal (ilk dosya) | 800 → 800 (kat 1) |
| d1–d20'de S/N ≥ 6 aday | 131 (2.67 saat) |
| Saatte ≤ 1 yanlış alarm eşiği | **S/N 8.58** (eşik üstü 2) |
| Geri bulunan | 6 / 8 → r₀ = 0.750 (Wilson %95: 0.409–0.929) |

Dondurulan: E2 r ≥ **0.409**; E1 ve E3 yukarıdaki tanımlarla; eşik S/N 8.58.
