# 44b. Dal — Fikir motoru: önceliklendirme ve dil modeli fikir kaynağı (ön kayıt)

Tarih: 23 Kasım 2026. **44 ve 44c'nin sonuçları görüldükten sonra, 44b'nin hiçbir sonucu görülmeden yazıldı.**
Önceki: `2026-11-20-fikir-motoru-onkayit.md`, `2026-11-21-fikir-motoru-44c-onkayit.md`, `docs/sonuclar/fikir_motoru.md`.

## Soru

44c, dört şablonun hepsi sınandığında motorun kalibre çalıştığını gösterdi. Şablon kitaplığı büyüdükçe hepsini sınamak
pahalılaşır (α/k küçülür, gereken sıfır dünya sayısı büyür). Bütçe 2 iken hangi fikir kaynağı doğru şablonu ilk ikiye koyar?

## Fikir kaynakları (her biri bölge başına 4 sınanabilir şablondan 2'sini seçer)

- **K0 rastgele:** altı ikili seçimin tam ortalaması.
- **K1 kural motoru:** 44'teki `kural_motoru` (tahlil bulguları); betimleyici (44'te F3 tutmadı).
- **K2 kazanç sırası:** dört şablon veriye uydurulur (sıfır dünya yok); ham veri kazancı en büyük iki şablon seçilir.
  Maliyet: 4 uydurma; tam sınamanın 4 × 81 uydurmasına karşı.
- **K3 açık dil modeli:** Colab'da Qwen2.5-3B-Instruct (açgözlü kod çözme, tohum sabit). Görür: şablon dilbilgisi, bölgenin
  metin haritası (`moduller/rf/metin_ozet.py`, 16 bant × 64 zaman hücresi) ve dört uydurmanın ham kazancı + parametreleri.
  Görmez: tür, sıfır dünya p'leri. Bölge kimlikleri karıştırılmış, anlamsız numaralardır.
- **(K4 Claude API):** yalnız kullanıcı anahtar verirse, betimleyici; koşulmazsa "koşulmadı" yazılır.

Tasarım aşaması gözlemi (kapı değil): metin haritasında ton ve parazitler görünüyor; S/N 30'luk dağılmış süpürmeler ve
diziler kanal başına ≈ 2σ olduğu için harita gürültüsünde kalıyor. Bu yüzden K3'e uydurma kazançları da verilir.

## Karar kuralı (bütçe 2)

Seçilen iki şablon, 44c'deki gibi C ailesinin 80 dünyasıyla sınanır; kabul p ≤ α/2 = 0.025. Karar şablonu: kabul edilen
seçilenler arasında en büyük kazançlı; yoksa "açıklanamadı". Doğru şablon eşlemesi 44'teki gibi. Her bölgede dört şablonun
80-dünya p'si hesaplanır; her kaynağın kararı aynı p'lerden okunur (kaynaklar aynı bölgelerde yarışır).

## Kapılar

- Tohumlar: sıfır 48000–48049; eklemeler 48100 + 100·tür_sırası + i (i = 0…19); tür sırası 44'teki gibi. S/N 30.
- **B1 (önceliklendirme değeri):** K2'nin ters, ton, trombon, dizi havuzunda (80) karar doğruluğu ≥ 0.8 **ve** K2 − K0 ≥ 0.15.
- **B2 (yanlış keşif):** K2 ile 50 sıfır bölgede kabul oranı ≤ 0.10.
- **B3 (parazit):** K2 ile anlik_genis + dar_ton (40) bölgelerinde kabul oranı ≤ 0.10.
- **B4 (dil modelinin değeri):** K3 havuz doğruluğu − K0 ≥ 0.15.
- **B5 (arayüz):** K3 cevaplarının geçerli (dilbilgisinde, ayrıştırılabilir, en fazla 2 şablon) olma oranı ≥ 0.9. Geçersiz
  cevap o bölgede "seçim yok" sayılır (karar: açıklanamadı).
- **B6 (korunum):** tüm uydurmalarda ≤ 1e-9.
- Betimleyici: K1; K3 − K2 farkı; bilinen (kontrol); tür başına doğruluk.

## Raporlama

Tutmayan kapılar olduğu gibi yazılır. Dil modelinin önerisi bir hipotezdir; kabul yalnız motor kapısından gelir.

## Uygulama notu (23 Kasım 2026, hiçbir 44b sonucu görülmeden)

K3'ün modeli Qwen2.5-3B-Instruct yerine **Qwen2.5-7B-Instruct** (4-bit NF4, bitsandbytes; açgözlü kod çözme) olur. Neden:
3B modelin sayı tablosu okuma gücü zayıf; 7B, T4 GPU'ya 4-bit ile sığıyor. Kapılar ve eşikler değişmez.
