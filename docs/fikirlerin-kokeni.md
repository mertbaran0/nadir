# Fikirlerin kökeni

Bu belge, motorun yöntemlerinin nereden çıktığını anlatır. Fikirlerin çoğu bir benzetmeyle başladı: bir elma, bir prizma,
bir dedektif, bir acil servis, bağışıklık sistemi. Sonra her benzetmenin teknik karşılığı kuruldu, ön kayıtlı bir deneyle
sınandı, ölçülen sonuç yazıldı. İşe yarayanlar motora girdi; yaramayanlar da burada, neden yaramadıklarıyla birlikte duruyor.

İngilizce sürüm: `docs/ORIGIN_OF_IDEAS.md`. Her yöntemin ayrıntılı sonucu `docs/sonuclar/`, ön kayıtları
`docs/superpowers/specs/` altındadır.

**Yazarlık ve araçlar.** Proje, fikirleri ve benzetmeleri, tasarımı ve araştırma kararları Mert Baran Aslan'ındır.
Claude (Anthropic) literatür taraması, yazarın yönlendirmesiyle kod yazma ve hata ayıklama ve belgelerin hazırlanmasına
yardım için kullanıldı. Önemli algoritmalar yazarın koştuğu ayrı MATLAB yazımlarıyla çapraz doğrulandı ve her sonuç önceden yazılmış bir kapıya
göre değerlendirildi.

---

## 1. Elma: bakış açısını değiştirmek

> "Önümde bilgisayar var, onun arkasında elma var. Buradan bakınca göremiyorum, ama yarım metre sağdan baksam görebilirim.
> … Tek birine bağlı kalmadan birçok örneğin orta noktasında buluşturacak."

**Uyarlama.** Aynı olaya birbirinden bağımsız birçok açıdan bakılır ve kanıtlar ortada buluşturulur. Sonra fikrin ikinci
yarısı eklendi: yalnız "elmayı görmenin yolları"nı değil, **"elmanın kesinlikle olmadığı ama odanın aynı kaldığı"**
bakışları da üretmek. Bu ikinci yarı, motorun omurgası olan sıfır dünyalara dönüştü (bkz. 9).

**Kodda.** İmza tarayıcı (6 bakış açısı, 16 özellik; `moduller/rf/imzalar.py`, `moduller/rf/ozellikler.py`). Ters zaman denetimi. Ekleme ve geri bulma
sınavları; bunlar elmaya "radyoaktif işaret" koymanın karşılığıdır: bilinen bir darbe gömülür, izi aranır.

## 2. Prizma: ortak zemini bileşenlerine ayırmak

> "Beyaz ışık önüne bir prizma koyarız, içinde barındırdığı tüm renklere bölünür."

**Sorun.** Gerçek radyo verisinde bütün kanallar birlikte dalgalanıyordu. Sıfır-DM süzgeci bunu temizliyor ama düşük DM'li
darbelere zarar veriyordu.

**Uyarlama.** Beyaz ışığın renklere ayrılması gibi, kanal × zaman matrisi tekil değer ayrışımıyla (SVD) bağımsız kiplere
ayrılır. Hangi kiplerin "zemin" olduğuna gürültünün kendi kuramsal sınırı (Marchenko–Pastur) karar verir. Sınırın üstündeki
kipler çıkarılır, darbe kalıntıda kalır. Her renk ayrı bir dalga boyunda olduğu hâlde prizmadan temiz ayrılır; burada da her
zemin kipi kendi zaman deseniyle ayrılıyor.

**Sonuç.** Yanlış alarm tabanı yaklaşık üç kat düştü. Eşit yanlış alarmda 400 eklemenin 296'sı bulundu, sıfır-DM süzgeci
51'ini buldu. MATLAB doğrulaması geçti. **Kodda:** `moduller/rf/zemin.py`, `docs/sonuclar/svd_prizma.md`.

**Aynı beyin fırtınasında denenen öbür fikirler** (hepsi aynı veride, aynı ölçütle):

