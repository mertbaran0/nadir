# Ön kayıt — P3: temizleme kıyası (H2), triage (H3), rank duyarlılığı

Tarih: 23 Aralık 2026. P2 ve P2b sonuçları ve GREENBURST adayları görülmeden yazıldı. Süre ölçümü için bir parça koşulur; ekrana yalnız
süre ve silinen veri payı yazılır. Ortak kurallar: 2026-12-19-revizyon-onkayit.md. Kod: gercek/{temizleyiciler,p3_temizleme,p3_triyaj}.py.

## Ortak protokolden sapmalar (koşudan önce)
1. H2'nin rakibi iç doğrulama verisinde seçilmez. Low-rank, dört tek yöntemin HER BİRİNİ geçmek zorundadır (en büyük P alınır). Daha
   sıkıdır; pulsar dosyalarında kaynağın kendi darbeleri dünya eşiğini bozacağı için seçilmiştir.
2. Eşleştirme: zaman ±(50 ms + 3w) ve DM ±max(10, %10). DM koşulu, darbe anındaki ilgisiz bir parazitin bulma sayılmasını önler.
   Ayrıca darbeli S/N, aynı yerdeki darbesiz S/N'den en az 0.5 büyük olmalıdır.
3. Darbe, kanal başına ölçeklenmiş kayan noktalı veriye temizlemeden önce eklenir; 8 bite yeniden yuvarlama yapılmaz.
4. 800 darbe 99 parça x 3 yuva x 3 geçiş ızgarasına rastgele dağıtılır (yuva 5.33 s; art arda darbeler en az 0.6 s ayrık).

## Koşu
- Veri: GREENBURST, 99 parça x 16 s, 0.768 ms, 4096 kanal. Tohum 1901. Darbe dağılımı ortak protokol §5.
- Dokuz yöntem: ham, Zero-DM eşleşmiş süzgeç, IQRM, skewness-kurtosis (SK) süzgeci, SumThreshold, low-rank, IQRM+low-rank, low-rank+Zero-DM,
  IQRM+Zero-DM. IQRM, SK ve SumThreshold yayınlardan yeniden yazıldı, resmî kod değildir. SK, ortalanmış 8 bit veride dedektör
  özgürlük derecesi bilinmediğinden kanal dağılımına göre aykırılık arar. Ayarlar kodda sabittir ve bu veride değiştirilmez.
- Her yöntemin eşiği kendi C5 dünyalarından (1-3), çapraz: tek parçaların eşiği çift parçalardaki darbelere uygulanır ve tersi.
  Dünya, temizlenmiş veriden türetilir (low-rank ve Zero-DM için önce ya da sonra aynıdır; IQRM için değildir, bu bir varsayımdır).
- Nominal FAR 60/saat (birincil); 10, 30, 120, 300 ikincil. Fiziksel denetim: ileri verideki eşik üstü aday sayısı.

## Kararlar
- H2 destekler: low-rank bulma oranı dört tek yöntemin hepsinden büyük ve en büyük tek yönlü McNemar P'si Holm sonrası < 0.05.
- H3 destekler: triage, küresel eşikten çok darbe bulur; McNemar P Holm sonrası < 0.05. Veri: low-rank kolu, 60/saat, 8 s bloklar.
  Sınıf risk dünyalarından (P2b C5 1-4), bütçe 5-8'den, denetim FAR'ı 9-12'den. Bütçe dağılımı darbelerin bir yarısıyla öğrenilir,
  öteki yarısında sınanır (iki yön). Kararlılık: dünya rolleri üç düzende döndürülür; birincil karar ilk düzendir.
  Denetim FAR'ı triage'da küresel eşiğin 1.5 katını aşarsa kazanç "eşit FAR'da" diye yazılmaz.
- İkincil: birleşimlerle kıyas, yerel uyarlamalı eşik, S/N-genişlik-bant-DM-biçim dilimleri, sinyal yanlılığı (kalan akı, S/N, DM,
  genişlik), silinen veri, süre. Eşli fark aralıkları parça bootstrap'iyledir. İkincil P'ler Benjamini-Hochberg ile düzeltilir.
- Rank: 20 parçada özdeğer tayfı gerçek, beyaz ve kanal başına rastgele kaydırılmış veride Marchenko-Pastur kenarıyla kıyaslanır; kesme
  0.7-2.0 kat ve sabit rank 0-50 için kalan akı ve S/N ölçülür. Betimleyicidir, kesme bu sonuca göre değiştirilmez.
- P2b sonucu uyumsuz çıkarsa bu kıyaslar yine yayımlanır ama "eşit dünya FAR'ı" diye adlandırılır.
- FETCH bu koşuda yoktur; ikinci sınıflandırıcı kıyası ayrı ön kayıt ister.
