"""RF alan modülü: radyo zaman-frekans verisini (.fil 8 bit ya da sentetik kayıpsız klasör) okur, çekirdeğe zaman ekseninde
blok yardımcıları, gürültü modeli, ayrıştırıcılar ve imzalar sağlar. Kanal 0 = en üst frekans.
Bağlı: cekirdek (zarf, modul_arayuzu), sentetik.sigproc (okuyucu), moduller.rf.*.
"""
from __future__ import annotations

import json
import os
from dataclasses import dataclass
from datetime import datetime

import numpy as np

from cekirdek.modul_arayuzu import Decomposer, Module, NoiseModel, Recognition, Signature
from cekirdek.zarf import payload_digest, Envelope, FieldStatus, Identity, LossEntry, MetaField, sha256_file
from moduller.rf.ortak import kanal_gurultusu
from sentetik.sigproc import fil_oku


@dataclass(frozen=True)
class RFGeometri:
    tsamp_s: float
    f_mhz: tuple[float, ...]

    @property
    def n_kanal(self) -> int:
        return len(self.f_mhz)

    @property
    def f(self) -> np.ndarray:
        return np.asarray(self.f_mhz, dtype=np.float64)


def _sentetik_mi(source: str) -> bool:
    return os.path.isdir(source) and all(os.path.isfile(os.path.join(source, f)) for f in ("veri.npz", "uretim.json"))


