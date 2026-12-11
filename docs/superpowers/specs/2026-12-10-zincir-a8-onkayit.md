# Ön kayıt — Zincir adım 2: A8 kaynak bağlama, DM önbilgisi zincirden (77. dal)

Tarih: 10 Aralık 2026 (gece). Sonuçlardan önce yazıldı ve commit edildi; sonradan değiştirilmez (yalnız tarihli düzeltme).

## Amaç

75a'da tanının kimlik testi kaynağın DM penceresini (540–600) **elle** aldı. Bu dal o bilgiyi zincirin kendisine ürettirir:

1. A0 profili, başlıktaki kaynak konumunu (src_raj, src_dej) ve adını "belgelenmiş" alan olarak verir.
2. A8 bu konumu bir kaynak tablosuna bağlar. Konum ölçütü: ayrım ≤ 6′, yani Lovell 1.4 GHz ana hüzmesinin yarı genişliği.
   Ad karşılaştırılmaz, yalnız rapora yazılır.
3. Bağlanan kaynağın DM penceresi, o kaynağın **başka bir teleskoptaki** darbe kataloğundan ve motorun kendi DM ölçüm
   hatasından, önceden yazılmış bir kuralla hesaplanır.
4. Bağlantı yoksa DM önbilgisi verilmez. Tanı kimliksiz çalışır (75b'deki kör davranış). Tahmin yapılmaz.

## Kaynaklar (köken kaydıyla)

**Kaynak tablosu.** Kodda sabit tablo, `cekirdek.katalog_bag.kaynak_tablodan`. Güven: belgelenmiş.

- FRB 121102 = FRB 20121102A.
- Konum RA 05ʰ31ᵐ58.70ˢ, Dec +33°08′52.5″ (Chatterjee ve ark. 2017, Nature 541, 58).
- DM değeri bu tabloda **yok**: DM katalogdan gelir.

**DM kataloğu.** Aggarwal ve ark. 2021, Arecibo 57644–57645 darbeleri; `data/gercek/katalog/all_bursts_bary.csv`, SHA-256
kayda geçer. Bu darbeler Lovell sınama darbelerinden bağımsızdır: başka teleskop, başka günler.

**Motorun DM ölçüm hatası.** 75b'nin eğitim eklemeleri: d25–d32 dünyaları, motor yolundan. Sınama darbeleri girmez.
Ölçü δ = |bulunan DM − eklenen DM| değerlerinin 97.5. yüzdeliği; yalnız bulunan eklemeler kullanılır.

**Pencere kuralı.** [P2.5(katalog DM) − δ, P97.5(katalog DM) + δ]. Hesap sonuçtan önce yapılmaz. Kural bu belgeyle sabittir.

## Değerlendirme

75a/75b'nin değerlendirme satırları yeniden kullanılır. Her adayın tanı testleri aynı kalır; yalnız kimlik testi yeni
pencereyle yeniden hesaplanır. Kol E_oto: kimlikli tanı, H1, S/N puanı. Kural 72. dalın eşit yanlış alarm kuralıdır
(`standart_72.yontem`).

## Kapılar

| Kapı | Ölçüt |
|---|---|
| B1 bağlama | 31 dosyanın 31'i FRB 121102'ye bağlanır (ayrım ≤ 6′) |
| B2 tuzak | src_dej'i +1° kaydırılmış bir Lovell kopyası hiçbir kaynağa bağlanmaz ve DM önbilgisi almaz |
| B3 kalibrasyon | E_oto denetim dünyalarında P ≥ 0.01 |
| B4 bulma | E_oto ≥ 23/24 |

Betimleyici olarak raporlanır:

- yeni pencere ile 540–600 karşılaştırması;
- kimlik testi değişen aday sayısı;
- δ değeri;
- konum ayrımları.

## Önceden yazılmış beklenti (kanıt değil)

- Katalog DM'lerinin %5–%95 aralığı yaklaşık 556–575. δ, motorun DM ızgarasına bağlı olarak birkaç ile 15 birim arası
  olabilir. Pencere 540–600'den dar çıkarsa bazı darbeler kaybolabilir. B4'ün tutmaması mümkündür.
- Bu dalın sorusu "bilinen kaynak izleme modunu insansız kurabiliyor muyuz?" sorusudur. Kör aramaya bir katkısı yoktur.

## Çapraz doğrulama

MATLAB şunları bağımsız olarak yeniden hesaplar: pencere (katalog DM'leri ve δ listesinden, aynı yüzdelik tanımıyla),
konum ayrımları, ve Python'un verdiği H1 kümesi üzerinde eşik, kalibrasyon P ve bulunan sayısı. Tanının Bayes hesabı
MATLAB'da tekrarlanmaz; o kısım 75a'da doğrulandı. Yüzdelik tanımı: numpy
varsayılanı (doğrusal ara değer), MATLAB'da elle yazılır.
