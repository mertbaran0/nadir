# 15. Dal — Sıfır dünyalar: darbenin var olamadığı kontrol kopyaları (ön kayıt)

Tarih: 10 Kasım 2026 · Dal: `dal-15-sifir-dunyalar` · Onay: [onay].
Kaynak: beyin fırtınası 0 (elma: "bakış açısı") ve `docs/beyin-firtinalari.md` § Fable 5.2 yeniden değerlendirmesi.

Bu belge, hiçbir dünya taranmadan ve hiçbir sonuç görülmeden ÖNCE commit edildi.

## Fikir

Aynı gözlemden, dispers darbenin toplanamadığı ama gürültü ve parazitin aynen kaldığı kopyalar ("dünyalar") üretilir. Bu kopyalarda bulunan her aday tanım gereği yanlıştır.

**Dönüşüm.** Frekansı ≥ 1124.53 MHz olan 53 kanal, bitişik 5 bloğa bölünür (`numpy.array_split`). Her blok kendi içinde ters çevrilir ve bloklar yeni bir sırayla dizilir.
- Yalnız hiçbir bloğun eski yerinde kalmadığı sıralar kullanılır (44 sıra). Bunlar tohum 15 ile karıştırılır; dünya k, listedeki k. sıradır.
- Kanal maskesi veriyle birlikte taşınır. Frekans ekseni ve zaman değişmez.
- Sıra: normalleştir → (varsa zamanı ters çevir) → kanalları karıştır → (varsa darbe ekle) → SVD prizma → arama. Arama, kurallar ve sabitler taramadakiyle aynıdır.

**Dünyalar ve rolleri:**

| Ad | Tanım | Rol |
|---|---|---|
| d1–d8 | ileri zaman, dünya 1–8 | A: sınıflandırıcı eğitimi |
| d9–d20 | ileri zaman, dünya 9–20 | B: eşik ve yanlış alarm hızı |
| d21–d24 | ileri zaman, dünya 21–24 | C: hiç kullanılmamış denetim |
| td1–td3 | ters zaman + dünya 1–3 | karıştırmanın tek başına etkisini ölçmek |

**Parlak darbe maskesi.** Çok parlak gerçek darbelerin tek kanallık kırıntıları dünyalarda aday üretebilir. Bu yüzden ileri svd_prizma taramasında S/N ≥ 15 olan her adayın ±2 s çevresindeki dünya adayları sayılmaz ve bu süre gözlem süresinden düşülür. Kural katalog kullanmaz. Aynı maske ters kontrol sayımlarına da uygulanır.

## Bilinen bir incelik (bu dalın gerekçelerinden biri)

Önceki dallarda eşik, tutulan günün ters adaylarından "en çok 1 aday aşsın" diye seçiliyordu. Bu, eşiğin seçildiği örnekte ölçülen hızdır. Aynı eşiğin taze bir örnekte beklenen aşılma sayısı gün başına ~2'dir (sıra istatistiği), yani ~1.25/saat. Aşağıdaki H9 sınırı bunu hesaba katar.

## Sınamalar (önceden yazılı)

**S1 — Sızıntı.** Gerçek ileri veriye darbe eklenir, SONRA kanallar karıştırılır (dünya 1–8 sırayla).
- 200 ekleme: S/N {8, 15, 30, 60, 120} × 40; DM U(455, 645); genişlik ve bant önceki sınavlardaki dağılımdan; tohum 2028. Ekleme konumu parçanın 2.5–5.5 s'si.
- Aynı parça eklemesiz de aranır. "Sızıntı": ekleme anının ±2 s çevresinde, kurallara uyan en yüksek aday S/N'si eklemeyle ≥ 6 oluyor ve eklemesiz değerden en az 0.5 büyük.
- **Ölçüt:** S/N 8 ve 15 düzeylerinde sızıntı oranı ≤ %5 (80 eklemede ≤ 4). Daha yüksek düzeyler yalnız raporlanır (maske sınırının gerekçesi).

**S2a — Karıştırma tarafsız mı.** Ters zaman taraması ile td1–td3 karşılaştırılır (maskeli, iki gün toplam, kurallardan geçen adaylar).
- **Ölçüt 1:** S/N ≥ 6 aday sayısında (td ortalaması) / (ters) oranı [0.85, 1.18] içinde.
- **Ölçüt 2:** S/N ≥ 8 kuyruğunda ters sayısı, td toplamına göre koşullu binom (p = 1/4) ile çift yönlü p ≥ 0.01.
- S2a tutmazsa dünyalar bu haliyle geçerli kontrol sayılmaz; H7 ve H8 iddia edilmez, neden araştırılır.

**S2b — Zaman oku (yalnız raporlanır).** d1–d8 ile td1–td3'ün aday sayıları ve S/N kuyrukları.