class RFModule(Module):
    name = "rf"
    version = "0.1.0"
    kind = "additive"

    def __init__(self) -> None:
        self.geometri: RFGeometri | None = None

    # 1–2. Tanı ve okuma
    def recognize(self, source: str) -> Recognition:
        if _sentetik_mi(source):
            with open(os.path.join(source, "uretim.json"), encoding="utf-8") as f:
                n = int((json.load(f)["ayar"].get("huzme") or {}).get("n", 1))
            if n > 1:  # çok hüzmeli: bu modül yalnız ilk hüzmeyi okuyabilir; rf_cok modülü daha uygun
                return Recognition(0.6, f"{n} hüzmeli klasör; yalnız ilk hüzme okunur")
            return Recognition(0.95, "sentetik vektör klasörü (veri.npz + uretim.json)")
        if source.endswith(".fil") and os.path.isfile(source):
            try:
                from moduller.rf.denetim import fil_bas_oku
                h, _, _ = fil_bas_oku(source, 0)     # yalnız başlık (büyük dosyayı okumaz; SIGPROC tam alan tablosu)
                if int(h.get("nbits", 8)) != 8 or int(h.get("nifs", 1)) != 1:
                    return Recognition(0.0, f"desteklenmeyen biçim: nbits={h.get('nbits')}, nifs={h.get('nifs')}")
                return Recognition(0.9, "SIGPROC filterbank başlığı geçerli")
            except Exception as e:
                return Recognition(0.0, f".fil okunamadı: {e}")
        return Recognition(0.0, "radyo zaman-frekans verisi değil")

    def read(self, source: str) -> Envelope:
        kayip: list[LossEntry] = []
        if _sentetik_mi(source):
            with open(os.path.join(source, "uretim.json"), encoding="utf-8") as f:
                u = json.load(f)
            o = u["ayar"]["olcek"]
            n_c = int(o["n_kanal"])
            foff = -(o["f_ust_mhz"] - o["f_alt_mhz"]) / n_c
            fch1 = o["f_ust_mhz"] + foff / 2
            tsamp = float(o["tsamp_s"])
            with np.load(os.path.join(source, "veri.npz")) as z:
                x = np.asarray(z["veri"][0], dtype=np.float64)
            kp = os.path.join(source, "katmanlar.npz")
            if os.path.isfile(kp):
                with np.load(kp) as z:
                    if "maske_kirpma" in z.files:
                        kayip.append(LossEntry("kirpma", "ADC doyması (üreteç)", z["maske_kirpma"][0]))
            kimlik_yolu = os.path.join(source, "veri.npz")
            kaynak = "uretim.json"
        else:
            h, u8 = fil_oku(source)
            if int(h.get("nbits", 8)) != 8 or int(h.get("nifs", 1)) != 1:
                raise ValueError(f"desteklenmeyen .fil: nbits={h.get('nbits')}, nifs={h.get('nifs')} (yalnız 8 bit, 1 IF)")
            n_c, foff, fch1, tsamp = int(h["nchans"]), float(h["foff"]), float(h["fch1"]), float(h["tsamp"])
            x = (u8.astype(np.float64) - 128.0) / 16.0
            if foff > 0:
                # Artan frekans sırası: kanal 0 = en üst frekans olacak biçimde çevir (sözleşme), kaydet
                x = x[::-1].copy()
                u8 = u8[::-1]
                fch1, foff = fch1 + foff * (n_c - 1), -foff
                kayip.append(LossEntry("kanal_cevirme", "dosya artan frekans sıralıydı; kanallar ters çevrildi", None))
            kayip.append(LossEntry("nicemleme", "8 bit; x = (u8 − 128)/16", None))
            kayip.append(LossEntry("doyma", "0 ya da 255 değerli örnekler (kesilmiş olabilir)", (u8 == 0) | (u8 == 255)))
            kimlik_yolu = source
            kaynak = "SIGPROC başlığı"
        self.geometri = RFGeometri(tsamp, tuple(float(fch1 + foff * i) for i in range(n_c)))
        meta = {
            "tsamp": MetaField(tsamp, FieldStatus.DOCUMENTED, kaynak),
            "fch1": MetaField(fch1, FieldStatus.DOCUMENTED, kaynak),
            "foff": MetaField(foff, FieldStatus.DOCUMENTED, kaynak),
            "nchans": MetaField(n_c, FieldStatus.DOCUMENTED, kaynak),
            "birim": MetaField(None, FieldStatus.UNKNOWN, "akı birimi kaydedilmemiş"),
        }
        ident = Identity(source, sha256_file(kimlik_yolu), datetime.now().isoformat(timespec="seconds"),
                         self.name, self.version)
        return Envelope(x, ident, meta, tuple(kayip))

    def ust_veri(self, source: str) -> dict:
        """Yalnız üst veri (büyük .fil'i belleğe almadan); read() ile aynı alanlar ve durumlar."""
        if _sentetik_mi(source):
            return dict(self.read(source).meta)
        from moduller.rf.denetim import fil_bas_oku
        h, _, _ = fil_bas_oku(source, 0)
        n_c, foff, fch1 = int(h["nchans"]), float(h["foff"]), float(h["fch1"])
        if foff > 0:
            fch1, foff = fch1 + foff * (n_c - 1), -foff
        k = "SIGPROC başlığı"
        return {"tsamp": MetaField(float(h["tsamp"]), FieldStatus.DOCUMENTED, k),
                "fch1": MetaField(fch1, FieldStatus.DOCUMENTED, k), "foff": MetaField(foff, FieldStatus.DOCUMENTED, k),
                "nchans": MetaField(n_c, FieldStatus.DOCUMENTED, k),
                "birim": MetaField(None, FieldStatus.UNKNOWN, "akı birimi kaydedilmemiş"),
                **({"source_name": MetaField(str(h["source_name"]), FieldStatus.DOCUMENTED, k)}
                   if h.get("source_name") else {})}   # 76. dal: A8'in kaynağı kataloğa bağlaması için

    def denetle(self, source: str) -> dict:
        """A0 tür profili (45. dal): başlık alanlarını ham veriyle denetler (moduller.rf.denetim). .fil'de okuyucu veriyi
        başlıktaki nchans ile biçimlendirir ve 8 bit varsayar; bu yüzden kanal sayısı bağımsız olarak bayt akışının
        katlanmasıyla, süre dosya boyutuyla (nsamples varsa) denetlenir."""
        from moduller.rf.denetim import fil_bas_oku, kanal_periyodu, rf_denetimleri
        if _sentetik_mi(source):
            with open(os.path.join(source, "uretim.json"), encoding="utf-8") as f:
                o = json.load(f)["ayar"]["olcek"]
            b = {"nchans": int(o["n_kanal"]), "tsamp": float(o["tsamp_s"])}
            if "sure_s" in o:
                b["sure_s"] = float(o["sure_s"])
            return rf_denetimleri(b, np.asarray(self.read(source).payload))
        h, ham, n_veri = fil_bas_oku(source)
        n_c, ts = int(h["nchans"]), float(h["tsamp"])
        out = {"nchans": kanal_periyodu(ham, n_c),
               "nbits": (None, "okuyucu 8 bit varsayıyor; bağımsız denetim yok")}
        if not (np.isfinite(ts) and ts > 0):
            out["tsamp"] = (False, f"tsamp {ts} pozitif değil")
        elif "nsamples" in h:
            ok = int(h["nsamples"]) * n_c == n_veri
            out["tsamp"] = (None, "süre bilgisi tsamp'tan bağımsız değil")
            out["nsamples"] = (ok, f"dosyada {n_veri} veri baytı, başlık nsamples·nchans = {int(h['nsamples']) * n_c}")
        else:
            out["tsamp"] = (None, "bağımsız süre yok; yalnız pozitiflik denetlendi")
        return out

    # 3–4. Ayrıştırıcılar ve imzalar
    def decomposers(self) -> list[Decomposer]:
        if self.geometri is None:
            raise RuntimeError("geometri yok: önce read() çağrılmalı")
        from moduller.rf.ayristiricilar.arka_plan import ArkaPlan
        from moduller.rf.ayristiricilar.dar_parazit import DarParazit
        from moduller.rf.ayristiricilar.genis_parazit import GenisParazitKorumali
        from moduller.rf.ayristiricilar.periyodik_parazit import PeriyodikParazit
        from moduller.rf.ayristiricilar.pulsar import Pulsar
        from moduller.rf.ayristiricilar.tek_darbe import TekDarbe
        g = self.geometri
        # Sıra önemli: dar parazit önce (sabit seviyeli dar bandı arka plan "taban" sanmasın)
        return [DarParazit(g), ArkaPlan(g), GenisParazitKorumali(g), PeriyodikParazit(g), TekDarbe(g), Pulsar(g)]

    def signatures(self) -> list[Signature]:
        from moduller.rf.imzalar import RF_IMZALARI
        return list(RF_IMZALARI)

    # Çekirdek kancaları: dispers darbe örnek başına gürültünün altındadır; karar kanal ve zaman boyunca toplanmış
    # serilerde verilir.
    def kalinti_gurultu_mu(self, residual) -> bool:
        from moduller.rf.arama import _hazirla, en_guclu_periyot, tek_darbe_ara
        from moduller.rf.ayarlar import SIFIR_DM_SIGMA, TEK_DARBE_SNR
        from moduller.rf.ayristiricilar.arka_plan import ArkaPlan
        from moduller.rf.ayristiricilar.dar_parazit import DarParazit
        from moduller.rf.ayristiricilar.pulsar import Pulsar
        x = np.asarray(residual, dtype=np.float64)
        g = self.geometri
        anahtar = payload_digest(np.ascontiguousarray(x))  # içerik özeti (toplam+köşe anahtarı bayat sonuç veriyordu)
        if getattr(self, "_gurultu_onbellek", (None,))[0] == anahtar:
            return self._gurultu_onbellek[1]
        r, sig = _hazirla(np.median(x, axis=0), g.tsamp_s)
        # Son iki koşul: zayıf (tekil darbesi < 7σ), DM 0'da yayılmış pulsar ve seviye kaymasız dar bant parazit de
        # "gürültü" sayılmasın (bağımsız inceleme bulgusu 1). Kısa devre: ucuz denetimler önce.
        karar = (
            (sig == 0.0 or not np.any(np.abs(r) > SIFIR_DM_SIGMA * sig))
            and not ArkaPlan(g).applicable(x)[0]
            and en_guclu_periyot(x.mean(axis=0), g.tsamp_s) is None
            and not DarParazit(g).applicable(x)[0]
            and tek_darbe_ara(x, g).snr < TEK_DARBE_SNR
            and not Pulsar(g).applicable(x)[0]
        )
        self._gurultu_onbellek = (anahtar, bool(karar))
        return bool(karar)

    def bilesen_onemi(self, component, residual) -> float:
        from moduller.rf.arama import dedisperse
        from moduller.rf.ayarlar import KUTU_IZGARASI
        c = np.asarray(component.materialize(), dtype=np.float64)
        dm = component.params.get("dm") or 0.0
        seri = dedisperse(c, float(dm), self.geometri)
        sig = self.noise_model(residual).level * np.sqrt(c.shape[0])
        if sig == 0.0:
            return float("inf") if np.any(c) else 0.0
        S = np.concatenate([[0.0], np.cumsum(seri)])
        en = 0.0
        for w in KUTU_IZGARASI:
            if w >= seri.size:
                break
            en = max(en, float(np.abs(S[w:] - S[:-w]).max() / (sig * np.sqrt(w))))
        return en

    # 5. Korunum: toplamsal
    def subtract(self, residual, component):
        return np.asarray(residual, dtype=np.float64) - component.materialize()

    def combine(self, components, residual):
        toplam = np.array(residual, dtype=np.float64, copy=True)
        for c in components:
            toplam = toplam + c.materialize()
        return toplam

    # 6. Gürültü
    def noise_model(self, data) -> NoiseModel:
        return NoiseModel(float(np.nanmedian(kanal_gurultusu(data))), "mad_fark")

    # Zaman ekseni yardımcıları
    def as_array(self, p):
        return np.asarray(p, dtype=np.float64)

    def length(self, p):
        return int(np.asarray(p).shape[1])

    def take(self, p, sl):
        return np.asarray(p)[:, sl]

    def concat(self, parts):
        return np.concatenate([np.asarray(x, dtype=np.float64) for x in parts], axis=1)

    def place(self, part, sl, total_length):
        part = np.asarray(part, dtype=np.float64)
        out = np.zeros((part.shape[0], total_length))
        out[:, sl] = part
        return out
