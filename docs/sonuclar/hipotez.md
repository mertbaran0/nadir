# Hipotez üreteci — ayırıcı tanı (21. dal; yol haritası 6c)

Ön kayıt: `docs/superpowers/specs/2026-11-12-hipotez-uretec-design.md`. Ek 1, gerçek veriye uygulanmadan yapıldı. Yöntemi kullanıcı tasarladı (beyin fırtınası 8). Kod: `cekirdek/hipotez.py` (alana bağımsız motor), `gercek/hipotez_frb.py`.

**Kurulum:**
- **Hipotezler:** H1 gerçek darbe, H2 parazit/alet, H3 işlemsel kalıntı, H4 gürültü dalgalanması ve her zaman BİLİNMİYOR.
- **Testler:** kimlik (DM), sınır (dosya/parça sınırı, modülo), DM 0 oranı, tek kanal payı, 8 bit doygunluk.
- **Test seçimi:** motor, beklenen bilgi kazancı / maliyet oranı en yüksek testi seçer.
- **Kalibrasyon:** olabilirlikler öbür günün gerçek (G) ve sıfır dünya (S) adaylarından alınır.

## Ön kayıtlı sınamalar

| Sınama | Ölçüt | Sonuç |
|---|---|---|
| V1: gerçek darbeler H1 ile biter | ≥ %80 | **TUTTU**: %93 (119'dan 111) |
| V2: sıfır dünya yanlışları H1 ile biter | ≤ %20 | **TUTMADI**: %30 (54'ten 16) |
| V3: bilinen kalıntı (57644, 5964.4 s) H3 ile biter | H3 | **TUTMADI**: H2 (sonsal 0.96) |

V2 ve V3 tutmadığı için motorun FRB kararları **keşif niteliğinde**.

## Neden

**V2.** H1 ile biten 16 sıfır dünya yanlışının hepsi kimlik bölgesinde ve öteki dört testte gerçek darbelerden ayırt edilemiyor. Bu, dava dosyasında (14. dal) gördüğümüz sınırın aynısı: aynı veri üzerindeki ucuz testler, darbeye benzeyen gürültüyü gerçek darbeden ayıramıyor. Ayırıcı test ancak bağımsız bir gözlemle (ikinci teleskop ya da OFF) gelir.

**V3.** Ön kayıtta "kalıntı" saydığımız aday dosya sonuna 2.7 s uzakta; 1 s'lik sınır testi onu yakalamadı. Ama motor başka bir şey buldu:
- Adayın penceresindeki ham örneklerin **%13'ü 8 bit sınırında (0 ya da 255)**. Gerçek darbelerde bu oran 119 darbenin hiçbirinde %1'i geçmiyor.
- DM 0'da güçlü.
- Enerjisinin yarısından fazlası tek kanalda.

Yani motorun H2 (alet/parazit) teşhisi muhtemelen doğru, bizim ön kayıttaki "H3" etiketimiz ise eksikti. Sizin ADC doygunluğu testiniz, bu adayın gerçek doğasını ilk kez açıkça gösterdi.

## Katalog dışı 97 aday (keşif)

| Karar | Sayı |
|---|---|
| H1 gerçek darbe | 77 |
| H4 gürültü | 18 |
| H2 parazit / alet | 2 |
| H3 kalıntı | 0 |
| BİLİNMİYOR | 0 |

Bu dağılım, yan bant kestirimiyle (~73–82 gerçek) kabaca uyumlu. Ama V2'ye göre H1 kararlarının bir kısmı yanlış olabilir.

**Motorun davranışı:**
- Her adayda 5 testin hepsi kullanıldı; hiçbir aday erken 0.95 eşiğine ulaşmadı.
- İlk seçilen test her zaman kimlik testiydi (en ucuz ve en bilgili).

## Kazanım ve sınır

**Kazanılan:** alana bağımsız, açıklanabilir bir ayırıcı tanı motoru. Her karar için hangi testin ne sonuç verdiği ve hipotezlerin nasıl elendiği raporlanıyor. BİLİNMİYOR her zaman yarışıyor. Motor arayüzde de görünüyor.

**Sınır:** testlerin gücü sınırlı. Gerçekten ayırıcı testler (ikinci gözlem, OFF taraması, polarizasyon) bu veride yok.
