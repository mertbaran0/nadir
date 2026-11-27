"""Günlük testleri: JSON gidiş-dönüşü birebir, float'lar bit düzeyinde aynı, Türkçe karakter korunur.
Bağlı: cekirdek.gunluk.
"""
from cekirdek.gunluk import RunLog, StepRecord


def sample_log(started="2026-11-08T10:00:00"):
    step = StepRecord(
        tick=0, block_id=1, layer="block", decomposer="sin", params={"x": 0.1 + 0.2},
        order=0, outcome="accepted", conservation={"passed": True}, bucket_moves=[{"id": "c1", "new": "K3"}],
    )
    return RunLog(
        input_digest="ab" * 32, code_version="0.1.0", module_name="oyuncak", module_version="0.1.0",
        library_version="0", master_seed=42, started_at=started, steps=[step], total_trials=1,
        stop_reasons={"global": "no_progress"},
    )


def test_json_roundtrip_exact():
    log = sample_log()
    assert RunLog.from_json(log.to_json()) == log


def test_floats_roundtrip_bit_exact():
    back = RunLog.from_json(sample_log().to_json())
    assert back.steps[0].params["x"] == 0.1 + 0.2


def test_reproducible_view_ignores_started_at():
    assert sample_log("A").reproducible_view() == sample_log("B").reproducible_view()
    assert "started_at" not in sample_log().reproducible_view()


def test_turkish_characters_preserved():
    log = sample_log()
    log.steps[0].error = "çıkarıldı ğüşöı"
    assert "çıkarıldı ğüşöı" in log.to_json()


def test_save_load(tmp_path):
    p = tmp_path / "kayit.json"
    log = sample_log()
    log.save(str(p))
    assert RunLog.load(str(p)) == log
