# 7. Dal (yol haritası 6a) — İmza Tarayıcı (öğrenen puanlayıcı): Tasarım ve Plan

Tarih: 9 Kasım 2026 · Dal: `dal-7-imza-tarayici` (`main` = 6. dal sonu) · Onay: [onay]; bu tasarım o genel onayla uygulanıyor (sınıflandırma: mimari).

## Sorun

Bugünkü `RuleBasedScorer` + `RFImza.match` bileşenin **hangi ayrıştırıcıdan geldiğine** (provenance) bakıyor: "dar parazit
ayrıştırıcısı çıkardıysa dar parazittir". Bu kopya çekmektir: ayrıştırıcı yanlış şeyi çıkarırsa etiket de yanlış olur,
yeni/bilinmeyen bir şeyle karşılaşınca da sistem onu en yakın kutuya zorla sokar.

## Amaç

Bileşenin **yalnız kendi verisine** (kanal × zaman dizisi) bakarak imza olasılıkları ve BİLİNMİYOR üreten, kalibre edilmiş
(dediği %80 gerçekten %80 olan), eğitilmiş bir puanlayıcı. Çekirdek arayüzü (`Scorer.score`) değişmez.

## Kararlar

1. **PyTorch yok, numpy.** Akıllı Uygulama Denetimi riski + problem küçük (≈ 20 özellik, 6 sınıf). Lojistik regresyon ve
   tek gizli katmanlı MLP numpy ile yazılır; gerekirse ileride Colab/PyTorch aynı veri kümesiyle denenir.
2. **Özellikler = bakış açıları** (fikir notu G-stratejileri): her özellik grubu bileşene farklı bir yönden bakar —
   *zaman*, *frekans*, *dispersiyon*, *periyodiklik*, *sürüklenme*, *genlik*. Raporda grup çıkarma (ablation) ile hangi bakış
   açısının ne kadar katkı verdiği ölçülür.
3. **Eğitim verisi sentetik üreteçten, etiket kesin.** Üreteç her katmanın katkısını (Δ) ayrı tutuyor; tek bir tür
   açıkken katman Δ'sı o sınıfın saf örneğidir. Örnek = Δ + η·N(0,1), η ~ U(0, 0.5) (ayrıştırıcı çıktıları gürültülü
   tahmindir).
4. **Açık küme (BİLİNMİYOR):** eğitimde **hiç görülmeyen** K2 türleri (şebeke 50 Hz, radar, uydu) yalnız sınavda
   kullanılır. BİLİNMİYOR olasılığı, standartlaştırılmış özellik uzayında en yakın sınıf merkezine Mahalanobis uzaklığından
   gelir: `U = clip((d − q95)/(q99.9 − q95), 0, 1)` (q: dağılım içi doğrulama uzaklıklarının yüzdelikleri — **keyfi**,
   raporda AUROC eğrisiyle birlikte verilir). Son dağılım: `(1 − U)·softmax`, BİLİNMİYOR = U. Hiçbir aday silinmez.
