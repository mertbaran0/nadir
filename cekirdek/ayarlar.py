"""Başlangıç eşikleri ve toleranslar — tek yerde.
Hepsi KEYFİ başlangıç değerleridir ve sentetik veriyle KALİBRE EDİLECEKTİR; kalibrasyondan önce "doğru" sayılmaz.
Bağlı: hiçbir şey (çekirdeğin diğer dosyaları bunu okur).
"""

# Tanı yarışması (kayit_defteri): en yüksek skor bu eşiğin altındaysa "bilinmiyor". Keyfi, kalibre edilecek.
RECOGNITION_THRESHOLD = 0.5
# İlk iki skor arasındaki fark bundan küçükse beraberlik → "bilinmiyor". Keyfi, kalibre edilecek.
TIE_MARGIN = 0.1

# Döngü bütçesi: bir katmandaki en fazla deneme sayısı. Keyfi, kalibre edilecek.
BUDGET = 50

# Korunum: max|orijinal − yeniden birleştirme| ≤ CONSERVATION_RTOL × max|orijinal|. float64 için seçildi.
CONSERVATION_RTOL = 1e-10
# Aşırı çıkarma: kalıntının gürültüsü en fazla bu oranda artabilir. Keyfi, kalibre edilecek.
NOISE_INCREASE_TOL = 0.05
# Aşırı çıkarma: kalıntı ile çıkarılan bileşen arasındaki korelasyon bundan küçükse "ters iz" var. Keyfi, kalibre edilecek.
ANTICORR_THRESHOLD = -0.3

# Kovalar: güven bantları. Keyfi, kalibre edilecek.
HIGH_CONFIDENCE = 0.80
MEDIUM_CONFIDENCE = 0.50

# "Kalıntı gürültü mü?" testi için sigma alt sınırı. Keyfi, kalibre edilecek.
NOISE_SIGMA_MIN = 5.0

# Python ↔ MATLAB çapraz doğrulama toleransı. Başlangıç değeri, kalibre edilecek.
CROSS_LANG_TOL = 1e-7
