# Alt proje 2 — Kalıntı muayenesi: "?" için doktor gibi düşünen motor (tasarım)

Tarih: 19 Kasım 2026 · Program: `docs/superpowers/specs/2026-11-19-bilim-dongusu-design.md` (A.7, alt proje 2) · Beyin fırtınası
12 (`docs/beyin-firtinalari.md`) · Özgünlük: `docs/literatur/2026-11-19-ozgunluk-taramasi-6-parmak-izi.md` ·
Durum: **ONAYLANDI (kullanıcı, 19 Kasım 2026)**.

## 1. Amaç ve neden

"12 = 6 + ?" cümlesindeki "?": bilinenler (zemin, bulunan darbeler) çıkarıldıktan sonra kalan kalıntı. Kullanıcının
istediği (kendi sözlerinin özeti): sistem kalıntının **resmini** göstersin; "burada böyle olaylar olmuş, olma oranı şu,
şurada zaman kaymış, burada periyodiklik bozulmuş" desin; **kendisi sınamaya başlasın**; her bulgunun **ayırt edici
özelliğini** ve **en mantıklı yorumu** söylesin; doktor gibi: belirtiler → tahliller → bulgular → **olasılıklı teşhis**
("ateş yok, CRP yükselmemiş → büyük ihtimalle gıda zehirlenmesi").

## 2. Hedefler, hedef olmayanlar, karşı hedefler

**Hedefler (dört muayene adımı)**
1. **Hasta mı?** Kalıntı, sıfır dünya kalıntılarından ayırt edilebiliyor mu — tek, sıfır dünyalarla kalibre bir genel p.
2. **Nerede?** Kalıntı haritası (zaman × alt bant karoları); sıfır dünyalara göre olağandışı bölgeler, yanlış keşif oranı
   (FDR) denetimiyle; her bölgenin "sıfır dünyada görülme oranı".
3. **Tahliller (dönüşüm parmak izi):** her bölgeye dönüşümler uygulanır; yapı hangi dönüşümde bozuluyor, hangisinde
   korunuyor; her dönüşümün etkisi sıfır dünyalarda aynı dönüşümün etkisiyle kalibre (eğitimsiz).
4. **Teşhis:** parmak izi bulguları, mevcut ayırıcı tanı motoruyla (`cekirdek/hipotez.AyiriciTani`) olası nedenlere
   olasılık dağıtır; BİLİNMİYOR her zaman yarışır; en ayırt edici bulgu ve sıradaki önerilen tahlil söylenir.

**Hedef olmayanlar:** yeni "hastalık" (hipotez türü) önermek → alt proje 4 (fikir motoru); çok dönemli "vardı, şimdi yok" →
alt proje 7; periyodiklik ayrıştırıcısı (katlayarak çıkarma) → alt proje 3 (burada yalnız periyodikliğe duyarlı tahlil var).

**Karşı hedefler:** teşhis olasılığının "keşif" diye yazılması; kalibrasyonsuz p; her koşuda bizim eğittiğimiz bir ağ
(kullanıcı şartı: yapay zekâ veri setine göre yeniden eğitilmez); bilinmeyeni zorla bilinen bir hastalığa atamak.

## 3. Yaklaşımlar

| Yol | Özü | Karar |
|---|---|---|
| A · Aday çevresi muayenesi | Yalnız aramanın bulduğu adayların çevresine parmak izi | Elendi: "?" adaylarla sınırlı kalır; aramanın görmediğini kaçırır |
| **B · Kalıntı haritası + bölge muayenesi** | Kalıntının tamamı karolara bölünür; karo istatistikleri sıfır dünyalarla kalibre; genel test + FDR'li bölgeler; bölgelere parmak izi ve teşhis | **Seçildi** (Claude; beyin fırtınası kullanıcıya bırakıldı): kullanıcının "resmini göster, nerede ne olmuş" isteğinin doğrudan karşılığı, eğitimsiz |
| C · Öğrenen genel test (NPLM benzeri sınıflandırıcı) | Gerçek kalıntı ile sıfır dünya kalıntısını ayıran bir model | Elendi: veri setine göre eğitim ister (kullanıcı şartına aykırı); ileride ek sınama olarak düşünülebilir |