5. **Kalibrasyon:** sıcaklık ölçekleme (doğrulama kümesinde NLL'yi en aza indiren T, altın oran araması) + ECE (10 kutu).
6. **Kıyas:** kural tabanlı puanlayıcı yalnız gerçek ayrıştırıcı çıktılarında anlamlıdır (provenance ister). Bu yüzden
   iki sınav kümesi: (a) saf katman örnekleri (dağılım içi + açık küme), (b) **boru hattı kümesi**: tek tür içeren
   vektörlerde RF ayrıştırıcılarının gerçekten çıkardığı bileşenler; etiket = vektördeki tür. (b)'de ikisi yan yana.

## Sınıflar

| İmza adı (RF_IMZALARI) | Üreteç kaynağı |
|---|---|
| arka_plan | kırmızı gürültü + kazanç katmanı Δ'ları |
| rfi_dar | K1 `dar` |
| rfi_genis | K1 `genis` |
| rfi_periyodik | K1 `periyodik` |
| frb_tek_darbe | darbe `frb` (DM 10–1000, W 1–40 ms) |
| pulsar | darbe `pulsar` (P 0.2–2 s) |
| *(açık küme, eğitimde yok)* | K2 `sebeke`, `radar`, `uydu` |

Ölçek `kucuk` (256 kanal, 1.024 ms), süre 8 s (hız için), tek hüzme.

## Dosyalar

- `cekirdek/ogrenme.py` — veri türünden bağımsız: `Standartlastirici`, `LojistikRegresyon`, `MLP`, `sicaklik_bul`,
  `ece`, `MahalanobisAcikKume`, `model_kaydet/model_yukle` (JSON).
- `cekirdek/puanlayici.py` — `OgrenenPuanlayici(ozellik_fn, model)`: `Scorer` arayüzü; sınıf adları imza adlarına eşlenir.
- `moduller/rf/ozellikler.py` — `ozellikler(x2d, geo) -> ndarray`, `OZELLIK_ADLARI`, `GRUPLAR`.
- `yapay_zeka/veri_kumesi.py` — etiketli örnek üretimi (kaldığı yerden devam eden CSV, `data/yapay_zeka/`).
- `yapay_zeka/egit.py` — eğitim, sıcaklık, açık küme eşikleri → `moduller/rf/model/imza_tarayici_v2.json` (KB'lık, git'te).
- `yapay_zeka/degerlendir.py` — metrikler, karışıklık matrisi, ECE, AUROC, ablation, kural kıyası → `docs/sonuclar/imza_tarayici.md`.
- `araclar/imza_matlab_icin.py` + `matlab/imza_dogrulama.m` — MATLAB çapraz doğrulaması (softmax + sıcaklık + Mahalanobis + ECE).

## Testler (önce yazılır)

- ogrenme: doğrusal ayrılabilir 3 sınıflı oyuncak veride doğruluk > %95; MLP XOR'u çözer; sıcaklık aşırı güvenli
  modelde T > 1 bulur; ECE mükemmel kalibre örnekte ≈ 0; Mahalanobis uzak noktaya U = 1, merkeze U = 0; kaydet/yükle
  aynı olasılıkları verir.
- puanlayici: `OgrenenPuanlayici` toplamı 1, BİLİNMİYOR anahtarı var, provenance değiştirilse sonuç değişmez.
- ozellikler: sonlu, sabit uzunluk; saf dar parazitte frekans doluluğu küçük, geniş parazitte zaman doluluğu küçük;
  dispers darbede dispersiyon üstünlüğü > 0, DM0 parazitte ≈ 0; periyodik dizide periyodiklik gücü yüksek.
- veri_kumesi: etiketler doğru, aynı tohum aynı özellik, kaldığı yerden devam.
- uçtan uca küçük: az örnekle eğitilen model dağılım içi doğrulukta rastgeleden belirgin iyi.

## Başarı ölçütleri (önceden yazılı)

- Dağılım içi makro-F1 ≥ 0.90 (saf örnekler).
- Sıcaklık sonrası ECE ≤ 0.05.
- Açık küme AUROC ≥ 0.85 (K2 türleri vs dağılım içi).
- Boru hattı kümesinde provenance'a bakmadan, kural tabanlıya yakın ya da daha iyi doğruluk; **ve** yanlış ayrıştırıcı
  çıktılarında (provenance yanıltıcı) daha iyi.
Tutmazsa sonuç olduğu gibi yazılır (eşik/özellik oynanarak "tutturulmaz").

## Sınırlar

- Yalnız sentetik; gerçek veride dağılım kayması beklenir (FRB 121102 verisiyle sınanacak).
- Açık küme eşikleri keyfi; tek bir "bilinmeyen" ailesi (K2) ile sınanıyor.
- Örtüşen bileşenler (tek hüzmede ayrıştırılamaz) kapsam dışı.
