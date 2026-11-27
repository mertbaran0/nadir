# 44. Dal — Fikir motoru: sonuçlar

Tarih: 21 Kasım 2026. Ön kayıt: `docs/superpowers/specs/2026-11-20-fikir-motoru-onkayit.md` (uygulama notuyla; ikisi de kapı
sonuçları görülmeden). Kod: `cekirdek/fikir.py`, `moduller/rf/sablonlar.py`, `gercek/fikir_motoru.py`. Koşular Colab'da
(12 çekirdek, 190 bölge). Ham çıktılar `data/fikir/p44/`, özet `data/fikir/ozet.json` (`araclar/p44_degerlendir.py`).

## Özet

| Kapı | Ölçülen | Eşik | Sonuç |
|---|---|---|---|
| F1 yanlış keşif (50 sıfır bölge) | 2/50 = 0.04 | ≤ 0.10 | **TUTTU** |
| F2 körleştirilmiş yeniden keşif (kural motoru, bütçe 2) | 40/80 = 0.50 (ters 0.95, trombon 0.80, dizi 0.20, ton 0.05) | ≥ 0.6 | **TUTMADI** |
| F3 kuralların değeri | kural 0.50, rastgele 2 şablon 0.49 | fark ≥ 0.15 | **TUTMADI** |
| F4 parazitte sınanamaz | 8/40 = 0.20 | ≤ 0.10 | **TUTMADI** |
| F5 korunum | en büyük 8.9e-16 | ≤ 1e-9 | **TUTTU** |

Kontrol (kitaplıktaki tür, bilinen): kural motoru 20/20 doğru şablonu kabul ettirdi.

F3'teki "rastgele seçim" ön kayıtta 1000 rastgele çekilişin ortalaması olarak tanımlıydı. Burada dört sınanabilir şablondan
ikili seçimlerin altısının tam ortalaması kullanıldı; bu, aynı büyüklüğün beklenen değeridir.

## Ne çalışıyor, ne çalışmıyor

**Motor kapısı ve şablon dilbilgisi çalışıyor.** Her bölgede dört sınanabilir şablonun dördü de sınandı. Betimleyici olarak
(sonradan; kapı değil), kabul edilenler arasından en büyük kazançlı şablon seçildiğinde, kitaplıkta olmayan gökyüzü
türlerinde doğru şablon bulundu:

| Tür | Doğru şablon | En büyük kazançlı kabul doğru | Bulunan parametre |
|---|---|---|---|
| ters | T1 (a < 0) | 20/20 | a ≈ −566 (gerçek −565) |
| ton | T2 | 17/20 | b ≈ 0.33 s/bant |
| trombon | T2 ya da T1 (a > 0) | 20/20 | — |
| dizi | T3 | 20/20 | P, eklenen periyotlarla uyumlu |
| bilinen (kontrol) | T1 (a > 0) | 20/20 | — |

Havuz: 77/80 = 0.96. Bu yaklaşımda sıfır bölgelerin 5/50'sinde (0.10) bir şablon kabul edildi. Ancak kabul eşiği bütçe 2 için
(α/2) kurulmuştu; dört şablonun hepsini sınamak dört karşılaştırmadır ve eşik α/4 = 0.0125 olmalıydı. Bu, 40 sıfır dünyayla
erişilemez (en küçük p 1/41 = 0.024). Bu yüzden bu tablo bir kapı sonucu değildir.

**Kural motoru çalışmıyor.** Kurallar, 42. dalın tahlil bulgularına dayanıyor ve bu bulgular güvenilir değil. Dizilerin
çoğunda "periyodik = yok" ve "dm_isareti = sıfır" çıktı; tonda T2'yi tetikleyecek desen (R bozuldu) nadiren göründü. Kural
motoru rastgele seçimden daha iyi değil (F3). Bu, 42. daldaki teşhis başarısızlığıyla (M3 = 0.20) aynı kökten geliyor:
dönüşüm parmak izi bulguları, alet arka planındaki anlık parazitlere karşı dayanıksız.