## 4. Tasarım

**Kalıntı.** RF'de kalıntı = SVD prizma temizlenmiş parça − bulunan aday bileşenleri (çekirdek döngüsünün kalıntısı; korunum
zaten denetleniyor). Sıfır dünyalar: alt proje 1'in geçerli aileleri (C, R) — aynı işlem onların kalıntısına da uygulanır.

**Karolar ve istatistikler.** Zaman blokları (varsayılan 1 s) × alt bantlar (varsayılan 8). Her karo için dört eğitimsiz
istatistik: (s1) güç fazlası (karelerin ortalaması, sağlam ölçek), (s2) basıklık, (s3) en büyük kutu S/N (sıfır DM), (s4)
otokorelasyon tepe yüksekliği (periyodikliğe duyarlı). Her istatistik, aynı karonun sıfır dünyalardaki dağılımına göre
deneysel p'ye çevrilir.

**1 · Hasta mı?** Genel istatistik = karo p'lerinin en küçüğünün (dört istatistik birleşik, Fisher) sıfır dünya
dağılımına göre deneysel p'si (çoklu deneme otomatik hesaba katılır).

**2 · Nerede?** Karo p'lerine Benjamini–Hochberg (q = 0.05); komşu olağandışı karolar bölge olarak birleşir. Her bölge:
konum, büyüklük, "sıfır dünyada bu kadar güçlü bölge görülme oranı".

