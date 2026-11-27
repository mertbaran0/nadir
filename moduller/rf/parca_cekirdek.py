"""B1 — tek hat: gerçek veride kanıtlanmış RF zinciri (SVD prizma zemini + çok adaylı tek darbe araması) çekirdek döngüsünün
(cekirdek.dongu) ayrıştırıcıları olarak. Böylece NADİR her parçada çekirdeğin korunum denetimini, BİLİNMİYOR yarışını ve
kovalarını kullanır. Adaylar temizlenmiş parçada TEK bir aramayla bulunur (NADİR / taramayla aynı) ve S/N sırasıyla birer
bileşen olarak çıkarılır; hiçbir aday atılmaz. Bağlı: cekirdek (dongu, puanlayici, zarf), moduller.rf (modul, arama, imzalar),
gercek.hizli_pencere (eşdeğer Gram SVD), gercek.tarama (dm_listesi).
"""
from __future__ import annotations

import numpy as np

from cekirdek.modul_arayuzu import Component, Decomposer, Provenance
from cekirdek.zarf import payload_digest
from moduller.rf.imzalar import RFImza
from moduller.rf.modul import RFModule

DM_ARALIK = (450.0, 650.0)


def _ozet(x) -> str:
    return payload_digest(np.ascontiguousarray(np.asarray(x, dtype=np.float64)))


class SvdZemin(Decomposer):
    """Ortak zemin (Marchenko–Pastur üstü SVD kipleri); taramadaki gibi parçaya BİR kez uygulanır."""
    name = "svd_zemin"
    scope = "global"

    def __init__(self, geo):
        self.geo = geo
        self.kullanildi = False
        self._son: tuple | None = None

    def _b(self, x):
        from gercek.hizli_pencere import svd_prizma_gram
        a = _ozet(x)
        if not (self._son and self._son[0] == a):
            self._son = (a, *svd_prizma_gram(np.asarray(x, np.float64), self.geo, kip_say=True))
        return self._son[1], self._son[2]

    def applicable(self, residual):
        if self.kullanildi:
            return False, "zemin zaten ayrıldı"
        _, k = self._b(residual)
        return k > 0, f"{k} zemin kipi"

    def extract(self, residual, params):
        b, k = self._b(residual)
        self.kullanildi = True
        return Component(params={"kip": int(k)}, provenance=Provenance(self.name, 0, 0, None), data=b)


class AdayDarbe(Decomposer):
    """Temizlenmiş parçada tek arama (moduller.rf.arama.aday_ara); adaylar S/N sırasıyla birer parametrik bileşen olarak
    çıkarılır (kanal başına genlik = izdeki ortalama). Kalan adaylar, kalıntının özetiyle eşlenmiş önbellekte tutulur."""
    name = "aday_darbe"
    scope = "global"

    def __init__(self, geo, m, esik, dm_aralik, z_ham=None, sinir_fn=None):
        self.geo, self.m, self.esik, self.dm_aralik = geo, np.asarray(m, bool), float(esik), dm_aralik
        self.z_ham, self.sinir_fn = z_ham, sinir_fn
        self._kalan: dict[str, list] = {}

    def _liste(self, x) -> list:
        from gercek.tarama import dm_listesi
        from moduller.rf.arama import aday_ara
        a = _ozet(x)
        if a not in self._kalan:
            t = np.where(self.m[:, None], np.asarray(x, np.float64), 0.0)
            bul = aday_ara(t, self.geo, dm_listesi(self.geo, self.m, self.dm_aralik), esik=self.esik, kanal_maske=self.m)
            self._kalan[a] = sorted(bul, key=lambda b: -b.snr)
        return self._kalan[a]

    def applicable(self, residual):
        n = len(self._liste(residual))
        return n > 0, f"{n} aday kaldı"

    def extract(self, residual, params):
        from moduller.rf.ayristiricilar.tek_darbe import _kaymalar
        x = np.asarray(residual, np.float64)
        b, *kalan = self._liste(x)
        n = x.shape[1]
        P = np.zeros_like(x)
        gen = np.zeros(x.shape[0])
        for c, k in enumerate(_kaymalar(b.dm, self.geo.f, self.geo.tsamp_s)):
            if not self.m[c]:
                continue
            a, e = max(b.t0_ornek + k, 0), min(b.t0_ornek + k + b.w_ornek, n)
            if e > a:
                gen[c] = float(x[c, a:e].mean())
                P[c, a:e] = gen[c]
        self._kalan[_ozet(x - P)] = kalan
        p = {"dm": float(b.dm), "t0_ornek": int(b.t0_ornek), "w_ornek": int(b.w_ornek), "snr": float(b.snr)}
        if self.z_ham is not None:      # B2: ayırıcı tanının kanıtları (ham parça + temizlenmiş kalıntı)
            from moduller.rf.tani import kanitlar_parca
            p.update(kanitlar_parca(self.z_ham, x, self.m, self.geo, b.dm, b.t0_ornek, b.w_ornek))
            p["sinir"] = bool(self.sinir_fn(b.t0_ornek)) if self.sinir_fn else False
        return Component(params=p, provenance=Provenance(self.name, 0, 0, None), data=P)


