# Ön kayıt — P2b: H1, sıfır dünya FAR'ı ile boş gökyüzü FAR'ı (GREENBURST)

Tarih: 23 Aralık 2026. GREENBURST örnekleri işlenmeden yazıldı (yalnız dosya başlıkları görüldü). Süre ölçümü için bir parça
koşulur, aday sayısı okunmaz. Ortak kurallar ve H1 karar ölçütü: 2026-12-19-revizyon-onkayit.md.

- Veri: Zenodo 24848476, 3 dosya, 4096 kanal, 0.256 ms. Zamanda 3 örnek ortalanır (0.768 ms), kanal birleştirilmez.
- Parça: 16 s + DM 2000 süpürmesi kadar örtüşme; aday, başlangıcının düştüğü parçaya aittir. Kanal başına medyan/MAD.
- Hat: gercek/hizli_ara.py (Gram low-rank, Marchenko-Pastur kesmesi; DM 20-2000; S/N >= 6). Yalnız S/N kuralı.
- Kontroller: ileri veri (birincil fiziksel null: veri sahipleri parlak darbe olmadığını bildiriyor), C5 dünyaları 1-12
  (birincil), C16 dünyaları 1-4 ve negatif DM (R) ikincil. C5 seçimi P2 Lovell sonucundan bağımsız sabittir.
- Eşik: çift parçaların dünyalarından nominal 60/saat; sayım tek parçaların ileri verisinden; roller değişip toplanır.
  0.5 s içindeki adaylar tek olay. Parlak maske: ileri S/N >= 15, ±2 s; maske sürenin yarısını aşarsa FAR verilmez.
- Karar: gercek/guc_far.py; kümelenme = parça sayımlarının varyans/ortalaması (en az 1). uyumlu -> H1 desteklenir; uyumsuz ->
  desteklenmez; belirsiz -> gösterilemedi. Parça bootstrap'i (2000) duyarlılık denetimidir. 10, 30, 120/saat betimleyicidir.
- Uyarı: "parlak darbe yok" bildirimi sönük gerçek darbeyi dışlamaz; ileri fazlalık ya parazit ya da sönük kaynak demektir.
