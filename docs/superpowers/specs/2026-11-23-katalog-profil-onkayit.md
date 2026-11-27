# 45. Dal — Katalog bağlama (köken kayıtlı) ve tür profili doğrulaması (bilim döngüsü, alt proje 5; ön kayıt)

Tarih: 23 Kasım 2026. **Hiçbir 45 sonucu görülmeden yazıldı.** Tasarım: `2026-11-19-bilim-dongusu-design.md` A.5–A.7
(aşamalar A8 ve A0). Bu alt proje çoğunlukla mühendisliktir; kapılar, yeni katmanın eski kodu birebir yeniden ürettiğini,
rastlantı eşleşmelerinin kalibre edildiğini ve üst veri çelişkilerinin yakalandığını sınar.

## Ölçülmüş boşluklar (tasarım girdisi)

1. Katalog eşleştirmesi alana dağılmış: RF'de `gercek.kiyas.eslestir` (|Δt| ≤ 0.05 s, bire bir), parçacıkta
   `moduller.parcacik.tumsek.eslestir` (|Δ ln m| ≤ 2σ). Ortak bir katman, köken kaydı (hangi katalog, hangi sürüm, hangi
   dosya özeti) ve rastlantı eşleşme oranı yok.
2. `cekirdek.zarf.FieldStatus` dört durum tanımlıyor (doğrulanmış / belgelenmiş / bilinmiyor / çelişkili), ama hiçbir modül
   "doğrulanmış" ya da "çelişkili" atamıyor: üst veri hiç veriyle sınanmıyor.

## Ne yapılacak

**A8 — `cekirdek/katalog_bag.py` (alana bağımsız):**
- `Kaynak`: ad, sürüm, adres, güven düzeyi, dosyanın SHA-256 özeti (dosya yalnız okunur). Kodda sabit tablolar (PDG) için
  özet, tablonun kanonik JSON'unun özetidir.
- `bagla(adaylar, katalog, kaynak, konum_k, nitelik_k)`: her kayıt `konum` (ör. zaman, ln kütle) ve `nitelik` (ör. DM)
  eksenleri ve eksen başına hatalar taşır. Konum uzaklığı d = en büyük eksen |Δ| / √(σa² + σk²); d ≤ konum_k olan çiftler
  en yakından başlayarak bire bir eşlenir. Eşlenen adayda her nitelik ekseni için z = |Δ| / √(σa² + σk²); hepsi ≤ nitelik_k
  ise **eşleşme**, değilse **uyuşmazlık** (hangi eksen olduğu yazılır). Eşlenmeyen aday **yeni**; eşlenmeyen katalog kaydı
  **kaçırılan** listesine yazılır. Hiçbir aday silinmez.
- `celiski(sonuclar)`: aynı aday iki katalogda birbiriyle bağdaşmayan niteliklerle eşleşirse **çelişkili**.
- `rastlanti(…, kaydirmalar)`: adayların konumları, tolerans üstü kaydırmalarla (dairesel) kaydırılır; kaydırma başına eşleşme
  sayısının ortalaması beklenen rastlantı eşleşmesidir (E0). Her bağlama sonucunda E0 / gözlenen eşleşme raporlanır.

**A0 — `cekirdek/tur_profili.py` + modül denetimleri:** Modül, alan başına bir denetim listesi verir (`alan_denetimleri`).
Çekirdek her belgelenmiş alanı denetler: denetim geçerse **doğrulanmış**, kalırsa **çelişkili** (gerekçesiyle), denetlenemezse
**belgelenmiş** kalır. Hiçbir alan tahmin edilmez. Denetimler:
- RF (.fil / sentetik): `nchans` = veri kanal sayısı; `tsamp > 0` ve veri süresi = nsamp·tsamp ile bildirilen süre (varsa)
  uyumlu; 8 bit veride değerler 0–255 tamsayı; frekans tablosu tekdüze ve `foff` işaretiyle uyumlu.
- Parçacık (CMS CSV): bildirilen `M` = (E, p)'den hesaplanan değişmez kütle (satırların ≥ %99'unda göreli fark ≤ 0.01);
  yükler ±1; E ≥ |p| (kütle² ≥ 0, yuvarlama payıyla).

Kaynaklar: Aggarwal ve ark. 2021 FRB 121102 kataloğu (`data/gercek/katalog/all_bursts_bary.csv`), PDG sabit tablosu
(`moduller.parcacik.tumsek.PDG`), CMS iki-müon CSV'si. Orijinal dosyalar değiştirilmez (K4 bunu sınar).

## Kapılar

