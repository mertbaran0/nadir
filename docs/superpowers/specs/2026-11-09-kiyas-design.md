# 4. Dal — Kıyas Altyapısı (Hombal düzeninde temizleme yöntemleri): Tasarım

Tarih: 9 Kasım 2026 · Dal: `dal-4-kiyas` (`dal-3-rf` üstüne) · Onay: [onay] (9 Kasım gece); tasarım ve plan bu genel onayla uygulanıyor, kullanıcı sabah inceleyecek.

## 1. Amaç

Aynı sentetik veride, **aynı 8 bit girdiyle**, parazit temizleme yöntemlerinin darbeleri ne kadar koruduğunu ve paraziti
ne kadar temizlediğini ölçmek; Hombal ve ark. (2026) bulgusunu (ZDMF düşük DM darbeleri yok ediyor) küçük ölçekte
yeniden üretmek ve korumalı yöntemimizi karşılaştırmak.

Bu dal **gösterge** üretir, makale kanıtı değil: ölçek `kucuk` (256 kanal), rakipler bizim yeniden uygulamamız
(resmî kodlar Linux/derleme gerektiriyor). Rapor bunu açıkça yazar.

## 2. Yöntemler (hepsi `(kanal, örnek)` float dizisi → temizlenmiş dizi)

| Ad | Tanım |
|---|---|
| `ham` | Hiçbir şey yapma |
| `zdmf` | Men ve ark. 2019: her örnekte her kanaldan `w_c·z(t)` çıkar; z = kanal ortalaması, w_c en küçük kareler |
| `iqrm` | Morello ve ark. 2022'nin yeniden uygulaması (parametreler literatür ajanının raporundan); işaretlenen kanal-blokları Hombal'deki gibi Gauss gürültüsüyle değiştirilir |
| `iqrm_zdmf` | Önce `iqrm`, sonra `zdmf` (Hombal'in en iyi bulduğu birleşim) |
| `rf_korumali` | Bizim: `DarParazit` → `ArkaPlan` → `GenisParazitKorumali`, her biri uygulanabilirse bileşeni çıkarır (atılmaz, kayıtlı) |

## 3. Ölçütler (darbe başına, sonra vektör başına)

- `snr_ref`: aynı tohumla parazitsiz üretilmiş verinin 8 bit kopyasında, bilinen konum ve DM'de S/N (`darbe_snr`).
- `snr_yontem`: parazitli verinin 8 bit kopyasına yöntem uygulandıktan sonra aynı ölçüm.
- **Tespit (Fp, Hombal'e benzer):** `snr_yontem ≥ 7` olan darbelerin oranı.
- **Doğru geri kazanım:** `0.8 ≤ snr_yontem / snr_ref ≤ 1.25` olan darbelerin oranı (oran > 1.25 → parazitle
  şişmiş / ayrıştırılamamış; < 0.8 → darbe yenmiş).
- **Kalan parazit:** temizlenmiş verinin DM 0 serisinde (yerel taban çıkarılmış) `> 5σ` örnek sayısı.
- Süre (yöntem başına saniye).

## 4. Koşu

- Izgara: `ayarlar/hombal2026.json` (`kucuk`), istenirse alt küme (DM × W × S/N × parazit seçeneği filtreleri).
- Her vektör: üret → 8 bit'e nicemle (aynı girdi) → 5 yöntem → ölçütler → CSV satırı (darbe başına).
  Parazitsiz referans aynı tohumla `k1=()` üretilir.
- Paralel: `ProcessPoolExecutor` (varsayılan 6 işçi); **sürdürülebilir** (CSV'de olan kimlikler atlanır).
- Çıktı: `data/kiyas/<deney>/sonuclar.csv` (git dışı), özet rapor `docs/sonuclar/<tarih>-kiyas-<deney>.md` (git'te).

## 5. Rapor

Yöntem × DM tablosu (Fp ve doğru geri kazanım), W'ye göre ayrık; kalan parazit; SVG grafik (bağımlılıksız, elle).
Sınırlar bölümü: ölçek, yeniden uygulama, 21 parazit seçeneğinin birebir olmaması, tek ölçüm noktası.

## 6. Testler

- `zdmf`: tüm kanallarda aynı geniş bant olayı tamamen kaldırır; kanal ortalaması 0 olur.
- `iqrm`: yüksek ACF1'li kanalları işaretler; temiz veride işaretleme oranı < %2.
- `rf_korumali`: korunum (çıkarılan bileşenler + kalıntı = girdi, 1e-10).
- Ölçütler: bilinen bir durumda Fp ve geri kazanım elle hesaplanan değere eşit.
- Koşu: 2 vektörlük ızgara → CSV satır sayısı = 2 × 6 darbe × 5 yöntem; ikinci çağrı hiçbir şeyi yeniden koşmaz.