**Parazit (F4).** anlik_genis bölgelerinin 5/20'sinde, dar_ton bölgelerinin 3/20'sinde bir gökyüzü şablonu kabul edildi.
C ailesi bu parazitleri (dağılmamış anlık patlama, dar bant ton) koruduğu için, kazancı onlardan gelen bir şablonun boş
dünyalarda da benzer kazanç bulması beklenir. Kabuller büyük olasılıkla bu parazitlerin dağılmış şablonlara kısmen uymasından
geliyor (hipotez, sınanmadı).

## Sonuç

"Fikir = yürütülebilir şablon + boş dünya sınavı" yapısı doğru: sahte keşif düşük (F1 = 0.04), korunum tam, ve şablonların
hepsi sınandığında sistem hiç tanımadığı türleri doğru parametrelerle yeniden buluyor. Zayıf halka fikir **önceliklendirmesi**:
bulgulara dayanan kurallar işe yaramıyor. Bu, dil modeli kaynaklarının (44b) asıl sınanacağı yer.

## Sonraki adımlar (yeni ön kayıt gerekir)

1. **44c:** Bütçesiz tam sınama (dört şablon), α/4 eşiği için 80 sıfır dünya, kabul edilenler arasından en büyük kazanç
   seçimi. Yeni tohumlarla F1, F2 ve F4 yeniden sınanır.
2. **44b:** Açık model ve Claude API fikir kaynakları, aynı bölgelerde kural motoruyla yarışır (önceliklendirme değeri).
3. Parazitlere karşı: dağılmamış bileşeni (T1 a = 0) önce çıkarıp kalan üzerinde sınamak.

---

# 44c — Bütçesiz tam sınama: sonuçlar

Tarih: 23 Kasım 2026. Ön kayıt: `docs/superpowers/specs/2026-11-21-fikir-motoru-44c-onkayit.md` (ec389e1, sonuçlar
görülmeden). Kod: `gercek/fikir_motoru.py` (`bolge_isi_44c`, `bos_dunyalar_80`). Koşu: 105 bölge Colab'da, 85 bölge yerelde
(`araclar/yerel_44c.py`; sonuçlar tohumla belirlenir, iki ortam aynı işi üretir). Ham çıktılar `data/fikir/p44c/`, özet
`data/fikir/ozet_44c.json` (`araclar/p44c_degerlendir.py`).

| Kapı | Ölçülen | Eşik | Sonuç |
|---|---|---|---|
| G1 yanlış keşif (50 sıfır bölge) | 2/50 = 0.04 | ≤ 0.10 | **TUTTU** |
| G2 körleştirilmiş yeniden keşif (havuz) | 76/80 = 0.95 (ters 1.00, ton 0.95, trombon 0.95, dizi 0.90) | ≥ 0.8 | **TUTTU** |
| G3 parazitte kabul | 1/40 = 0.025 (anlik_genis 1/20, dar_ton 0/20) | ≤ 0.10 | **TUTTU** |
| G4 korunum | en büyük 8.9e-16 | ≤ 1e-9 | **TUTTU** |

Kontrol (bilinen): 20/20 T1. Karar dağılımı: sıfır bölgelerdeki iki yanlış kabul T3'tü; dizilerin 2/20'si "açıklanamadı"
kaldı (yanlış şablon seçilmedi); trombonun 1/20'sinde T3 seçildi; tonun 1/20'si açıklanamadı.

**Yorum.** 44'te betimleyici kalan sonuç (77/80) doğru çoklu karşılaştırma eşiği (α/4, 80 sıfır dünya) ve yeni tohumlarla
kapı olarak doğrulandı. Parazit kabulü 0.20'den 0.025'e indi; bunun nedeni büyük olasılıkla daha sıkı eşik (hipotez; eşik ve
dünya sayısı aynı anda değiştiği için ayrıştırılmadı). Motor, önceliklendirme olmadan, dört şablonluk bir dilbilgisi için
kalibre edilmiş biçimde çalışıyor. Sınır: bu, sentetik alette ve S/N 30'da; şablon sayısı arttıkça α/k ve gereken sıfır
dünya sayısı büyür. Bu yüzden önceliklendirme (44b: dil modeli kaynakları) şablon kitaplığı büyüdüğünde anlam kazanır.

