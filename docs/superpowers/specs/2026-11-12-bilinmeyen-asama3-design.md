# 30. Dal Aşama 3 — iki kademeli temsil + duyarlılık eğrisi (ön kayıt TASLAĞI)

Tarih: 12 Kasım 2026 · Kullanıcı kararı: "ikisini birlikte" (A + B). Önceki: Aşama 2 ön ölçümü yetersiz
(`2026-11-12-bilinmeyen-asama2-design.md`; türden bağımsız ham pencerelerde PCA 2/160, otokodlayıcı 3/160, arama 81/160).
**Durum:** taslak; hiçbir Aşama 3 verisi üretilmedi. 57645 hiçbir Aşama 2/3 analizinde kullanılmadı.

## A — iki kademe

- **Kademe 1 (duyarlı, yönden bağımsız):** aynı anın DM–zaman görüntüsü, **DM −1000 … +1000** (64 satır; negatif DM ters süpürmeyi,
  sıfır civarı dağılmasız sinyalleri, pozitif DM gök kaynaklı darbeleri toplar), üç zaman ölçeğinde (0.1 / 0.5 / 2 s), 64 kutu;
  pencere içinde sağlam ölçek. Kanal toplama `gercek.kanit.kaydir_topla` (taramadaki tanım). Bir DM ya da kaynak varsaymaz,
  yalnız "enerji frekansta doğrusal olmayan ν⁻² eğrisi boyunca dizilebilir" der.
- **Kademe 2 (türden bağımsız):** Aşama 2'nin ham çok ölçekli pencereleri (aynen).
- Her kademe için normal model (PCA bu bilgisayarda; otokodlayıcı Colab'da; mimari Aşama 2 ile aynı) yalnız A dünyalarıyla;
  her kademenin p'si B dünyalarıyla ayrı kalibre; **birleşik p = min(1, 2 · min(p₁, p₂))** (Bonferroni).
- Pencere merkezi: döşemeli (tiled) taramayı taklit etmek için her kademe kendi doğal konumunda — ham kademe desenin enerji
  merkezinde, DM–zaman kademesi desenin hizalanmış enerjisinin tepe yaptığı zamanda (gürültüsüz desenden). Gerçek taramada
  pencereler %50 örtüşmeyle döşenir; bu yerleştirme ona denktir.

## B — duyarlılık eğrisi

- Eklemeler beş türde (trombon, dizi, ters, ton, bilinen) ve **dört parlaklıkta**: eşleşik süzgeç S/N 15, 30, 60, 120; tür ×
  düzey başına 40 (toplam 800 eklemeli + 800 eklemesiz pencere / gün); klasik arama bayrağı her eklemede.
- Rapor: her temsil (ham-PCA, ham-AE, DMT-PCA, DMT-AE, birleşik-PCA, birleşik-AE) ve klasik arama için tür × S/N yakalama oranı
  (zorunlu pencere; saf pencerelerin %1 çeyreği). Betimleyici; eşik yok.

## Ölçütler (asıl iddia; sayılar 57644 ön ölçümünden, 57645'ten ÖNCE dondurulur)

- N1 kalibrasyon (birleşik, C dünyaları; binom p ≥ 0.01).
- N3a bilinmeyen türler, **S/N 30'da**, birleşik (seçilecek model: ön ölçümde N3a oranı yüksek olan; eşitlikte AE) ≥ Wilson alt
  (ön ölçüm).
- N3b klasik aramanın kaçırdığını yakalama, **S/N 30'da**, McNemar tek yönlü p < 0.05.
- (S/N 30 seçimi: S/N 15'te varsayımsız temsil fizik sınırına takıldı; 30, Aşama 2 teşhisindeki yerel puan kuyruğunun (~3.5 σ)
  güvenle üstüne çıkan ilk düzeydir. Sonuç görülmeden seçildi.)
- "Bilinmeyeni yakalar" iddiası yalnız N3a ve N3b tutarsa, yalnız ölçülen parlaklık için yazılır.

---

## Ön ölçüm sonucu (57644; `data/gercek/pencere/analiz_a3_57644.json`) ve DONDURULAN eşikler — 57645'ten ÖNCE

Pencereler: 57644 11 331 + 1600 N3 (iki temsil). Otokodlayıcı Colab T4'te (kullanıcı çalıştırdı; tek hücrelik sürüm). Yalnız
57644 analiz edildi.

Duyarlılık eğrisi (birleşik; 40 ekleme / hücre; S/N 15 / 30 / 60 / 120):

| Tür | PCA | Otokodlayıcı | Klasik arama |
|---|---|---|---|
| trombon | 0/3/33/40 | 0/21/40/40 | 40/40/40/40 |
| dizi | 1/1/22/40 | 2/10/35/40 | 38/40/40/40 |
| ters | 0/0/40/40 | 0/25/40/40 | 0/0/4/32 |
| ton | 0/17/40/40 | 11/40/40/40 | 3/10/39/35 |
| bilinen | 0/0/34/40 | 1/8/40/40 | 40/40/40/40 |

S/N 30'da bilinmeyen dört tür: PCA 21/160, **otokodlayıcı 96/160** (Wilson %95: 0.523–0.673); yalnız AE 55, yalnız arama 49
(McNemar p = 0.31; ön ölçüm). N1: C'de eşik altı 1 (p = 0.25).

**Model seçimi (ön kayıt kuralı: ön ölçümde N3a oranı yüksek olan):** otokodlayıcı.

**Dondurulan (57645 için, otokodlayıcı birleşik):** N1 p ≥ 0.01; **N3a ≥ 0.523**; **N3b McNemar tek yönlü p < 0.05** (S/N 30).
Duyarlılık eğrisi ve S/N 60/120 sonuçları betimleyici.
