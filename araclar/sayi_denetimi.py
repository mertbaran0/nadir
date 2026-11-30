"""B4: makalede geçecek ana sayıların denetçisi. Her iddia, kaydedilmiş çıktı dosyasından yeniden okunur ve belgedeki değerle
karşılaştırılır; tutmayan ya da dosyası olmayan iddia listelenir. Ham veriden yeniden hesaplama için docs/yeniden-uretim.md.
Kullanım: python araclar/sayi_denetimi.py  (çıkış kodu 0 = hepsi tuttu). Bağlı: yalnız json ve data/ altındaki çıktılar.
"""
from __future__ import annotations

import json
import os
import sys

KOK = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def _m3():
    KITAPLIK = {"bilinen": "H-darbe", "dizi": "H-periyodik", "dar_ton": "H-dar-bant", "anlik_genis": "H-anlik-genis",
                "trombon": "H-civilti", "ton": "H-civilti"}         # gercek/kalinti_muayene.py ile aynı
    d = _j("kalinti", "M234.json")["m"]
    r = [(x["karar"] == H) for t, H in KITAPLIK.items() for x in d[t] if x["bulundu"]]
    return (sum(r), len(r))


def _on_kayit():
    sys.path.insert(0, KOK)
    from araclar.on_kayit_say import say
    with open(os.path.join(KOK, "docs", "makale", "on_kayit_kaydi.md"), encoding="utf-8") as f:
        d = say(f.read())
    return d["toplam"], d["X"]


def _j(*p):
    with open(os.path.join(KOK, "data", *p), encoding="utf-8") as f:
        return json.load(f)


