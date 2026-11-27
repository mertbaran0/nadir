# 21. Dal — Hipotez üreteci: ayırıcı tanı motoru (ön kayıt)

Tarih: 12 Kasım 2026 · Dal: `dal-21-hipotez` · Kaynak: beyin fırtınası 8; yöntemi kullanıcı tasarladı. Yol haritası 6c.

Bu belge, motor hiçbir adaya uygulanmadan ÖNCE commit edildi.

## Motor (çekirdek, alana bağımsız: `cekirdek/hipotez.py`)

- **Hipotezler:** adı, önsel olasılığı ve "tesadüf sayısı" (Occam cezası) olan nesneler. BİLİNMİYOR her zaman bir hipotezdir ve her test sonucuna eşit olabilirlik verir.
- **Testler:** adı, maliyeti, kesikli sonuçları ve her hipotez için sonuç olasılıkları (olabilirlik tablosu) olan nesneler.
- **Seçim:** her adımda, kalan testlerden (beklenen bilgi kazancı) / maliyet oranı en yüksek olan.
  - Bilgi kazancı = sonsal entropinin beklenen azalması.
  - Bir test yalnız bir kez yapılır.
- **Güncelleme:** Bayes.
- **Yanlışlama:** sonsalı < 10⁻³ düşen hipotez "elendi" sayılır (raporda hâlâ görünür).
- **Occam:** önsel olasılık, tesadüf sayısı başına 10 kat düşürülür.
- **Durma:** en olası hipotezin sonsalı ≥ 0.95 olduğunda ya da test kalmadığında.
- **Rapor:** sıralı hipotezler, yapılan testler ve sonuçları, elenenler, kalanlar.
- **Dil:** çıktı "şunlar dışındakiler hayatta kalamadı" biçiminde yazılır.

## FRB hipotezleri

| Hipotez | Önsel | Tesadüf | Not |
|---|---|---|---|
| H1 gerçek darbe | 0.30 | 0 | |
| H2 parazit / alet | 0.30 | 0 | |
| H3 işlemsel kalıntı | 0.30 | 1 | Gerçek bir olayın tam sınıra denk gelmesi bir tesadüftür → etkin önsel 0.03 |
| H4 gürültü dalgalanması | 0.30 | 0 | |
| BİLİNMİYOR | 0.05 | 0 | |

Önseller normalize edilir.

## FRB testleri (sonuçlar ve olabilirlik kaynakları)

| Test | Maliyet | Sonuç | H1 | H2 | H3 | H4 |
|---|---|---|---|---|---|---|
| kimlik: DM ∈ 540–600 | 1 | evet / hayır | G'den | H4 ile aynı (ön bilgi) | H4 ile aynı (ön bilgi) | S'den |
| sınır: t, dosya başına ya da sonuna 1 s'den yakın, ya da 8 s'lik bir parça sınırına 10 ms'den yakın | 1 | evet / hayır | G'den | G ile aynı (ön bilgi) | **0.95 (ön bilgi)** | S'den |
| dm0: DM 0 / DM S/N oranı > 0.5 | 5 | evet / hayır | G'den | **0.8 (ön bilgi)** | 0.5 | S'den |
| tek_kanal: en parlak kanalın enerji payı > 0.2 | 5 | evet / hayır | G'den | **0.6 (ön bilgi)** | 0.5 | S'den |
| doygunluk: aday penceresinde 8 bitlik örneklerin > %1'i 0 ya da 255 | 10 | evet / hayır | G'den | **0.5 (ön bilgi)** | 0.5 | S'den |

**Kalibrasyon kümeleri:**
- **G:** CNN'in kabul ettiği, katalogla eşleşen ileri adaylar.
- **S:** aynı eşiği aşan B ∪ C sıfır dünya adayları.

Olabilirlikler gün gün çapraz hesaplanır: bir günün G ve S'si öbür günü değerlendirir. Laplace (+1) düzeltmesi uygulanır.

## Sınamalar (önceden yazılı)

Tutulan günün G ve S öğelerinde:

- **V1 (gerçekler):** G'nin en az %80'i H1 sonucuyla biter (en olası hipotez H1).
- **V2 (yanlışlar):** S'nin en çok %20'si H1 sonucuyla biter.
- **V3 (bilinen kalıntı):** 57644, 5964.4 s adayı (13. dalda dosya sonu kalıntısı olarak görüldü) H3 ile biter.

Biri tutmazsa motorun FRB kararları yalnız keşif niteliğinde raporlanır.

**Yalnız raporlananlar:**
- 97 katalog dışı adayın hipotez dağılımı.
- Ortalama kaç test yapıldığı.
- Hangi testlerin en çok seçildiği.

## Dosyalar

- `cekirdek/hipotez.py`; `gercek/hipotez_frb.py`.
- Testler önce: `testler/test_hipotez.py`, `testler/gercek/test_hipotez_frb.py`.
- Sonuç: `docs/sonuclar/hipotez.md`. Arayüzde aday satırına "ayırıcı tanı" eklenir.

## Ek 1 (12 Kasım 2026; gerçek veriye HİÇ uygulanmadan, sentetik birim testinde fark edildi)

H3'ün dm0, tek_kanal ve doygunluk testlerindeki olabilirlikleri 0.5 yerine **H4 ile aynı** alınır.

Gerekçe: 0.5 değerleri bilgisizdi. H4'ün kalibre değerleriyle (çoğu "hayır" ~1) karşılaştırılınca, sınır testi "evet" çıksa bile H3'ü kazanılamaz kıldı. Sentetik bir sınır adayı H4 sonucuyla bitti. İşlemsel kalıntı, sınır dışında gürültü gibi davranır; bu yüzden H4'ün özelliklerini taşıması doğaldır. H3'ü H4'ten ayıran tek test sınır testidir; bu tasarımın amacıydı.
