# Ön kayıt — H15: Lovell'in gerçek patlamalarında düşük ranklı temizleme ve IQRM + Zero-DM

Tarih: 1 Ocak 2027; 2 Ocak 2027'de, ayar koşusundan sonra ve sınamadan önce değiştirildi (bkz. "Ayar koşusundan sonra değişenler"). Kod: `gercek/h15_lovell.py`. Tarama, sıfır dünyalar ve S/N kuralı 72. dalın kodudur, değiştirilmez.

## Soru
İşlem merdiveni (74. dal) düşük ranklı temizlemeyi yalnız temizlenmemiş basamaklarla kıyasladı. H7'de ayarlanan rakiplerden IQRM ardından Zero-DM, aynı gerçek patlamalarda ne bulur?

## Yöntem
- Veri: 31 Lovell dosyası (FRB 20121102A). Ayar: 8 geliştirme dosyası, 8 patlama. Sınama: ayrılmış 23 dosyadaki 24 patlama.
- Kollar: temizlenmemiş; Zero-DM; IQRM; IQRM + Zero-DM. IQRM yazarlarının paketidir (`iqrm` 0.2.0); altı ayarı H7 ile aynıdır.
- Düşük rank yeniden koşmaz: 72. dalın kayıtlı satırları (`sabit`, 22/24) ve K11'in kayıtlı satırları (`alici`, 23/24) kullanılır.
- Temizleme, kanal karıştırmasından önce yapılır; çünkü IQRM komşu kanalları karşılaştırır. Düşük rankta sıra sonucu değiştirmez (testle ve kayıtlı bir işin birebir tekrarıyla
  denetlendi).
- **Dünya eşiği:** d33-d40 dünyalarında saatte 1 yanlış alarm. Denetim: d41-d44. Maske kuralı 72. dalınkidir (ileri taramada S/N en az 15 olan adayların ±2 s'si), fakat her kol
  kendi adaylarının maskesini kullanır.
- **Gerçek veri eşiği:** karıştırılmamış kayıtta, kaynağın DM penceresi (540-600) dışındaki adaylardan saatte 10 yanlış alarm. Yayımlanmış patlamaların ±2 s'si sayılmaz, maske yoktur.
- İki eşik de 31 dosyanın tamamından kurulur; bulunanlar sınama patlamalarında sayılır.
- Ayar, her eşik için ayrı seçilir: geliştirme dosyalarında en çok patlama bulan; eşitlikte S/N'nin eşiğe oranı (ortanca) en yüksek olan; yine eşitse listedeki ilk ayar.

## Ayar koşusundan sonra değişenler
İlk metinde tek eşik (dünya) vardı ve bütün kollar 72. dalın maskesini kullanıyordu. Ayar koşusu (8 dosya, 8 patlama) bu kurgunun rakibe haksızlık ettiğini gösterdi:
1. 72. dalın maskesi düşük rankın kendi adaylarından çıkar; yalnız düşük rankın bıraktığı paraziti örter. Kendi maskesiyle IQRM 0/8 yerine 3/8 bulur.
2. Zero-DM'den kalan düzenli kalıntı, kanallar karıştırılınca büyür: en parazitli dosyada IQRM + Zero-DM'in en büyük yanlış alarmı gerçek sıralamada S/N 27, dünyalarda 52'ye kadardır.
   Dünya eşiği bu kolu cezalandırır; kendi maskesiyle de 0/8 bulur.
Bu nedenle her kola kendi maskesi verildi ve karıştırma kullanmayan ikinci eşik eklendi. İki değişiklik de rakibin lehinedir ve hipotez artık iki eşikte birden istenir. Sınama
dosyalarında rakiplerin hiçbir sonucu görülmedi.

| Geliştirme (8 patlama) | dünya eşiği | gerçek veri eşiği |
|---|---|---|
| düşük rank (`sabit`) | 7 (S/N 8,5) | 7 (7,3) |
| IQRM, seçilen ayar 4 / 0 | 3 (19,8) | 1 (31,5) |
| IQRM + Zero-DM, seçilen ayar 0 / 4 | 0 (51,6) | 3 (16,9) |

**Görülen.** Veri, patlamalar ve düşük rankın sonucu bilinmektedir; kör olan yalnız rakiplerin sınama sonucudur. Düşük rank sınama patlamalarında dünya eşiğinde 22/24, gerçek
veri eşiğinde 24/24 bulur (`alici` 23/24 ve 24/24); saatte 10 değeri bu sayılara bakılmadan seçildi. Düşük ranklı temizleme bu veride geliştirildi, rakipler geliştirilmedi.
Bu, düşük rankın lehinedir ve makalede yazılacaktır.

## Karar
- **H15:** `sabit` düşük rank, ayarı seçilmiş IQRM + Zero-DM'den **iki eşikte de** çok patlama bulur (her birinde tek yönlü McNemar, P < 0,05). Tek hipotezdir;
  ikisi birden istendiği için çokluk düzeltmesi gerekmez.
- **Güç düşüktür.** Rakibin bulup düşük rankın kaçırdığı patlama yoksa bile en az 5 patlamalık fark gerekir: rakip dünya eşiğinde 18, gerçek veri eşiğinde 20 ya da daha çok bulursa
  hipotez desteklenemez. O durumda "desteklenmedi; bu veri iki yöntemi ayıramaz" yazılır, "eşdeğer" yazılmaz.
- Hipotez yalnız dünya eşiğinde tutarsa "desteklenmedi" yazılır ve dünya eşiğinin Zero-DM'i cezalandırdığı belirtilir.
- Rakip düşük ranktan çok bulursa aynı yerde, aynı büyüklükte yazılır.
- Her zaman verilen, karara girmeyen: bütün kolların bulduğu, eşikleri, denetim P'si; dünya eşiğinde saatte 3 ve 10, gerçek veri eşiğinde saatte 3 ve 30 alarmda bulunanlar; patlama başına S/N / eşik oranı; `alici` kesmesi.
- Denetim P < 0,01 olan kolun eşiği güvenilmez sayılır ve öyle yazılır.

## Sıra
1. Bu belge yerel kayda girer. 2. Ayar koşusu ve seçim. 3. Kod ve ayar dondurulur, belge ve dondurma kaydı herkese açık depoya yüklenir. 4. Sınama bir kez koşar.

## Sınırlar
- Tek kaynak, tek teleskop, 24 patlama; dünya eşiği yaklaşık 4, gerçek veri eşiği yaklaşık 0,5 saatten, yani birkaç adaydan gelir.
- Gerçek veri eşiğinde yan banttaki adayların parazit olduğu varsayılır; kaynaktan gelen, listede olmayan bir patlama DM penceresinin dışına düşmez.
- Patlama listesi yayımlanmış bir aramadan gelir; o aramanın kaçırdığı patlamalar burada yoktur.
- Öteki yayımlanmış süzgeçler (H13'teki bileşik süzgeç dahil) bu veride koşmaz.
- Kural S/N'dir. Merdivendeki Heimdall + FETCH zinciri burada koşmaz; bu sonuç Tablo 8'in yeni bir basamağı değil, ayrı bir kıyastır.
