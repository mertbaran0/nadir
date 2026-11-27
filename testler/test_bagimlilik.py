"""Bağımlılık ve ayar testleri.
Çekirdeğin hiçbir modülü import etmediğini (evrensellik) ve başlangıç eşiklerini denetler.
Bağlı: cekirdek/ klasörü, cekirdek.ayarlar.
"""
import ast
from pathlib import Path

CEKIRDEK = Path(__file__).resolve().parent.parent / "cekirdek"


def _imported_names(path: Path) -> list[str]:
    tree = ast.parse(path.read_text(encoding="utf-8"))
    names = []
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            names += [a.name for a in node.names]
        elif isinstance(node, ast.ImportFrom) and node.module:
            names.append(node.module)
    return names


def test_cekirdek_does_not_import_moduller():
    files = list(CEKIRDEK.glob("*.py"))
    assert files, "cekirdek/ içinde .py dosyası yok"
    offenders = [
        (f.name, n)
        for f in files
        for n in _imported_names(f)
        if n == "moduller" or n.startswith("moduller.")
    ]
    assert offenders == []


def test_cekirdek_does_not_import_sentetik():
    offenders = [
        (f.name, n)
        for f in CEKIRDEK.glob("*.py")
        for n in _imported_names(f)
        if n == "sentetik" or n.startswith("sentetik.")
    ]
    assert offenders == []


def test_ayarlar_values():
    from cekirdek import ayarlar as a

    assert (a.RECOGNITION_THRESHOLD, a.TIE_MARGIN, a.BUDGET) == (0.5, 0.1, 50)
    assert a.CONSERVATION_RTOL == 1e-10 and a.HIGH_CONFIDENCE == 0.80
    assert a.MEDIUM_CONFIDENCE == 0.50 and a.NOISE_INCREASE_TOL == 0.05
    assert a.ANTICORR_THRESHOLD == -0.3 and a.NOISE_SIGMA_MIN == 5.0
    assert a.CROSS_LANG_TOL == 1e-7