**H9 — Kör nokta.** Önceki sınıflandırıcı (12. dal; ters veriyle eğitilmiş, eşiği ters adaylardan) ileri dünyalarda (d1–d24) nominalden fazla yanlış alarm verir.
- **Ölçüt:** ortalama hız ≥ 2.5/saat (taze örnek beklentisi olan ~1.25/saat'in iki katı).
- Denetim (yalnız raporlanır): aynı ölçüm td1–td3'te.

**Yeni sınıflandırıcı.** Özellikler, model seçimi ve sıcaklık ölçekleme 12. daldakiyle aynı. Sınanan gün Y, öbür gün X:
- Olumsuz: X gününün A dünyalarındaki adaylar (maske dışı).
- Olumlu: X gününün A dünyalarına eklenen darbelerden aramada aday olanlar. 2000 ekleme / gün; dağılım 12. daldakiyle aynı; ekleme tohumu 1515.
- Eşik: Y gününün B dünyalarında saatte ≤ 1 yanlış alarm.

**S3 — Kalibrasyon.** Y gününün C dünyalarında eşiği aşan aday sayısı, B'deki sayıyla sürelerine göre koşullu binom testinde çift yönlü p ≥ 0.01 (iki gün toplamı). Tutmazsa H8 iddia edilmez.

**H7 — Daha iyi eleme.** Aynı B dünyalarından seçilen eşikte (saatte ≤ 1), yeni sınıflandırıcı katalogdan önceki sınıflandırıcıdan daha çok darbe bulur.
- Test: 133 darbede eşleştirilmiş McNemar, tek yönlü, p < 0.05.
- Yalnız raporlanır: önceki sınıflandırıcının kendi ters eşiğindeki 93/133 sonucu.

**H7b (ikincil, önceden belirlenmiş).** Eğitime Y gününün A dünyaları da katılırsa (gözlemin kendi parazitinden öğrenme; katalog yine kullanılmaz) bulunan sayı raporlanır ve H7'deki yeni sınıflandırıcıyla McNemar ile karşılaştırılır.

**H8 — Tek tek adaylara yanlış alarm hızı.** Yeni sınıflandırıcının (H7 sürümü) kabul ettiği her katalog dışı aday için:
- FAR = (k + 1) / T_BC. Burada k, adayın gününün B ∪ C dünyalarında puanı ≥ adayın puanı olan aday sayısı; T_BC o dünyaların maskeli toplam süresi.
- q değeri: q = min over daha düşük sıralılar [ FAR × T_gözlem / n(FAR) ]; n, FAR'ı bu değerden küçük ya da eşit olan katalog dışı aday sayısı; T_gözlem iki günün toplam süresi.
- **Raporlanan:** q ≤ 0.05 olan adayların listesi ve sayısı. Bu adaylar "her biri en az bu kadar güçlü adaylar arasında beklenen yanlış oranı ≤ %5" anlamında tek tek desteklenmiş sayılır.

**S4 — q değerlerinin denetimi.** Her C dünyası sahte bir gözlem gibi ele alınır (iki gün, yalnız B'ye karşı FAR). Dört C dünyasında q ≤ 0.05 çıkan toplam aday sayısı ≤ 1 olmalı. Tutmazsa H8 iddia edilmez.

## Sınırlar (şimdiden bilinen)

- Gerçekten aşağı doğru süpüren parazit her kontrolde yok olur; dünyalar bunu ölçemez.
- Aynı parazit olayı her dünyada yeniden görünür. Dünyalar gürültü için bağımsız, parazit için değildir; hız kestiriminin belirsizliği dünya sayısıyla küçülmez.
- FAR çözünürlüğü T_BC ile sınırlıdır (gün başına ~25 saat).
- Yöntemin yazındaki yeri taranmadı; özgünlük iddiası bu deneyin konusu değildir.

## Dosyalar

- `gercek/dunya.py`: dönüşüm ve yön adları. `gercek/tarama.py`, `gercek/kesit.py`, `gercek/egitim_kumesi.py` yön adlarını kabul eder; "ileri" ve "ters" davranışı değişmez.
- `gercek/dunya_deney.py`: taramalar, S1, küme. `gercek/dunya_analiz.py`: S2–S4, H7–H9, rapor.
- Testler önce: `testler/gercek/test_dunya.py`, `test_dunya_analiz.py`.
- MATLAB: `matlab/dunya_dogrulama.m` (dönüşümün bağımsız yeniden hesabı; kullanıcı çalıştırır).
- Sonuçlar: `docs/sonuclar/sifir_dunyalar.md`.

## Kayıt: MATLAB çapraz doğrulaması (10 Kasım 2026, analiz sonuçlarından önce)

`matlab/dunya_dogrulama.m` kullanıcı tarafından çalıştırıldı: **GEÇTİ**. Dünya 1, 5, 12 ve 24 için MATLAB'ın bağımsız kurduğu dönüşüm Python'unkiyle birebir aynı (en büyük fark 0), maske aynı, hiçbir blok yerinde kalmıyor, sıfır DM toplamı değişmiyor. Blok boyları [11 11 11 10 10].

## Kayıt: S1 sonucu (10 Kasım 2026, taramalardan önce)

S/N 8: 0/40, S/N 15: 2/40 sızıntı (toplam 2 ≤ 4) → **S1 TUTTU**. Yalnız rapor: S/N 30: 12/40 (en yüksek 7.3), S/N 60: 32/40 (9.9), S/N 120: 38/40 (11.5).

---

# Ek 1 — S2a tutmadı: teşhis ve düzeltilmiş sınama (10 Kasım 2026)

Bu ek, ilk analiz sonuçları GÖRÜLDÜKTEN sonra, aşağıdaki yeni ölçümler (S1′, T1, S2a′) yapılmadan ÖNCE yazıldı ve commit edildi.

## Ne görüldü (özgün ön kayda göre)

- **S2a TUTMADI:** ters zaman kontrolünde S/N ≥ 6 aday 328, td1–td3 ortalaması 391.3, oran 1.19 (ölçüt 0.85–1.18). Kuyruk ölçütü tuttu (p = 0.20).
- S3 TUTTU, S4 TUTTU. H9 RED (ileri dünyalarda 1.00/saat; td dünyalarında 3.25/saat).
- H7 ve H8'in sayıları da görüldü (yeni 105, önceki 94; katalog dışı 45 aday, 31'i q ≤ 0.05). **Özgün ön kayıt gereği bunlar iddia edilmez.**

## Teşhis (hipotez; keşif niteliğinde ölçümle desteklendi)

td dünyaları geçerli bir "darbesiz" kontrol değil; **tasarım hatası bende**. Zamanı ters çevirmek darbenin süpürme yönünü tersine çevirir. Blok içinde kanal sırasını ters çevirmek onu bir kez daha çevirir. İkisi birlikte, her bloğun içinde darbeyi yeniden doğru yönde süpüren hale getirir; darbe blok blok kısmen toplanır.

Keşif ölçümü (maskesiz, S/N ≥ 6 adaylar): ileri taramada S/N ≥ 8 olan adayların ±2 s çevresi sürenin %3–4'ünü kaplıyor. Bu çevreye düşen aday oranı ters zamanda %5–7, ileri dünyalarda (d) %4–9, td dünyalarında %9–17. td'de S/N ≥ 8 adayların neredeyse tamamı (44 / 55) gerçek darbelerin yanında; ters zamanda 3 / 5.

Bu hata yalnız td denetimini etkiler. İleri dünyalarda (d) blok içi süpürme ters yöndedir; S1 bunu eklemelerle doğrudan ölçmüştü.

## Yeni ölçümler (önceden yazılı)

**Düzeltilmiş denetim dünyaları: tn1–tn3.** Ters zaman + blok sırası karıştırma, blok içi ters çevirme YOK (dünya 1–3'ün sıraları). Ters zamanda süpürme zaten ters olduğundan blok içi çevirme gerekmez ve yapılmamalıdır.

- **T1 — teşhisin sınanması.** S1'in ekleme listesi (tohum 2028) td biçiminde yeniden ölçülür: darbe ileri veriye eklenir, sonra zaman ters çevrilir ve kanallar blok içi ters çevirmeyle karıştırılır. **Öngörü:** S/N 15 düzeyinde sızıntı oranı ≥ %50 (40 eklemede ≥ 20). Tutmazsa teşhis yanlıştır; neden yeniden araştırılır ve hiçbir iddia yapılmaz.
- **S1′ — tn sızıntısı.** Aynı liste tn biçiminde. Ölçüt S1 ile aynı: S/N 8 ve 15'te toplam sızıntı ≤ 4 / 80.
- **S2a′ — karıştırma tarafsız mı (düzeltilmiş).** Ters zaman taraması ile tn1–tn3; ölçütler S2a ile aynen: S/N ≥ 6 oranı [0.85, 1.18], S/N ≥ 8 kuyruğunda koşullu binom p ≥ 0.01; aynı maske.

## Karar kuralı

- T1 öngörüsü tutar, S1′ ve S2a′ tutarsa: H7 ve H8 **"protokol sapmasıyla desteklendi"** olarak raporlanır. Sapma açıkça yazılır: özgün S2a tutmadı; düzeltilmiş denetim, H7/H8 sayıları görüldükten sonra tasarlandı.
- Biri tutmazsa: H7 ve H8 iddia edilmez.

Sınır: tn dünyaları blok sırası karıştırmanın etkisini sınar; blok içi ters çevirmenin etkisi ters zamanda sınanamaz (çünkü darbeyi geri getirir). Blok içi çevirme yalnız süpüren parazit için fark yaratır; bu zaten bilinen sınırlar arasında.