---

# 44b — Fikir kaynakları ve önceliklendirme: sonuçlar

Tarih: 24 Kasım 2026. Ön kayıt: `docs/superpowers/specs/2026-11-23-fikir-motoru-44b-onkayit.md` (b5d9879, sonuçlar
görülmeden; uygulama notu: Qwen2.5-7B-Instruct, 4-bit NF4, açgözlü). Bütçe 2 şablon, eşik α/2, 80 sıfır dünya, 190 bölge
(tohumlar 48000–48719). Kaynaklar: K0 rastgele (altı ikilinin ortalaması), K1 kural motoru, K2 ham kazanç sırası, K3 açık dil
modeli (Colab; tür bilgisi yok, bölge numaraları karıştırılmış). Özet `data/fikir/ozet_44b.json`
(`python araclar/p44b_degerlendir.py data/fikir/p44b`).

| Kapı | Ölçülen | Eşik | Sonuç |
|---|---|---|---|
| B1 önceliklendirme değeri | K2 0.9875; K2 − K0 = 0.49 | ≥ 0.8 ve ≥ 0.15 | **TUTTU** |
| B2 sıfırda kabul (K2) | 0.06 | ≤ 0.10 | **TUTTU** |
| B3 parazitte kabul (K2) | 0.05 | ≤ 0.10 | **TUTTU** |
| B4 dil modeli değeri | K3 0.9625; K3 − K0 = 0.46 | ≥ 0.15 | **TUTTU** |
| B5 geçerli cevap | 190/190 = 1.00 | ≥ 0.9 | **TUTTU** |
| B6 korunum | 8.9e-16 | ≤ 1e-9 | **TUTTU** |

Betimleyici (tür başına havuz doğruluğu; ters / ton / trombon / dizi):

| Kaynak | Havuz | ters | ton | trombon | dizi | sıfırda kabul | parazitte kabul |
|---|---|---|---|---|---|---|---|
| K0 rastgele | 0.498 | 0.50 | 0.48 | 0.52 | 0.50 | 0.047 | 0.025 |
| K1 kural | 0.563 | 0.95 | 0.15 | 1.00 | 0.15 | 0.04 | 0.00 |
| K2 kazanç | 0.988 | 1.00 | 0.95 | 1.00 | 1.00 | 0.06 | 0.05 |
| K3 dil modeli | 0.963 | 1.00 | 0.95 | 0.90 | 1.00 | 0.04 | 0.05 |

K3 − K2 = −0.025. Dil modelinin seçimi kazanç sırasıyla aynı küme 0.46, aynı sıra 0.34, ilk seçim aynı 0.70 (ön kayıtta
olmayan ek betimleme). Bilinen (kontrol) tüm kaynaklarda 1.00 (K0 0.50).

**Yorum.** Bütçe kısıtı altında önceliklendirme çok değerli (rastgele 0.50 → 0.99); bunu sağlayan şey ham uydurma kazancı.
Dil modeli kapıyı geçti ve cevap arayüzü sorunsuz; ancak kazanç sırasından iyi değil (0.96 vs 0.99). Seçimleri kazanç
sırasını kopyalamıyor (kümede %46 örtüşme) ama doğruluğu ondan gelmiyor gibi: ikinci seçimi farklı olsa da ilk seçimin
%70'i aynı ve bütçe 2 olduğu için çoğu bölgede doğru şablon iki seçimden birinde kalıyor. Dil modelinin haritadan ek bilgi
çıkardığına dair kanıt yok (hipotez değil, sınırlama). Kural motorunun ton ve dizide zayıflığı (0.15) 44'teki bulguyu
yineliyor. Sınır: sentetik alet, S/N 30, 4 şablon; dil modelinin değeri kitaplık büyüyüp kazançlar belirsizleştiğinde ayrıca
sınanmalı. Dil modeli fiziksel kanıt üretmez; her kabul motor kapısından geldi.