- **K1 (RF regresyonu):** Arecibo'da `data/gercek/tarama/` altındaki her yöntemin her günün ileri adaylarında (birleştirilmiş,
  `kiyas.birlestir`) yeni `bagla` (konum = zaman, σ_aday = 0.025 s, σ_katalog = 0, konum_k = 2) ile `kiyas.eslestir`'in
  çiftleri birebir aynı: tüm (yöntem, gün) dosyalarında %100.
- **K2 (parçacık regresyonu):** CMS zıt yüklü tümsekleri (`moduller.parcacik` ön kayıtlı ayarlarıyla) için yeni `bagla`
  (konum = ln m, σ_aday = σ_ln, konum_k = 2) ile `tumsek.eslestir`'in PDG etiketleri birebir aynı: %100.
- **K3 (rastlantı kalibrasyonu, RF):** her (yöntem, gün) için 200 dairesel kaydırma (1–100 s, eşit aralıklı, ± iki yön) ile
  E0; tüm yöntemlerin havuzunda Σ E0 / Σ gözlenen eşleşme ≤ 0.05.
- **K4 (köken):** her bağlama sonucunun kaynak özeti, dosyanın bağımsız hesaplanan SHA-256'sına eşit; katalog ve veri
  dosyalarının özeti koşudan önce ve sonra aynı: %100.
- **T1 (gerçek veride doğrulama):** Arecibo .fil (iki gün) ve CMS CSV'de yukarıdaki denetimlerin hepsi "doğrulanmış" ya da
  denetlenemezse "belgelenmiş"; hiçbiri "çelişkili" değil. CMS `M` alanı "doğrulanmış".
- **T2 (çelişki yakalama):** 200 bozulmuş örnek (100 sentetik RF zarfı + 100 CMS alt örneği; her birinde tek bir alan
  bozulur: kanal sayısı, tsamp, süre, frekans tablosu sırası, M ölçeği ×1.05, yük 0, E < |p|; tohum 4500–4699) içinde
  bozulan alanın "çelişkili" bulunma oranı ≥ 0.95; aynı tohumlardan 200 bozulmamış örnekte herhangi bir alanın "çelişkili"
  çıkma oranı ≤ 0.05.
- **T3 (bilinmeyeni tahmin etmeme):** 50 desteklenmeyen girdi (rastgele 3B dizi, sütunları eksik CSV, boş dosya, bozuk
  .fil başlığı; tohum 4700–4749) için hiçbir modül tanıma eşiğini geçmez ve profil türü "bilinmiyor": %100.

Betimleyici: PDG için rastlantı oranı (ln m kaydırmaları); her bağlamada eşleşme / uyuşmazlık / yeni / kaçırılan sayıları.

## Sınırlar

Frekans sırasının (foff işareti) veriyle doğrulanması dağılmış bir darbe gerektirir; bu alt projede yapılmaz, alan
"belgelenmiş" kalır. MATLAB çapraz doğrulaması gerekmez: yeni algoritma yok, K1–K2 eski kodla birebir eşitliği sınar.

## Raporlama

Tutmayan kapılar olduğu gibi yazılır.

## Uygulama notu (23 Kasım 2026, hiçbir 45 kapı sonucu görülmeden)

1. `.fil` okuyucusu veriyi başlıktaki `nchans` ile biçimlendirir ve 8 bit varsayar; "kanal sayısı = veri kanal sayısı" ve
   "8 bit değer aralığı" denetimleri bu yüzden `.fil`'de bağımsız değildir. `.fil` için kanal sayısı **bayt akışının
   katlanmasıyla** denetlenir (`moduller.rf.denetim.kanal_periyodu`): ilk 4 MiB, n ± 8 penceresinde en güçlü katlama
   periyodu n ve n'deki yapı / n ± 1'deki yapı ≥ 10 ise doğrulanmış; en güçlü periyot başka ise çelişkili; pencerede yapı
   yoksa belgelenmiş kalır. `nbits` `.fil`'de belgelenmiş kalır. Süre, başlıkta `nsamples` varsa dosya boyutuyla denetlenir.
2. Büyük dosyalar (Arecibo 4.6 GB) belleğe alınmaz: profil, modülün `ust_veri` (yalnız başlık) yöntemini kullanır.
3. T1'e Lovell (`data/lovell/acik/lovell_000.fil`, 800 kanal) eklenir; T1'in eşiği değişmez.
4. RF modülünün tanıma adımı dosyanın tamamını sentetik okuyucuyla okuyordu; bu okuyucu standart SIGPROC alanı
   `rawdatafile`'ı tanımıyor. Tanıma artık yalnız başlığı tam SIGPROC alan tablosuyla okur (mühendislik düzeltmesi;
   tasarım aşamasında görüldü, kapı sonucu değil).
