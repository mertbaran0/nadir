# 47a. Dal — Çok dönemli değişim: "vardı, şimdi yok" (bilim döngüsü, alt proje 7, birinci parça; ön kayıt)

Tarih: 24 Kasım 2026. **Hiçbir 47a sonucu görülmeden yazıldı; gerçek Lovell verisinden hiçbir özellik henüz hesaplanmadı.**
Tasarım: `docs/superpowers/specs/2026-11-19-bilim-dongusu-design.md`, A.7 satır 7. Yeni modüller (Breakthrough Listen, ışık
eğrisi) indirme izni isteyen ayrı parçalardır (47b, 47c); burada yoktur.

## Soru

Motor, aynı aletin farklı dönemlerdeki gözlemlerinde bir nesnenin (kanal bandı, kütle aralığı …) **varlığının değiştiğini**
yanlış alarm denetimi altında saptayıp değişimin biçimini (kayboldu / belirdi / seviye değişti / geçici / sürüklendi /
bilinmiyor) ve zamanını söyleyebilir mi? Dönemler arası doğal saçılma değişim sayılmadan.

## Yöntem (alana bağımsız çekirdek: `cekirdek/zaman_degisim.py`)

- **Girdi:** nesne başına dönem serisi y_e ve standart hata se_e (e = 1..E, dönem sırasıyla). Modül üretir.
- **Dönemler arası saçılma:** τ² DerSimonian–Laird ile; ağırlık w_e = 1/(se_e² + τ²). Böylece doğal saçılma değişim sayılmaz.
- **İstatistik:** her bölme c için (iki yanda ≥ 3 dönem) z_c = (m₁ − m₂)/√(v₁ + v₂), m ağırlıklı ortalama, v = 1/Σw.
  S = max_c z_c².
- **Sıfır:** dönem sırasının permütasyonu (değişim yoksa dönemler değiştirilebilir), 999 permütasyon, nesne başına
  p = (1 + #{S* ≥ S})/1000; τ² her permütasyonda yeniden kestirilmez (sıraya bağlı değil).
- **Çoklu sınama:** tüm nesne × ölçü sınamalarında BH, q = 0.10.
- **Biçim (yalnız reddedilenler):** ağırlıklı uydurma, BIC ile yarış: basamak (1 değişim), tümsek (2 değişim, ortada ≥ 2
  dönem), doğrusal sürüklenme. Basamakta varlık ölçüsü için (doluluk): önce ≥ P0 ve sonra < P0 → **kaybolan**; tersi →
  **beliren**; aksi → **seviye**. Tümsek → **geçici**; doğrusal → **sürüklenme**. **Bilinmiyor** her zaman yarışır: en iyi
  modelin ağırlıklı artık χ² p'si < 0.01 ya da en iyi iki modelin BIC farkı < 2 ise sınıf "bilinmiyor". P0 = 0.01.
- **Korunum:** y = uydurma + kalıntı (her nesne, her model).

## RF modülü (`moduller/rf/donem.py`)

- Nesne = 16 kanallık alt bant (Lovell: 800 kanal → 50 alt bant). Dosya 16 zaman parçasına bölünür; parça başına iki ölçü:
  **doluluk** = 64 örnek ortalamalı zaman kutularında alt bandın kendi medyan/MAD'ine göre |z| > 5 olanların oranı;
  **seviye** = alt bant medyan gücünün log₁₀'u eksi tüm alt bantların medyanının log₁₀'u. Dosya değeri parçaların
  ortalaması, se = parça std / √16. Aynı MJD'nin dosyaları ters varyansla birleşir → dönem.
- Veri: Lovell R1, 31 dosya, 20 MJD (`data/lovell/acik/`, `eslesme.json`); özgün dosyalar değişmez.

## Sentetik üreteç (özellik düzeyi)

E = 20 dönem; dönem başına dosya sayısı Lovell'deki MJD dosya sayıları (gerçek desen, değerler değil). Kampanya = 100 nesne
(50 "doluluk", 50 "seviye"). Nesne başına: s ~ U(0.05, 0.15) (dosya içi se = s/√n_dosya), τ ~ U(0, 0.10). Doluluk
nesnelerinin %60'ı temiz (μ = 0, değerler 0'da kırpılır), %40'ı μ ~ U(0.05, 0.30). Seviye nesneleri μ ~ N(0, 1).
Enjekte edilen değişim büyüklüğü Δ = 3·√(τ² + s²/n̄) (n̄ ortalama dosya sayısı), değişim dönemi U{3..17}.
Türler: kaybolan (μ → 0), beliren (0 → μ = Δ', Δ' ≥ max(Δ, 0.05)), seviye (μ → μ ± Δ), geçici (2..6 dönemlik ± Δ tümseği),
sürüklenme (uçlar arası toplam ± 2Δ doğrusal).