**3 · Tahliller (parmak izi).** Her bölgeye dönüşümler: R (zaman tersi), Z (zaman blok karıştırma; blok bölgenin
1/4'ü), C (kanal blok karıştırma), F (frekans çevirme). Her dönüşüm sonrası bölge istatistiği yeniden ölçülür; değişim,
sıfır dünya bölgelerinde aynı dönüşümün yarattığı değişimle karşılaştırılıp üç düzeyli bulguya çevrilir: **korundu /
bozuldu / belirsiz**. Ek tahliller: frekans yayılımı (dar bant / geniş bant), süre (anlık / sürekli), konum zamanda kayıyor
mu (bölge içi ağırlık merkezinin zamanla eğimi).

**4 · Teşhis.** Bulgular `AyiriciTani`'ye test sonucu olarak girer. Hipotez kitaplığı (RF, ilk sürüm): H-darbe (dağılmış
darbe), H-periyodik (pulsar benzeri), H-dar-bant (sürekli ton / parazit), H-anlık-geniş (geniş bant parazit), H-cıvıltı
(süpüren), H-gürültü (sıfır dünya dalgalanması), BİLİNMİYOR. Olabilirlikler P(bulgu | H): her türden **eklenmiş** sinyallerin
ve sıfır dünya bölgelerinin parmak izlerinden sayılarak (Laplace) her alet için otomatik kurulur — eğitim değil, sayım
(alt proje 1'deki "tanı mantığı evrensel, kalibrasyon yerel" ilkesi). Test seçimi beklenen bilgi kazancıyla (mevcut).

**Çıktı: muayene kartı.** Kalıntı haritası (bölgeler işaretli) + her bölge için: oran, parmak izi tablosu, teşhis olasılıkları,
en ayırt edici bulgu, önerilen sıradaki tahlil. "Teşhis bir hipotezdir; bulgu değildir" uyarısı kartta sabit.

## 5. Sınamalar (ön kayıt ayrı belgede, sonuç görülmeden)

- **M1 kalibrasyon:** sıfır dünya ↔ sıfır dünya karşılaştırmasında "hasta mı" p'leri düzgün (KS p ≥ 0.01) ve FDR'li bölge
  oranı ≤ q.
- **M2 güç:** sıfır dünyalara eklenen beş türün (darbe, periyodik, dar bant, anlık geniş, cıvıltı) belirli S/N'lerde genel
  testle bulunma oranı; klasik aramayla eşleştirilmiş karşılaştırma (betimleyici + bir ön kayıtlı alt sınır).
- **M3 teşhis doğruluğu:** ayrılmış eklemelerde doğru tür en olası teşhis oranı ≥ ön kayıtlı alt sınır.
- **M4 körleştirilmiş yeniden keşif:** bir tür kitaplıktan çıkarılır; o türün eklemeleri yanlış bir türe yüksek güvenle
  atanmamalı, BİLİNMİYOR'a ya da düşük güvene düşmeli (oran ≥ alt sınır). Kullanıcının "bilinmeyeni zorla atama" şartı.
- **M5 gerçek veri (betimleyici):** Arecibo ve Lovell kalıntıları muayene edilir; ne bulunduğu yazılır, iddia yok.

## 5b. Kurucu denetiminin soruları ve kararlar (Claude'un kararları, kullanıcı onayına tabi)

1. **Parazit "?"nin parçası mı?** İki referans: **olay haritası** gözlemin kendi sağlam tabanına göre (her olay, parazit
   dahil) ve **"hasta mı" haritası** sıfır dünyalara göre (aletin açıklayamadığı). Sıfır dünyalar paraziti bilerek korur;
   bu yüzden parazit "hasta mı"da olağandışı çıkmaz ama olay haritasında görünür ve teşhiste H-dar-bant / H-anlık-geniş olarak
   adlandırılır. M2'de parazit türlerinin gücü olay haritasında, gökyüzü türlerinin gücü "hasta mı"da ölçülür.
2. **Dünya sayısı ve havuzlama:** karo p'leri, aynı alt banttaki karoların zaman boyunca **havuzlanmış** C-dünyası dağılımından
   (durağanlık varsayımı; ihlali M1'de sınanır). C: 44 permütasyondan eşik dışı kullanılmamış olanlar. R yalnız denetimdir
   (tek dünya; karo p'si vermez, sonuçta "R ile uyumlu mu" satırı).
3. **Analiz birimi:** gözlemin tamamı (Arecibo: gün, Lovell: dosya). Genel p ve BH tüm karolar üzerinden.
4. **AyiriciTani:** ilişkili dönüşümler (R, Z, C, F) **tek ortak test** sayılır (sonuç = 4'lü desen, en çok 81 değer; olabilirlik
   tablosu eklemelerden sayılır, Laplace). Yayılım, süre ve kayma ayrı testler. BİLİNMİYOR olabilirliği değişmez (eşit);
   motor değişmez. M4 bu kurulumla sınanır.
5. **"Aralıklı" sertifika:** birincil aileyle yapılır; kartta "kalibrasyon aralıklı" uyarısı ve genel p'nin R ailesiyle
   tekrarı yan yana. "Yok" ise genel test yapılmaz (yalnız olay haritası).
6. **Dönüşüm kalibrasyonunun referansı:** sıfır dünyalarda **aynı seçim kuralıyla** seçilen en güçlü k bölge (k = gerçek
   veride bulunan bölge sayısı, en az 20); H-gürültü olabilirlikleri de bunlardan sayılır (seçim yanlılığı eşleşir).
7. **Türler ve üreteçler:** yeni üreteçler yazılır: sürekli dar bant ton (H-dar-bant) ve anlık geniş bant sıçrama
   (H-anlık-geniş). Mevcutlar: `bilinen` → H-darbe, `dizi` → H-periyodik, `trombon` ve `ton` (süpüren) → H-cıvıltı. **`ters`
   (negatif DM süpürmesi) kitaplıkta yok**: M4'ün körleştirilmiş türü olur (yanlış türe yüksek güvenle atanmamalı).

## 6. Kısıtlar ve kurucuya bırakılanlar

Kısıtlar: alt proje 1'in kalibrasyon sertifikası "yok" ise genel test yapılmaz; önce test; MATLAB çapraz doğrulama (karo
istatistikleri, BH, Fisher); çekirdek fizik bilmez (karo/istatistik/dönüşüm RF modülünde; genel test, BH ve teşhis çekirdekte).
Kurucuya bırakılanlar: karo boyutları ve dönüşüm parametrelerinin varsayılanları (ön kayıtta sabitlenir), eklenen türlerin
üreteçleri (`gercek.bilinmeyen_tur` yeniden kullanılır), kart görselinin biçimi.
