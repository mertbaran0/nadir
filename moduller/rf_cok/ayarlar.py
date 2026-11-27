"""Çok hüzmeli RF modülü eşikleri — hepsi KEYFİ, kalibre edilecek.
Bağlı: hiçbir şey.
"""

ACI_MIN_DERECE = 5.0           # g ile G(θ) arasındaki açı bundan küçükse ayrıştırılamaz
KOSUL_MAX = 30.0               # birim sütunlu [g, G] koşul sayısı üst sınırı
KAZANC_SIGMA = 5.0             # kazanç kestirimi: hüzme ortancasında güçlü ortak örnek eşiği
GOK_SNR = 7.0                  # gök adayı tespit eşiği
THETA_IZGARA_ADIM_DERECE = 0.02  # kaynak konumu uydurma ızgarası adımı