| Fikir (senin sözün) | Teknik karşılık | Sonuç |
|---|---|---|
| "Antikorlar" | Medyan zemin | Darbeyi korudu, yanlış alarmı silmedi |
| "Zeminle birlikte dalgalan" | Komşu kanal farkı | Darbeyi de sildi |
| "Ben bir avcı olsam, hepsinden hızlı olurum" | Kısa pencereli kayan medyan | Ham veriden farksız |
| "Yavrunun geçeceği, annenin geçemeyeceği filtre" | Morfolojik top-hat (kalbur) | Darbeyi korudu, yanlışları silmedi |
| "Bildiğim bir virüs inşa etsem, istemediklerime yapışsa" | Maskele ve etiketle | Ham veriden farksız |
| "Röntgenini çeksek her şey ortaya çıkar" | DM–zaman görüntüsü | Sonradan sinir ağının ikinci girdisi oldu (bkz. 5) |

## 3. Dedektif: tek bir adaya "gerçek" demek

> "Kusursuz suçlu yoktur, her zaman bir ipucu bırakır. … Önce başka tanık ararız, ama bağımsız kişiler olmalı, yoksa
> adamlar birlik olup bizi yalancı çıkarabilir."

**Uyarlama.** Her aday için bir dava dosyası açılır ve her benzetme bir kanıta dönüşür:
- **Kesilmemiş kamera kaydı:** ham veride S/N.
- **Eşkâl:** bant genişliği, darbe genişliği.
- **Mazeret:** tek kanal payı, DM 0 oranı.
- **Parmak izi:** ν⁻² yasası.
- **Ses teşhisi:** resim benzerliği.

**Sonuç.** Kanıtların ayırt etme gücü ölçüldü (AUC 0.50–0.95). Ön kayıtlı birleşik ölçüt iki sürümde de ters yönlerden kıl
payı kaçtı. "Bağımsız tanık" uyarısı ise kalıcı bir ilke oldu: aynı kaydı izleyen ikinci bir yazılım bağımsız tanık değildir,
aynı gürültüyü o da görür. **Kodda:** `gercek/kanit.py`, `gercek/dava.py`.

## 4. Acil servis (triyaj): yönetici

> "Triyaja hasta geldiğinde ateşi, tansiyonu ölçülür, sonra şikâyeti dinlenir; duruma göre yeşil, sarı ya da kırmızı alana
> yönlendirilir. Sonra doktorlar söylenen belirtileri kendileri test eder."

**Uyarlama.** Her veri parçası için ucuz "ateş-tansiyon" ölçüleri alınır (ortak zemin düzeyi, çıkarılan kip sayısı, sıfır
DM'de dürtüsellik), parça bir risk sınıfına konur ve yanlış alarm bütçesi sınıfa göre dağıtılır.

**Sonuç.** Önce her şeyi bilen bir "kâhin"in ne kadar kazanabileceği ölçüldü. Yol seçiminin tavanı sıfır çıktı: her parçada
prizma kazanıyor. Bütçe dağıtımının tavanı güne bağlı. Bu yüzden yönetici, ölçülmüş bir gerekçeyle sonraya bırakıldı.
**Kodda:** `docs/sonuclar/triyaj_tavan.md`.

## 5. Ev, alarm ve kimlik: gerçek veride fazla yanlış alarm

> "Kamera yakalayıp alarm öttürüyorsa evin sahibi bir kimlik gösterip alarmı kapatabilir; hırsızsan kapatamazsın, çalmaya
> devam eder."

**Uyarlama.** Hedef kaynaktan gelen gerçek sinyal bir "kimlik" taşır; burada bu kimlik kaynağın dispersiyon ölçüsüdür
(DM ≈ 565). Kimlik bölgesinin dışındaki ("yan bant") adaylar, gerçek verinin kendi yanlış alarmlarıdır. Bunların sayısı kimlik
bölgesine taşınarak gerçek veriden kalibre edilmiş bir yanlış alarm hızı elde edilir. Parçacık fiziğindeki yan bant zemin
kestiriminin karşılığıdır.

**Sonuç.** Arecibo'da sıfır dünyaların öngördüğünden yaklaşık beş kat fazla yanlış alarm ortaya çıktı (Poisson
P = 4 × 10⁻⁵). Motor bu yüzden sıfır dünya hızını bir alt sınır olarak sunuyor. **Kodda:** `gercek/yan_bant.py`.

## 6. Radar ve CFAR: çevreye göre eşik

> "Daha önceki bir projede sinyal toplarken CFAR eşiği yapmıştık; çevredeki gürültüye göre eşiği artırıp yanlış sinyal
> almamızı engelliyordu."

**Uyarlama.** Her adayın çevresindeki adaylar sayıldı.

