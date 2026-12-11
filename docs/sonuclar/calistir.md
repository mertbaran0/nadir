# Tek komutluk giriş noktası — kabul denetimi (11 Aralık 2026)

Ön kayıt: `docs/superpowers/specs/2026-12-11-calistir-onkayit.md` (commit 7022a4f, çalıştırmadan önce).
Komut: `py -I -X utf8 gercek/calistir.py data/lovell/acik --cikti data/calistir_lovell --isci 6` (22:58'den önce başladı,
yaklaşık 1,5 saat). Denetim: `py -I -X utf8 gercek/calistir_denetim.py`.

| Kapı | Sonuç | Karar |
|---|---|---|
| C1 kilit | 31/31 kabul, 31/31 SHA-256 değişmedi | TUTTU |
| C2 aday listesi | 31 dosyanın hepsi 81. dalla özdeş | TUTTU |
| C3 tek etiket, korunum | 46 aday, her biri tek etiket; en büyük korunum hatası 1.4e-14 | TUTTU |
| C4 24 patlama | Y_E 24, Y_S 24 (küresel eşik 22) | TUTTU |

Betimleyici: 46 adayın 46'sı 81. dalla aynı son etiketi aldı. Parlak maske çekirdeğin kendi taramasından ve parça sınıfları
oturum içinden hesaplandığı hâlde fark çıkmadı. Tek K4 adayı (lovell_005, t = 52.81 s) 81. dalınkiyle aynıdır; terfi
önerisi yok, fikir motoru hiçbir şablonu kabul etmedi.