## Kapılar

- **Z1 (genel sıfır):** 200 değişimsiz kampanya (rng 51000 + b); herhangi bir red oranı ≤ 0.13 (ad değeri q = 0.10;
  200 kampanyada ≈ 1.5 standart hata payı).
- **Z2 (FDR):** 200 karışık kampanya (rng 51300 + b): 100 nesnenin 10'unda değişim (her türden 2); yanlış bulgu oranı
  (yanlış red / red, red yoksa 0) ortalaması ≤ 0.12.
- **Z3 (güç):** Z2'nin basamak türlerinde (kaybolan, beliren, seviye) saptama ≥ 0.80; saptananlarda değişim dönemi ± 1
  doğru ≥ 0.80.
- **Z4 (biçim):** Z2'de saptanan enjeksiyonlarda doğru sınıf ≥ 0.80 ("bilinmiyor" yanlış sayılır).
- **Z5 (gerçek veride geri kazanım):** gerçek Lovell dönem serilerine 100 enjeksiyon (rng 52000 + i): rastgele bir temiz
  doluluk alt bandına (tüm dönemlerde < P0) **beliren** (Δ = max(3·σ̂, 0.05), σ̂ o bandın dönem saçılması) ve rastgele bir
  seviye alt bandına **seviye** basamağı (Δ = 3·√(τ̂² + se̅²)); BH bu enjekte nesne dahil tüm gerçek sınamalar üzerinde.
  Saptama ≥ 0.80 ve doğru sınıf ≥ 0.80 (her tür ayrı).
- **Z6 (korunum):** ≤ 1e-9.
- **Betimleyici:** gerçek Lovell'de reddedilen alt bantlar, sınıfları ve zamanları; FRB 121102 listesindeki darbelerin
  dönem başına sayısı (yalnız tablo). Sentetik rastgele yürüyüş nesnelerinde (sınama dışı tür) "bilinmiyor" oranı.

## Çapraz doğrulama

İstatistik S, τ² (DL) ve permütasyon p'si MATLAB'da bağımsız yazılır (`matlab/zaman_degisim_capraz.m`); aynı girdide
S ve τ² farkı ≤ 1e-9, aynı permütasyon dizisiyle p eşit.

## Sınırlar

Dönemler eşit aralıklı değil; istatistik yalnız sırayı kullanır. Alet ayarındaki değişim (ör. bant geçiren yenilenmesi)
gökyüzü değişiminden ayrılmaz: sınıf "değişim" der, nedenini söylemez. Gerçek veride doğru cevap bilinmez; Z5 yalnız
enjeksiyonla ölçer.

## Raporlama

Tutmayan kapılar olduğu gibi yazılır.

## Uygulama notu (24 Kasım 2026, hiçbir 47a sonucu görülmeden)

- **Varlık kuralı:** "var" = basamak seviyesi ≥ max(P0, 2·√v) (v = o yanın ağırlıklı ortalama varyansı); "yok" = altında.
  Neden: sentetik doluluk gürültüsü 0'da kırpıldığı için yok seviyesinin ortalaması ≈ 0.4σ'dır ve sabit P0 = 0.01'i aşar;
  sabit eşik kaybolanları "seviye" sayardı. Yeni kural "sıfırdan istatistiksel olarak ayrılamaz"ı kullanır.
- **Biçim yarışında "sabit"** model de yarışır; reddedilmiş bir seride sabit kazanırsa sınıf "bilinmiyor".
- **Permütasyon tohumları** (ön kayıtta yoktu): Z1 61000 + b, Z2 61300 + b, yürüyüş 61700 + i, gerçek sınamalar
  53000 + j, Z5 enjekte seri 54000 + i. Sıfır se'ler 1e-6 tabanına çekilir.
- **Ortak frekans aralığı (24 Kasım, özellik hesabı başlık okumasında durdu; hiçbir özellik ya da kapı görülmeden):**
  Lovell dosyalarının ilk 5'i (MJD 57473–57636) 800 kanal, sonraki 26'sı 672 kanal; fch1 = 1732 MHz ve foff = −0.5 MHz
  hepsinde aynı. Alt banttaki 128 kanal (1332–1396 MHz) sonraki dönemlerde **yok**: bu, başlıkta görülen bir alet
  değişimidir ("vardı, şimdi yok"un alet düzeyindeki örneği; betimleyici olarak raporlanır, kapı değil). Sınamalar ortak
  ilk 672 kanalda yapılır → 42 alt bant (84 sınama).