class RFParcaModulu(RFModule):
    """Tek bir normalleştirilmiş parça (kanal × örnek) için RF modülü: ayrıştırıcılar SvdZemin + AdayDarbe."""
    name = "rf_parca"

    def __init__(self, geo, m, esik=6.0, dm_aralik=DM_ARALIK, z_ham=None, sinir_fn=None):
        super().__init__()
        self.geometri = geo
        self._d = [SvdZemin(geo), AdayDarbe(geo, m, esik, dm_aralik, z_ham, sinir_fn)]

    def decomposers(self):
        return list(self._d)

    def signatures(self):
        from moduller.rf.tani import IMZA_ADLARI
        kaynak = {"arka_plan": "svd_zemin", "frb_tek_darbe": "aday_darbe"}
        return [RFImza(ad, kaynak.get(ad, "-")) for ad in IMZA_ADLARI]

    def kalinti_gurultu_mu(self, residual) -> bool:
        return not any(d.applicable(residual)[0] for d in self._d)

    def bilesen_onemi(self, component, residual) -> float:
        # Zemin ve adaylar kendi ölçütleriyle seçildi (MP eşiği; arama S/N ≥ eşik); ikinci bir önem eleği uygulanmaz.
        return float(component.params.get("snr", np.inf))


def kova_kisitla(kova: str, sertifika: dict | None) -> tuple[str, str]:
    """41. dal: kalibrasyon sertifikası "yok" ise K1/K2'ye terfi edilemez; aday K3'e iner ve nedeni döner."""
    from cekirdek.kalibrasyon_denetci import terfi_izni
    if sertifika is None or terfi_izni(sertifika) or kova not in ("K1_tanimli", "K2_yorumlandi_sinandi"):
        return kova, ""
    return "K3_yorumlandi_sinanmadi", f"kalibrasyon yok: {kova} → K3"


def parca_cekirdek(z, m, geo, esik: float = 6.0, dm_aralik=DM_ARALIK, puanlayici=None, sinir_fn=None,
                   sertifika: dict | None = None) -> dict:
    """Parçayı çekirdek döngüsünden geçirir. Dönüş: adaylar (S/N, DM, kova, BİLİNMİYOR dahil dağılım), zemin kip sayısı,
    korunum özeti, temizlenmiş parça (= ham − zemin), durma nedeni ve döngü sonucu."""
    from cekirdek.dongu import LoopConfig, run
    from cekirdek.puanlayici import RuleBasedScorer
    from cekirdek.zarf import Envelope, Identity
    z = np.asarray(z, np.float64)
    mod = RFParcaModulu(geo, m, esik, dm_aralik, z_ham=z, sinir_fn=sinir_fn)
    env = Envelope(z, Identity("parca", "", "", mod.name, mod.version))
    res = run(mod, env, puanlayici or RuleBasedScorer(), LoopConfig(budget=10_000))
    zemin = sum((c.materialize() for c in res.components if c.provenance.decomposer == "svd_zemin"), np.zeros_like(z))
    adaylar = []
    for cand in res.store.all():
        c = res.components[cand.component_index]
        if c.provenance.decomposer != "aday_darbe":
            continue
        kova, notu = kova_kisitla(cand.bucket.value, sertifika)
        a = {**dict(c.params), "kova": kova, "dagilim": dict(cand.distribution), "id": cand.id}
        if notu:
            a["kova_notu"] = notu
        from moduller.rf.tani import TaniPuanlayici, tani
        if isinstance(puanlayici, TaniPuanlayici):         # kartta gösterilecek tanı ayrıntısı (yapılan testler, karar)
            from moduller.rf.tani import tablo
            r = tani(a, puanlayici.kimlik, L=tablo(puanlayici.tablo_adi))
            from moduller.rf.tani import dislama_raporu
            a["tani"] = {"karar": r["karar"], "kesin": r["kesin"], "testler": r["testler"],
                         "sonsal": {k: round(float(v), 3) for k, v in r["sonsal"].items()},
                         "dislama": dislama_raporu(r, tablo(puanlayici.tablo_adi)),
                         "yapilan": [y["test"] for y in r["yapilan"]], "kalibre": puanlayici.kalibre,
                         "tablo": puanlayici.tablo_adi}
        adaylar.append(a)
    adaylar.sort(key=lambda a: -a["snr"])
    hata = float(np.max(np.abs(mod.combine(res.components, res.residual) - z))) if z.size else 0.0
    return {"adaylar": adaylar, "zemin_kip": int(sum(c.params.get("kip", 0) for c in res.components)),
            "korunum": {"gecti": hata < 1e-9, "en_buyuk_hata": hata}, "temiz": z - zemin,
            "durma": res.log.stop_reasons.get("global"), "sonuc": res,
            "kalibrasyon": None if sertifika is None else {k: sertifika.get(k) for k in ("durum", "esik", "hiz")}}
