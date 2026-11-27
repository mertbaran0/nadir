"""Korunum denetçisi: her ayrıştırma adımından sonra verinin GERÇEKTEN kaybolmadığını 6 ayrı yoldan denetler.
"kalıntı = orijinal − bileşenler" tanımı tek başına totolojidir; bu yüzden hash, boyut, bağımsız yeniden birleştirme,
yeni NaN, kayıp kaydı ve aşırı çıkarma (sahte anomali üreten hata) ayrı ayrı sınanır. Bağlı: zarf, modul_arayuzu, ayarlar.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Callable

import numpy as np

from cekirdek import ayarlar
from cekirdek.modul_arayuzu import CheckResult, Component, Module
from cekirdek.zarf import Envelope, Payload, loss_digest, payload_digest


@dataclass(frozen=True)
class ConservationReport:
    passed: bool
    checks: tuple[CheckResult, ...]

    def failed_names(self) -> list[str]:
        return [c.name for c in self.checks if not c.passed]


def _safe(name: str, fn: Callable[[], CheckResult]) -> CheckResult:
    """Bir denetim çökerse rapor yine döner; o denetim başarısız sayılır (sessiz geçiş yok)."""
    try:
        return fn()
    except Exception as e:
        return CheckResult(name, False, None, None, f"denetim hatası: {type(e).__name__}: {e}")


def _corr(a: np.ndarray, b: np.ndarray) -> float | None:
    ok = np.isfinite(a) & np.isfinite(b)
    a, b = a[ok], b[ok]
    if a.size < 3 or np.std(a) == 0.0 or np.std(b) == 0.0:
        return None
    return float(np.corrcoef(a, b)[0, 1])


def check_step(
    module: Module,
    original: Envelope,
    original_digest: str,
    loss_digest_before: str,
    components: list[Component],
    residual_before: Payload,
    residual_after: Payload,
    new_component: Component | None,
) -> ConservationReport:
    checks: list[CheckResult] = []

    # 1. Orijinal değişmedi mi?
    def c_hash() -> CheckResult:
        now = payload_digest(original.payload)
        return CheckResult("hash", now == original_digest, None, None,
                           "orijinal özet aynı" if now == original_digest else "orijinal özet DEĞİŞTİ")

    checks.append(_safe("hash", c_hash))

    if module.kind == "additive":
        orig = module.as_array(original.payload).astype(np.float64)
        fin = np.isfinite(orig)

        # 2. Hiçbir örnek atılmamış mı?
        def c_shape() -> CheckResult:
            shapes = [module.as_array(residual_after).shape] + [
                module.as_array(c.materialize()).shape for c in components
            ]
            bad = [s for s in shapes if s != orig.shape]
            return CheckResult("shape", not bad, None, None,
                               "tüm şekiller aynı" if not bad else f"beklenen {orig.shape}, uyumsuz: {bad}")

        checks.append(_safe("shape", c_shape))

        recon_box: dict[str, np.ndarray] = {}

        def recon() -> np.ndarray:
            if "r" not in recon_box:
                recon_box["r"] = module.as_array(module.combine(components, residual_after)).astype(np.float64)
            return recon_box["r"]

        # 3. Bağımsız yeniden birleştirme (float64)
        def c_recombine() -> CheckResult:
            r = recon()
            if r.shape != orig.shape:
                return CheckResult("recombine", False, None, None, f"şekil uyumsuz: {r.shape} ≠ {orig.shape}")
            scale = float(np.max(np.abs(orig[fin]))) if fin.any() else 0.0
            tol = ayarlar.CONSERVATION_RTOL * scale
            diff = np.abs(orig[fin] - r[fin])
            err = float(np.max(diff)) if diff.size else 0.0
            ok = bool(np.isfinite(err) and err <= tol)
            return CheckResult("recombine", ok, err, tol, "yeniden birleştirme hatası")

        checks.append(_safe("recombine", c_recombine))

        # 4. Orijinalde sonlu olan yerde yeni NaN/inf çıktı mı?
        def c_finite() -> CheckResult:
            r = recon()
            new_bad = int(np.count_nonzero(fin & ~np.isfinite(r))) if r.shape == orig.shape else -1
            return CheckResult("finite", new_bad == 0, float(new_bad), 0.0,
                               "yeni NaN/inf yok" if new_bad == 0 else f"yeni NaN/inf sayısı: {new_bad}")

        checks.append(_safe("finite", c_finite))
    else:
        orig_ids = np.sort(module.item_ids(original.payload))

        def c_shape() -> CheckResult:
            n = int(module.item_ids(module.combine(components, residual_after)).size)
            return CheckResult("shape", n == orig_ids.size, float(n), float(orig_ids.size),
                               "olay sayısı (bileşenler + kalıntı)")

        def c_recombine() -> CheckResult:
            got = np.sort(module.item_ids(module.combine(components, residual_after)))
            ok = got.shape == orig_ids.shape and bool(np.array_equal(got, orig_ids))
            return CheckResult("recombine", ok, None, None,
                               "her olay tam bir kez" if ok else "eksik, fazla ya da tekrarlanan olay var")

        checks.append(_safe("shape", c_shape))
        checks.append(_safe("recombine", c_recombine))
        checks.append(CheckResult("finite", True, None, None, "olay listesinde uygulanmaz"))

    # 5. Sensör kayıp kaydı korunuyor mu?
    def c_loss() -> CheckResult:
        ok = loss_digest(original.loss_record) == loss_digest_before
        return CheckResult("loss_record", ok, None, None, "kayıp kaydı aynı" if ok else "kayıp kaydı DEĞİŞTİ")

    checks.append(_safe("loss_record", c_loss))

    # 6. Aşırı çıkarma: kendi hatamızı anomali sanmayalım
    if module.kind == "additive" and new_component is not None:
        def c_over() -> CheckResult:
            nb = module.noise_model(residual_before).level
            na = module.noise_model(residual_after).level
            limit = (1.0 + ayarlar.NOISE_INCREASE_TOL) * nb
            if na > limit:
                return CheckResult("oversubtraction", False, na, limit, "çıkarmadan sonra kalıntının gürültüsü arttı")
            r = _corr(module.as_array(residual_after).astype(np.float64),
                      module.as_array(new_component.materialize()).astype(np.float64))
            if r is None:
                return CheckResult("oversubtraction", True, None, ayarlar.ANTICORR_THRESHOLD,
                                   "korelasyon atlandı (sabit dizi ya da yetersiz veri)")
            ok = r >= ayarlar.ANTICORR_THRESHOLD
            return CheckResult("oversubtraction", ok, r, ayarlar.ANTICORR_THRESHOLD,
                               "kalıntı ile bileşen korelasyonu" + ("" if ok else ": ters iz var"))

        checks.append(_safe("oversubtraction", c_over))
    else:
        checks.append(CheckResult("oversubtraction", True, None, None, "uygulanmaz"))

    # Modüle özel ek denetimler
    def extra() -> list[CheckResult]:
        return list(module.extra_checks(original, components, residual_after))

    try:
        checks.extend(extra())
    except Exception as e:
        checks.append(CheckResult("extra_checks", False, None, None, f"denetim hatası: {type(e).__name__}: {e}"))

    return ConservationReport(all(c.passed for c in checks), tuple(checks))