# (dal, iddia, belge, okuyucu, beklenen)
IDDIALAR = [
    ("18", "Arecibo: katalog darbeleri bulunan (133'te)", "docs/sonuclar/derin_ag.md",
     lambda: len(_j("gercek", "derin_ag", "sonuc.json")["tam"]["bulunan"]), 119),
    ("21", "Ayırıcı tanı V1: G'de H1 payı", "docs/sonuclar/hipotez.md",
     lambda: round(_j("gercek", "derin_ag", "hipotez.json")["V1_G_H1"], 3), 0.933),
    ("28", "Lovell Ek 1: sınama darbeleri bulunan / toplam", "docs/sonuclar/lovell.md",
     lambda: (_j("lovell", "sonuc_ek1", "sonuc.json")["L1"]["bulunan"], _j("lovell", "sonuc_ek1", "sonuc.json")["L1"]["n_darbe"]), (19, 24)),
    ("33", "Lovell N3a: dört bilinmeyen tür S/N 60 (sınama)", "docs/sonuclar/bilinmeyen_lovell.md",
     lambda: _j("lovell", "pencere", "analiz_sinama.json")["ae"]["N3"]["bilinmeyen_nk"], 121),
    ("33", "Lovell N3c: ters süpürme dedektör / arama", "docs/sonuclar/bilinmeyen_lovell.md",
     lambda: (_j("lovell", "pencere", "analiz_sinama.json")["ae"]["N3c"]["nk"], _j("lovell", "pencere", "analiz_sinama.json")["ae"]["N3c"]["arama"]), (40, 1)),
    ("34", "Ayna arama: ters süpürme (sınama)", "docs/sonuclar/ayna_arama.md",
     lambda: _j("lovell", "pencere", "ayna.json")["sinama"]["ayna"], 40),
    ("37", "Lovell tanı T1: G'de H1 (çapraz)", "docs/sonuclar/lovell_tani.md",
     lambda: (round(_j("lovell", "tani", "sonuc.json")["T1"]["pay"], 3), _j("lovell", "tani", "sonuc.json")["T1"]["n"]), (1.0, 25)),
    ("37", "Lovell tanı T2: S'de H1 payı", "docs/sonuclar/lovell_tani.md",
     lambda: round(_j("lovell", "tani", "sonuc.json")["T2"]["pay"], 3), 0.165),
    ("40", "Lovell dondurulmuş Arecibo ağı K1: bulunan / toplam (sınama)", "docs/sonuclar/lovell_ag.md",
     lambda: (_j("lovell", "ag", "sonuc.json")["sinama"]["pA"]["K1"]["bulunan"], _j("lovell", "ag", "sonuc.json")["sinama"]["pA"]["K1"]["n"]), (24, 24)),
    ("40", "Lovell ağı K2: eşik / denetim dünyası eşik üstü", "docs/sonuclar/lovell_ag.md",
     lambda: (_j("lovell", "ag", "sonuc.json")["sinama"]["pA"]["K2"]["B_ustu"], _j("lovell", "ag", "sonuc.json")["sinama"]["pA"]["K2"]["C_ustu"]), (3, 8)),
    ("41", "Öz kalibrasyon S2: Lovell sertifika durumu / d25–d32 hızı kapsanıyor", "docs/sonuclar/oz_kalibrasyon.md",
     lambda: (_j("gercek", "oz_kalibrasyon", "S2.json")["sertifika"]["durum"], _j("gercek", "oz_kalibrasyon", "S2.json")["s2"]["kapsar"]),
     ("aralikli", True)),
    ("41", "Öz kalibrasyon S1: Arecibo sertifika durumu", "docs/sonuclar/oz_kalibrasyon.md",
     lambda: _j("gercek", "oz_kalibrasyon", "S1.json")["sertifika"]["durum"], "gecerli"),
    ("42", "Kalıntı muayenesi M3: teşhis doğruluğu (doğru / bulunan)", "docs/sonuclar/kalinti_muayenesi.md",
     lambda: _m3(), (19, 94)),
    ("43", "Periyodiklik P2: güç / P1: sıfırda genel p < 0.05 oranı", "docs/sonuclar/periyodiklik.md",
     lambda: (_j("periyodiklik", "ozet.json")["P2"]["oran"], _j("periyodiklik", "ozet.json")["P1"]["oran"]), (0.5, 0.09)),
    ("43b", "Periyodiklik 43b P2: güç / P1: sıfırda genel p < 0.05 oranı", "docs/sonuclar/periyodiklik.md",
     lambda: (_j("periyodiklik", "ozet_43b.json")["P2"]["oran"], _j("periyodiklik", "ozet_43b.json")["P1"]["oran"]), (0.57, 0.175)),
    ("44", "Fikir motoru F1 sıfırda kabul / F2 yeniden keşif", "docs/sonuclar/fikir_motoru.md",
     lambda: (_j("fikir", "ozet.json")["F1"]["oran"], _j("fikir", "ozet.json")["F2"]["oran"]), (0.04, 0.5)),
    ("44c", "Fikir motoru 44c G2 tam sınama doğruluğu / G1 sıfırda kabul", "docs/sonuclar/fikir_motoru.md",
     lambda: (_j("fikir", "ozet_44c.json")["G2"]["oran"], _j("fikir", "ozet_44c.json")["G1"]["oran"]), (0.95, 0.04)),
    ("44b", "Fikir motoru 44b B4 dil modeli havuz doğruluğu / B2 sıfırda kabul", "docs/sonuclar/fikir_motoru.md",
     lambda: (_j("fikir", "ozet_44b.json")["K3"]["dogru_havuz"], _j("fikir", "ozet_44b.json")["B2"]["oran"]), (0.9625, 0.06)),
    ("45", "Katalog bağlama K3 rastlantı: toplam E0 / toplam eşleşme", "docs/sonuclar/katalog_profil.md",
     lambda: (round(_j("katalog", "ozet.json")["K3"]["E0_toplam"], 1), _j("katalog", "ozet.json")["K3"]["gozlenen_toplam"]),
     (62.7, 1229)),
    ("46a", "Kova FDR Q3 güç / Q4 doğru şablon", "docs/sonuclar/kovalar_terfi.md",
     lambda: (round(_j("fikir", "ozet_46a.json")["Q3"]["guc"], 3), round(_j("fikir", "ozet_46a.json")["Q4"]["dogru"], 3)),
     (0.873, 0.989)),
    ("46b", "Terfi P3: B gülümsemede / sıfırda T5 kabulü", "docs/sonuclar/kovalar_terfi.md",
     lambda: (_j("terfi", "ozet.json")["P3"]["gulumseme"], _j("terfi", "ozet.json")["P3"]["sifir"]), (0.75, 0.05)),
    ("47a", "Zaman değişimi Z4 doğru biçim / Z1 genel sıfır", "docs/sonuclar/zaman_degisim.md",
     lambda: (round(_j("zaman", "ozet.json")["Z4"]["dogru"], 3), _j("zaman", "ozet.json")["Z1"]["oran"]), (0.554, 0.1)),
    ("47c", "Işık eğrisi C2 sönüm p / C4 korunum tuttu", "docs/sonuclar/zaman_degisim.md",
     lambda: (_j("isik", "ozet.json")["C2"]["p"], _j("isik", "ozet.json")["C4"]["tuttu"]), (0.387, True)),
    ("47b", "BL V3 enjeksiyon saptama / V2 dışarıda red", "docs/sonuclar/zaman_degisim.md",
     lambda: (_j("bl_sonuc", "ozet.json")["V3"]["oran"], _j("bl_sonuc", "ozet.json")["V2"]["disarida_red"]), (0.0, 0)),
    ("48", "Grup içi tau: BL V3 enjeksiyon / Lovell beliren saptama", "docs/sonuclar/zaman_degisim.md",
     lambda: (_j("bl_sonuc", "ozet_ic.json")["V3"]["oran"], _j("zaman", "ozet_ic.json")["Z5"]["beliren"]["tespit"]), (1.0, 0.95)),
    ("49", "Olay: E1 sıfırda red / kör KIC 3542116 işaretli çeyrekler", "docs/sonuclar/zaman_degisim.md",
     lambda: (_j("olay", "ozet_sentetik.json")["E1"]["oran"], tuple(_j("olay", "yildiz_kepler_3542116.json")["isaretli"])),
     (0.097, (1, 8, 10, 12, 13))),
    ("49b", "Olay kalibrasyonu: F1 sıfırda red 0.05 / 0.01", "docs/sonuclar/zaman_degisim.md",
     lambda: (_j("olay", "ozet_sentetik_49b.json")["E1"]["oran"], _j("olay", "ozet_sentetik_49b.json")["E1"]["oran_001"]),
     (0.033, 0.009)),
    ("48b", "Seviye: H1 saptama / doğru sınıf", "docs/sonuclar/zaman_degisim.md",
     lambda: (_j("zaman", "ozet_48b.json")["H"]["H1"]["tespit"], round(_j("zaman", "ozet_48b.json")["H"]["H1"]["sinif"], 2)),
     (0.71, 0.93)),
    ("48c", "Yürüyüş: Y1 bilinmiyor sonrası / Y2 düşüş", "docs/sonuclar/zaman_degisim.md",
     lambda: (round(_j("zaman", "ozet_48c.json")["Y1"]["bilinmiyor_sonra"], 3), round(_j("zaman", "ozet_48c.json")["Y2"]["dusus"], 3)),
     (0.521, 0.03)),
    ("43c", "Periyodiklik: P1 yanlış alarm / P2 güç", "docs/sonuclar/periyodiklik.md",
     lambda: (_j("periyodiklik", "ozet_43c.json")["P1"]["oran"], _j("periyodiklik", "ozet_43c.json")["P2"]["oran"]), (0.05, 0.5)),
    ("56", "Yönetici: Y2 yönetici / küresel katalog", "docs/sonuclar/yonetici.md",
     lambda: (_j("yonetici", "ozet_56.json")["Y2"]["yonetici"], _j("yonetici", "ozet_56.json")["Y2"]["kuresel"]), (110, 105)),
    ("57", "Periyodiklik Kepler: K1 doğru / n", "docs/sonuclar/periyodiklik.md",
     lambda: (_j("periyodiklik", "ozet_57.json")["K1"]["dogru"], _j("periyodiklik", "ozet_57.json")["K1"]["n"]), (12, 12)),
    ("62", "F1 CNN sertifikası: G1 cetvel uyumsuz / k (tümü) / yazma kuralı", "docs/sonuclar/oz_kalibrasyon.md",
     lambda: (_j("gercek", "oz_kalibrasyon", "F1_cnn.json")["G1"], _j("gercek", "oz_kalibrasyon", "F1_cnn.json")["cetvel"]["i"]["k"],
              _j("gercek", "oz_kalibrasyon", "F1_cnn.json")["yazma_kurali"]), ("TUTTU", 8, "yalniz_i_ii")),
    ("63", "F6 yalnız-DM: Lovell S b, c / L1", "docs/sonuclar/lovell_tani.md",
     lambda: (_j("tani_dm", "F6.json")["lovell"]["S"]["b"], _j("tani_dm", "F6.json")["lovell"]["S"]["c"], _j("tani_dm", "F6.json")["L1"]),
     (0, 0, "TUTMADI")),
    ("64", "F2 Lovell sızıntı: C / R (S/N 8+15)", "docs/sonuclar/oz_kalibrasyon.md",
     lambda: (_j("lovell", "sizinti", "ozet.json")["kapilar"]["K1"]["sayim"], _j("lovell", "sizinti", "ozet.json")["kapilar"]["K2"]["sayim"]),
     (0, 0)),
    ("65", "F5 kontrol yıldızları: Y1 P ≤ 0.05 sayısı / n", "docs/sonuclar/zaman_degisim.md",
     lambda: (_j("f5", "sonuc.json")["Y1"]["sayim"], _j("f5", "sonuc.json")["Y1"]["n"]), (2, 20)),
    ("66", "C3 blok yeniden örnekleme: C3a / C3b", "docs/sonuclar/sifir_dunyalar.md",
     lambda: (_j("blok_yeniden", "sonuc.json")["C3a"], _j("blok_yeniden", "sonuc.json")["C3b"]), ("TUTTU", "TUTTU")),
    ("67", "E4 yayımlanan ağırlıklar: bulunan / ortak / S5", "docs/sonuclar/derin_ag.md",
     lambda: (_j("gercek", "derin_ag", "e4.json")["bulunan"], _j("gercek", "derin_ag", "e4.json")["ortak"],
              _j("gercek", "derin_ag", "e4.json")["S5"]["karar"]), (120, 117, "TUTTU")),
    ("70", "F4 standart araçlar (sınama): FETCH / Heimdall+FETCH bulunan, yalnız standart, S1, S2", "docs/sonuclar/standart_araclar.md",
     lambda: (_j("f4", "sonuc.json")["F4a"]["sinama"]["bulunan"], _j("f4", "sonuc.json")["F4b"]["sinama"]["bulunan"],
              _j("f4", "sonuc.json")["F4a"]["sinama"]["yalniz_fetch"] + _j("f4", "sonuc.json")["F4b"]["sinama"]["yalniz_heimdall_fetch"],
              _j("f4", "sonuc.json")["S1"], _j("f4", "sonuc.json")["S2"]), (17, 13, 0, "TUTTU", "TUTTU")),
    ("72", "Taze dünyalarda eşit yanlış alarm: N / S / F_a / H_a bulunan; K1–K4; G1–G3", "docs/sonuclar/standart_araclar.md",
     lambda: tuple(_j("standart72", "sonuc.json")["yontem"][m]["sinama"]["bulunan"] for m in ("N", "S", "F_a", "H_a"))
     + tuple(_j("standart72", "sonuc.json")["kapilar"][g]["karar"] for g in ("K1", "K2", "K3", "K4", "G1", "G2", "G3")),
     (19, 22, 16, 23, "TUTTU", "TUTTU", "TUTTU", "TUTTU", "TUTMADI", "TUTMADI", "TUTMADI")),
    ("73", "GBT 4–8 GHz kör test: S eşiği / K1 / K2 / A0", "docs/sonuclar/bl_cband.md",
     lambda: (round(_j("bl73", "esikler.json")["S"]["esik"], 2), _j("bl73", "esikler.json")["K1"], _j("bl73", "esikler.json")["K2"],
              _j("bl73", "sonuc.json")["A0"]["karar"]), (6.1, "TUTTU", "TUTTU", "TUTMADI")),
    ("74", "İşlem merdiveni: L0 / L1 / L2 / L3 / Ft bulunan; R0, M1–M4", "docs/sonuclar/merdiven.md",
     lambda: tuple(_j("merdiven74", "a_sonuc.json")["yontem"][m]["bulunan"] for m in ("L0", "L1", "L2", "L3", "Ft"))
     + (_j("merdiven74", "a_sonuc.json")["R0"]["karar"],)
     + tuple(_j("merdiven74", "a_sonuc.json")[g]["karar"] for g in ("M1", "M2", "M3", "M4")),
     (13, 14, 11, 23, 18, "TUTTU", "TUTMADI", "TUTMADI", "TUTTU", "TUTMADI")),
    ("73e", "Erratum (sonradan): gün eklenince taramada / eşleşen; ATel eşik üstü; Zhang saniye düzeltilmiş eşik üstü", "docs/sonuclar/bl_cband.md",
     lambda: (_j("bl73", "sonradan.json")["mjd_gun_eklenerek"]["taramada"], _j("bl73", "sonradan.json")["mjd_gun_eklenerek"]["her_SN"],
              _j("bl73", "sonradan.json")["atel"]["S_esik"], _j("bl73", "sonradan.json")["zhang_saniye"]["duz_S_esik"]), (6, 0, 15, 26)),
    ("73g", "Keşif makalesi (Gajjar 2018) 21 darbe: her S/N / eşik üstü / ağ eşiği; ATel ayrı aday", "docs/sonuclar/bl_cband.md",
     lambda: (_j("bl73", "sonradan.json")["gajjar2018"]["her_SN"], _j("bl73", "sonradan.json")["gajjar2018"]["S_esik"],
              _j("bl73", "sonradan.json")["gajjar2018"]["N_esik"], _j("bl73", "sonradan.json")["atel"]["ayri_aday"]), (19, 18, 19, 14)),
    ("74e", "Negatif DM (erratum, ileri zaman): P1 / P2 eşik üstü", "docs/sonuclar/merdiven.md",
     lambda: (_j("merdiven74", "b_sonuc.json")["P1"]["R_ustu"], _j("merdiven74", "b_sonuc.json")["P2"]["R_ustu"]), (0, 0)),
    ("74s", "Merdiven sınıflandırıcısız (sonradan): L0–L3 adaylı darbe", "docs/sonuclar/merdiven.md",
     lambda: tuple(_j("merdiven74", "sonradan.json")[b]["adayli"] for b in ("L0", "L1", "L2", "L3")), (20, 21, 22, 24)),
    ("72s", "Eşik altkümesi (sonradan): ağ ortanca / 24 alan altküme sayısı", "docs/sonuclar/merdiven.md",
     lambda: (_j("standart72", "esik_altkume.json")["N"]["ortanca"], _j("standart72", "esik_altkume.json")["N"]["dagilim"]["24"]), (19.0, 934)),
    ("—", "Ön kayıt kaydı: kapı / tutmadı", "docs/makale/on_kayit_kaydi.md", lambda: _on_kayit(), (194, 55)),
]


def denetle() -> list[dict]:
    out = []
    for dal, iddia, belge, oku, bek in IDDIALAR:
        try:
            v = oku()
            v = tuple(v) if isinstance(v, list) else v
            durum = "tamam" if v == bek else "FARKLI"
        except FileNotFoundError as e:
            v, durum = f"dosya yok: {os.path.basename(e.filename or '')}", "EKSIK"
        out.append({"dal": dal, "iddia": iddia, "belge": belge, "deger": v, "beklenen": bek, "durum": durum})
    return out


if __name__ == "__main__":
    r = denetle()
    for x in r:
        print(f"[{x['durum']:6}] {x['dal']:>3}. dal  {x['iddia']}: {x['deger']} (belge: {x['beklenen']})")
    sys.exit(0 if all(x["durum"] == "tamam" for x in r) else 1)