**Sonuç.** Ağdan geçen yanlış alarmlar da gerçek darbeler kadar yalnız çıktı (ikisi de çevresinde ortalama 3 aday). Yani
zamanda yerel bir eşik onları ayıramıyordu. Katman eklenmedi. Bu ölçüm bir ilkeyi netleştirdi: bir darbeyi darbe yapan tek
şey ν⁻² yasası ve kaynağın DM'idir. Açık ancak kimlik yan bantlarıyla ya da gerçek bir "elmasız oda" ile, yani kaynağa
bakmayan ON/OFF gözlemiyle kapanır. Bu da Breakthrough Listen modülünün (47b) çıkış noktası oldu.

## 7. Doktorun ayırıcı tanısı

> "Biri kusar, hastaneye gider; doktor ateşine, karnına bakar, kan tahlili ister. Ateşi yok, CRP yükselmemiş, enfeksiyon
> yok; büyük ihtimalle gıda zehirlenmesi."

**Uyarlama.** Yarışan açıklamalar şunlar:
- H1 gerçek fiziksel olay,
- H2 alet yanılsaması (doygunluk, tek kanal),
- H3 işlem kalıntısı (dosya ya da tampon sınırı),
- H4 istatistik dalgalanma,
- ve her zaman BİLİNMİYOR.

Her hipotez "doğruysa başka ne görmeliyim?" sorusuyla tanımlanır. Her adımda en ucuz ve en çok bilgi kazandıran test
seçilir; Bayes kuralıyla güncellenir; tesadüf gerektiren açıklama cezalandırılır (Occam). Karar "şu kazandı" diye değil,
"şunlar dışındakiler hayatta kalamadı" diye verilir.

**Senin ek ilken (37. dal): "tanı mantığı evrensel, arka plan kalibrasyonu yerel".** Lovell'de testler değiştirilmedi;
yalnız olabilirlik tablosu o aletin kendi sıfır dünyalarından yeniden öğrenildi. Sonuç: gerçek darbeler 25/25 gerçek, sıfır
dünya adayları 0.165 (sınır 0.20). **Kodda:** `cekirdek/hipotez.py`, `moduller/rf/tani.py`.

## 8. Asimetrik yabancılık: çok parlak darbe "bilinmiyor" çıkıyordu

Sorun: yalnız 38–39 °C ateş görmüş bir doktor 41 °C'ye "tanı koyamam" diyordu. Öğrenen puanlayıcı en parlak darbeleri
"bilinmiyor"a atıyordu.

**Senin çözümün.** Sonuç görüldükten sonra modeli yeniden eğitmek ya da özelliği değiştirmek veri sızıntısı yaratır; model
dondurulmalı, düzeltme yalnız karar katmanında yapılmalı. "Daha parlak" yöndeki sapma yabancılığa sayılmaz, ama karar
"gerçek darbe" diye ezilmez; şeffaf bir etiket taşır. Gerekçen: gürültü çok kanalda aynı anda yüksek S/N ile patlamaz; bu
da boş kopyalarla sınanmalı.

**Sonuç.** Ön kayıtlı E1–E3 kapılarının üçü de tuttu ve kural benimsendi. **Kodda:** `gercek/ogrenen_puanlayici.py`,
`docs/sonuclar/ogrenen_puanlayici.md`.

## 9. Doğal katil hücreler: bilinmeyeni yakalamak

> Bağışıklık sistemi "ben" ile "ben olmayan"ı ayırır. Antikorlar bilinen hastalıkları tanır. Doğal katil (NK) hücreler ise
> belirli bir virüs aramaz; hücrenin "bu bedene aidim" etiketi eksik ya da bozuksa, ne olduğuna bakmadan alarm verir.

**Uyarlama.**
- Antikorlar = sınıflandırıcı (bilinen türler).
- NK hücresi = yalnız "normal"i öğrenmiş bir model. Senin iki fark etme mekanizman doğrudan yöntem oldu:
  1. **Yeniden inşa hatası:** sinyal "normal sözlük"le yeniden çizilemiyorsa yabancıdır.
  2. **Olasılık çölü:** gizil uzayda yoğun "şehir merkezi"nin dışına düşen her şey şüphelidir.
- Gösterme biçimin de üç kanıta dönüştü:
  - sıfır dünyalarla kalibre edilmiş nadirlik ("10 binde 1"),
  - kalıntı ısı haritası,
  - dışlama raporu ("A değil çünkü…, B değil çünkü…").
