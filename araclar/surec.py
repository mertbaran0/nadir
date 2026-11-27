"""Süreç sayısı: NADIR_SUREC ortam değişkeni (sayı ya da "auto" = tüm çekirdekler); yoksa varsayılan (yerelde 6 = %80).
Neden: aynı koşucu yerelde 6 süreçle, Colab'da tüm çekirdeklerle çalışsın. Bağlı: yalnız standart kitaplık.
"""
import os


def surec_sayisi(varsayilan: int = 6) -> int:
    d = os.environ.get("NADIR_SUREC", "").strip().lower()
    if d == "auto":
        return max(1, os.cpu_count() or 1)
    return int(d) if d.isdigit() and int(d) > 0 else varsayilan
