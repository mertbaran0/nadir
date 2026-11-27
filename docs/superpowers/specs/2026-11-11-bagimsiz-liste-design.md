# 16. Dal — Bağımsız bir ekibin darbe listesiyle karşılaştırma (ön kayıt)

Tarih: 11 Kasım 2026 · Dal: `dal-16-bagimsiz-liste` · Onay: [onay] (öneri: seçenek A).
Kaynak fikir: beyin fırtınası 3, kullanıcının "bağımsız tanık" fikri.

Bu belge, Hewitt ve ark. 2022'nin darbe tablosu açılmadan ve tek bir darbe zamanı görülmeden ÖNCE commit edildi.

## Soru

Hewitt ve ark. 2022 (MNRAS 515, 3577; arXiv:2111.11282), bizim iki günümüzü (MJD 57644 ve 57645) de içeren Arecibo kampanyasını ayrı bir hatla taradı. Onların listesinde olup Aggarwal kataloğunda (133 darbe) olmayan darbeler, bizim katalog dışı adaylarımızla çakışıyor mu?

## Bu sınamanın gücü ve sınırı

- **Bağımsız olduğu şeyler:** farklı ekip, farklı arama yazılımı, farklı eleme. Parazite, bizim hattımızın olası hatalarına ve sınıflandırıcı yanlılığına karşı gerçek bir denetimdir.
- **Bağımsız olmadığı şey:** aynı teleskop kaydı. Rastgele bir gürültü dalgalanması iki hatta da görünebilir. Bu yüzden bir çakışma "kesin gerçek" demek değildir; "başka bir hat da bunu astrofiziksel saydı" demektir.
- **Tek yönlü:** adayımızın Hewitt listesinde olmaması onun yanlış olduğunu göstermez (eşikleri ve elemeleri farklı).

## Kümeler

- **A:** Aggarwal kataloğu, 133 darbe (`gercek/katalog.py`).
- **H:** Hewitt tablosunun MJD 57644 ve 57645 gözlemlerine düşen darbeleri.
- **H_yeni:** H'nin, hizalamadan sonra hiçbir A darbesine ±50 ms içinde eşleşmeyenleri.
- **K:** 15. dalın yeni sınıflandırıcısının kabul ettiği 45 katalog dışı aday (`data/gercek/dunya/sonuc.json`, H8 listesi). Alt küme K₀₅: q ≤ 0.05 olan 31 aday.

## Zaman hizalaması (önceden yazılı)

İki listenin zaman tanımı farklı olabilir (güneş sistemi merkezine indirgenmiş ya da teleskop zamanı; farklı referans frekansı). Hizalama katalog dışı adaylara BAKILMADAN, yalnız A ile H'nin ortak darbeleriyle yapılır:

1. H zamanları, gözlem başlangıcına göre saniyeye çevrilir (tablonun kendi zaman tanımıyla).
2. Gün başına doğrusal dönüşüm t_A = a + b · t_H uydurulur.
   - Başlangıç: b = 1 ve a, en parlak darbelerin kaba eşleşmesinden.
   - Yineleme: ±0.5 s içindeki karşılıklı en yakın çiftlerle sağlam (medyan tabanlı) doğrusal uydurma; sonra ±50 ms ile yeniden.
3. **Hizalama ölçütü:** gün başına en az 10 ortak çift ve artıkların medyan mutlak sapması ≤ 10 ms. Sağlanmazsa karşılaştırma yapılmaz; neden raporlanır.

## Ölçümler ve karar kuralı (önceden yazılı)

Eşleşme toleransı ±50 ms (katalog eşleştirmesiyle aynı).

- **N:** K'nin H_yeni ile eşleşen aday sayısı.
- **Rastlantı beklentisi:** H_yeni zamanları gün içinde ±7 s'nin 1–20 katı kaydırılarak (40 kaydırma) aynı sayım yapılır; ortalaması μ₀.
- **B1 (ana iddia):** N ≥ 3 ve μ₀ < 0.3 ise: "bağımsız bir hattın listesi, katalog dışı adaylarımızın N tanesini teyit ediyor." N < 3 ise iddia yok.
- **Bilgi verici olma koşulu:** |H_yeni| < 5 ise sınama bilgi verici değildir (Hewitt listesi kataloğun ötesinde pek bir şey içermiyor demektir); sonuç "sonuçsuz" diye raporlanır, olumsuz kanıt sayılmaz.

Yalnız raporlananlar:
- |H|, |H ∩ A|, |H_yeni|; hizalama artıkları.
- H_yeni'nin kaçını bizim hattımız aday olarak kabul etmiş (K ile) ve kaçı S/N ≥ 6 ileri adaylarımız arasında var (kabul edilmemiş olsa bile).
- N'nin K₀₅ ile K \ K₀₅ arasındaki dağılımı (q sıralaması bilgi taşıyor mu).
- Eşleşen adayların listesi.

## Dosyalar

- `gercek/bagimsiz_liste.py`: tablo okuma, hizalama, eşleştirme, kaydırma kontrolü, rapor. Testler önce: `testler/gercek/test_bagimsiz_liste.py`.
- Sonuç: `docs/sonuclar/bagimsiz_liste.md`.
- Tablo `data/gercek/katalog/` altına konur; kaynağı, boyutu ve sağlaması `docs/veri/frb121102.md`'ye yazılır.