- **Önemli bir uyarlama:** "normal", gerçek veriyle değil **sıfır dünyalarla** öğretilir. Yoksa veride gizli gerçek
  anomaliler de "normal" diye öğrenilir.

**Sonuç (dürüst).** Kalibrasyon tuttu, ama dedektör elle yazılmış hedefli bir aramadan genel olarak iyi çıkmadı. Ters
süpürmeleri 40/40 yakaladı; ancak negatif DM'yi kapsayan bir ayna arama da 40/40 yakaladı. Bunu bir pozitif kontrol olarak
yorumlaman (34. dal) makalenin çerçevesi oldu: dedektör negatif DM'yi hiç bilmeden, fizikçinin elle yazdığı süzgecin
bulduğunu buluyor. "Genel olarak bilinmeyeni yakalar" iddiası ise yazılmadı. **Kodda:** `cekirdek/bilinmeyen.py`, `gercek/bilinmeyen_*.py`,
`docs/sonuclar/bilinmeyen_lovell.md`, `ayna_arama.md`.

## 10. Kuarklar: ikinci alan

> "Quark parçacıklarla ilgili bir şey yapabiliriz."

**Uyarlama.** CERN'in açık CMS verisinde iki müonun değişmez kütlesi hesaplanır. Kuark–karşı-kuark çiftlerinden oluşan kısa
ömürlü parçacıklar (J/ψ, Υ) zeminin üstünde tümsek yapar. Eşleşmeler şöyle:
- FRB'deki dedispersiyonun karşılığı değişmez kütle,
- DM denemesinin karşılığı kütle denemesi,
- kanal karıştırmanın karşılığı olay karıştırma.

**Sonuç.** Aynı çekirdek, hiç değiştirilmeden beş rezonansı tablo kütlelerinin %0.4'ü içinde buldu. Υ(2S)'yi ancak ikinci
geçişte buldu; modelin açıklayamadığı J/ψ kuyruğunu yanlış adlandırmadı, "bilinmiyor"a koydu. **Kodda:**
`moduller/parcacik/`, `docs/sonuclar/parcacik.md`.

## 11. Bilim döngüsü: sistem kendini düzeltsin

> "Sistem kendi kendini kalibre etsin; yanlış kalibrasyon yaptıysa bunu fark edip silsin ve yeniden düzeltsin. … Burada bir
> gezegen vardı, şimdi görünmüyor: patladı mı, yörüngesi mi değişti, önüne bir şey mi geçti?"

Bu vizyon yedi alt projeye dönüştü (41–49. dallar):
- sıfır dünyaların her koşuda kendini denetlediği bir sertifika,
- kalıntı muayenesi ("?" ne söylemeli),
- periyodiklik,
- fikir motoru,
- katalog bağlama,
- kovalarda yanlış bulgu denetimi ve "bilinmeyenden imzaya terfi",
- "vardı, şimdi yok" sorusunu soran zaman çekirdeği.

Bu sonuncusu Breakthrough Listen'da Voyager 1'i 2 047 bant arasından ayırdı ve kör bir Kepler yıldızında bilinen beş çeyreği
tam olarak buldu.

Aynı ilke motorun kendi hatalarında da çalıştı:
- değişimin kendisinin "saçılma" sayılması (48),
- 8 bitlik nicemleme (48b),
- verinin sıfır dünyalara karşı asimetrik sıralanması (43c).

Hepsi bir kapı tutmadığında fark edildi ve yeni bir ön kayıtla düzeltildi.

## 12. Hastane, kalıntı muayenesi için

> "Bulduğu kalıntının resmini gösterir: burada böyle olaylar olmuş, olma oranı şu; şurada zamanı kaymış; burada
> periyodikliği bozulmuş; olası nedenler şunlar."

**Uyarlama.** Kalıntı karo haritası, dönüşüm parmak izleri (ters zaman, frekans çevirme, kanal karıştırma, zaman bloğu) ve
ayırıcı tanı birleştirildi. **Sonuç (dürüst).** Harita kalibre ve güçlü çıktı. Parmak izine dayalı teşhis ise çalışmadı
(19/94). Teşhisin zayıflığının tablolardan değil bulgu kümesinden geldiği sonradan gösterildi. **Kodda:**
`cekirdek/kalinti_muayene.py`, `docs/sonuclar/kalinti_muayenesi.md`.
