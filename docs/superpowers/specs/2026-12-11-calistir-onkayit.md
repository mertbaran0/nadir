# Ön kayıt — tek komutluk giriş noktası (`gercek/calistir.py`)

Tarih: 11 Aralık 2026. Çalıştırmadan önce yazıldı.

## Amaç

Bütün zinciri bir dosya kümesi üzerinde tek komutla çalıştırmak:
A0 (tanıma + kilit) → A1/A8 (kaynak bağlama, DM penceresi) → çekirdek döngüsü + tanı (ileri veri ve d25–d32 risk dünyaları)
→ parlak maske → A2 (parça sınıfları, donmuş 78 eşikleri) → kovalar ve son etiket → K4 adayları için A7/A10 (terfi) ve
A5 (fikir motoru). Yeni algoritma yoktur; bütün adımlar 76–81'in değiştirilmemiş işlevlerini çağırır.

## Farklar (bilerek)

- Parlak maske, 40. dalın eski dedektörü yerine çekirdeğin kendi ileri taramasından gelir (S/N ≥ 15, ±2 s). Yeni veride
  eski dedektör yoktur.
- Parça sınıfları oturumdaki dosyaların risk dünyalarından, oturum içinde sıralanarak hesaplanır.
- DM penceresi yoksa (kaynak tanınmadı) son etiket kör koldan (Y_S) gelir; varsa bilinen kaynak kolundan (Y_E).
- Eşikler Lovell'de kalibre edilmiştir; başka bir teleskopta rapor bunu açıkça yazar ve eşikleri "kalibre edilmemiş" sayar.

## Kabul denetimi (31 Lovell dosyası, ileri veri)

- C1: 31 dosyanın 31'i kabul, SHA-256 öncesi = sonrası.
- C2: Her dosyanın aday listesi (t_s, dm, snr, kova) 81. dalın ileri iş dosyasıyla özdeş.
- C3: Her ileri aday tam olarak bir son etiket alır; korunum hatası en çok 1e-10.
- C4: 24 sınama patlamasından Y_E ile bulunan 24, Y_S ile bulunan ≥ 22 (küresel eşiğin sayısı).
- Betimleyici: 81. dalın son etiketleriyle uyuşmayan aday sayısı (maske ve sınıf farkından beklenir) ayrıca yazılır.
