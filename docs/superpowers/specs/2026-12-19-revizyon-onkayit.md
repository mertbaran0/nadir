# Ön kayıt — revizyonun ortak protokolü (H1-H4)

Tarih: 19 Aralık 2026. Revizyon deneylerinin hiçbiri çalıştırılmadan ve aşağıdaki dış verinin hiçbiri indirilmeden yazıldı.
Yalnız Zenodo kayıt açıklamaları, dosya listeleri ve SIGPROC başlıkları görüldü. P2-P5 ayrıntı ön kayıtları bu belgeye uyar.

## 1. Veri rolleri

| Rol | Veri | Durum |
|---|---|---|
| Geliştirme | Lovell FRB 20121102A (31 dosya), Arecibo (2 gün), Green Bank C bandı (2 tarama) | hepsi daha önce görüldü; hiçbir sonucu kör ya da dış test sayılmaz |
| İç doğrulama, RFI kıyası | Zenodo 5256885: B0611+22, B0919+06, B0531+21 (Lovell, 30'ar dk) | görülmedi |
| Dış test A | Zenodo 5256885: RRAT J1819-1458 (Lovell, 29.5 dk, MJD 57959) | görülmedi; aynı teleskop, başka kaynak ve oturum |
| Dış test B | Zenodo 14646142: MeerTRAP'in 26 Galaktik geçici kaynağı (8.4 GB) | görülmedi; başka teleskop, başka kaynaklar |
| Fiziksel null ve enjeksiyon | Zenodo 24848476: GREENBURST'ün üç "parlak darbe yok" dosyası (25.8 GB) | görülmedi; başka teleskop |

Açık ve sürekli kayıtlı ikinci bir FRB kaynağı bulamadık. Bu yüzden dış test iddiası "dispersiyonlu tek darbeler" içindir;
FRB iddiası tek kaynakla (FRB 20121102A) sınırlı kalır. Sonradan FRB verisi bulunursa yeni ön kayıt yazılır.
MeerTRAP dosyaları tetiklenmiş kısa kesitlerdir: kesit içi recall ölçülür, saatlik gök taraması başarısı diye sunulmaz.

## 2. Bölme kuralı

- Eşik, kalibrasyon ve son test ayrı zaman bloklarından ve ayrı dünya kümelerinden gelir. Aynı 60 s blok ya da aynı dünya iki
  rolde yer almaz. Yöntem ayarı geliştirme verisinde, son test yalnız dış veride yapılır.
- Dünya sayısı bağımsız örnek sayısı değildir. Güven aralıkları blok ve (en az 3 oturum varsa) oturum bootstrap'iyle verilir.
- 5 bloklu ailenin 44 dünyasının hepsi Lovell'de kullanıldı. Yeni dünya gerekirse blok sayısı artırılır (6, 7, 8) ve bu ailenin
  geçerliliği önce P2'de sınanır.

## 3. FAR toleransı ve güç (gercek/guc_far.py, docs/revizyon/guc_far.json)

- Kabul edilen oran: kontrol FAR / nominal FAR 0.5-2 arasında. Gerekçe: 2 kat fazlalık izleyici inceleme yükünü iki katına
  çıkarır, ama bir adayın sırasını değiştirmez; 2 katın üstü operasyonel olarak kabul edilmez.
- Karar üçlüdür. uyumlu: %95 aralık bütünüyle 0.5-2 içinde. uyumsuz: aralık 1'i içermez ve tolerans içinde kalmaz. belirsiz:
  kalanlar. "Belirsiz" makalede geçti diye yazılmaz.
- Bağımsız olaylarda "uyumlu" için %80'in üstünde güç 60 dünya-saatinde sağlanır (0.90); olay başına 2 adayda 100, 3 adayda
  150 saat gerekir. Önceki 2-4 saatlik kontroller bu kararı veremezdi.
- Gerçek veride 1/saat düzeyi birkaç saatle sınanamaz. Fiziksel null karşılaştırmasının birincil noktası bu yüzden nominal
  60/saattir (0.5 saatte 30 beklenen olay); 1/saat değeri aralık olarak, güçsüz olduğu belirtilerek verilir.
- GREENBURST'ün gerçek maruziyeti 0.44 saattir (60/saatte 26.7 beklenen olay; dünya tarafı 600 olay). Gerçek oran 1 iken
  "uyumlu" deme gücü olay başına 1, 2, 3 adayda sırasıyla 0.82, 0.32, 0.01; 3 kat fazlalığı görme gücü 1.0, 1.0, 0.98.
  Kümelenme bu yüzden önce ölçülür; adaylar 0.5 s içinde tek olay sayılır.

## 4. Birincil hipotezler

| | Hipotez | Birincil ölçüt | Destekler | Desteklemez |
|---|---|---|---|---|
| H1 | Sıfır dünya FAR'ı bağımsız fiziksel kontrolle uyumludur | GREENBURST ileri veri adayları / dünya adayları, nominal 60/saat, S/N kuralı | uyumlu | uyumsuz; belirsiz ise "gösterilemedi" |
| H2 | Low-rank temizleme eşit FAR'da recall'ı artırır | GREENBURST'e eklenen 800 darbe; low-rank ile en iyi tek RFI yöntemi (Zero-DM, IQRM, SKF, SumThreshold) | eşli McNemar, Holm sonrası P < 0.05 ve fark > 0 | aksi |
| H3 | Triage, küresel eşikten çok darbe bulur | Aynı 800 darbe, aynı toplam bütçe | aynı | aksi |
| H4 | Kilitli zincir başka kaynak ve teleskopta çalışır | MeerTRAP: en az bir kesitinde darbesi bulunan kaynak oranı | Wilson %95 alt sınırı > 0.5 | aksi |

- Dört hipotez Holm ile düzeltilir (aile hatası 0.05); H1 ve H4 aralık kararıdır, aralıkları ayrıca verilir. İkincil testler
  Benjamini-Hochberg (FDR 0.05) ile düzeltilir ve ikincil diye yazılır.
- H2/H3 gücü (alfa 0.0125): 800 darbede, yalnız yeni yöntemin %5, yalnız eskinin %1 bulduğu durumda 0.99; 400 darbede 0.85.
  24 gerçek patlamayla %20'ye %2 farkta bile güç 0.13'tür; Lovell patlamaları bu yüzden betimleyicidir.
- H2'nin karşı yöntemi "en iyi"si iç doğrulama verisinde seçilir, GREENBURST'te değil.
- J1819-1458 ikincil dış testtir: olay sayısı önceden bilinmez; dönme evresi bağımsız doğruluk ölçütüdür.

## 5. Enjeksiyon dağılımı (P3, P4)

S/N 5-30, genişlik 0.5-30 ms ve bant genişliği 60 MHz-tam bant log-düzgün; merkez frekans bant içinde düzgün; DM 100-1500
pc cm^-3 düzgün. Dört biçim eşit sayıda: tek Gauss, saçılma kuyruklu, iki bileşenli, aşağı kayan çoklu bileşen. Tohum 1901.
Bütün yöntemler aynı darbeleri görür; darbe, temizlemeden ve 8 bite yazmadan önce ham veriye eklenir.
800 darbe tek geçişte değil 10 geçişte eklenir (geçiş başına 80; darbeler arası en az 5 s), birbirini maskelemesin diye.

## 6. Ortak ayarlar ve dışlama

- Eşleştirme: zaman ±(50 ms + kutu genişliğinin yarısı); DM farkı raporlanır, eşleştirme ölçütü değildir.
- DM aralığı kaynak bilgisi verilmeden 20-2000 pc cm^-3. DM < 100 olan kaynaklarda kanal dünyasının sinyali bozma gücü zayıf
  beklenir; P2'de sızıntı sınırını aşarsa sertifika "geçersiz" olur ve FAR verilmez. B0919+06 (27) ve Crab (57) bu yüzden yalnız
  recall ve RFI kıyasına girer.
- Parlak maske ±2 s. Maske maruziyetin yarısından çoğunu silerse o dosyadan FAR verilmez.
- Dosya yalnız okunamıyorsa ya da süresi 10 s'den kısaysa dışlanır; her dışlama yazılır.

## 7. Kör test sırası (P5)

1. Zaman dönüşüm betiği (UTC, topo/bary, gün kesri, referans frekansı) bilinen bir Lovell patlamasıyla doğrulanır.
2. Kod, ağırlık, eşik kuralı ve toleranslar dondurulur; commit ve SHA-256 yazılır, herkese açık gönderilir.
3. Dış veri ancak ondan sonra işlenir. Aday listesi özetlenip commit edilir; etiketler (tetik zamanları, DM) en son açılır.
4. Hata bulunursa asıl karar değişmez; düzeltme post hoc diye ayrı yazılır. Yeni deneme yeni ön kayıt, tohum ve veri ister.

## 8. Run manifest (her koşu)

Commit, çalışma ağacı temiz mi, veri ve ağırlık SHA-256, tohum, Python/NumPy/SciPy/PyTorch/CUDA sürümleri, işletim sistemi, GPU,
aşama başına süre, en yüksek RAM ve GPU belleği. Başarısız ve belirsiz sonuçlar silinmez.
