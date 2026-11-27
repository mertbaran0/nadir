"""Makale 1'in altı ana şeklini ve Extended Data şekillerini yeniden üretir (docs/makale/sekiller/*.pdf + *.png, 300 dpi, 180 mm).
Neden: şekiller elle değil, kayıtlı çıktılardan üretilsin. Bağlı: makale_sekil.sekil_1 … sekil_6. Çalıştır: python makale_sekil/hepsi.py"""
import importlib
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

if __name__ == "__main__":
    for i in range(1, 7):
        print(importlib.import_module(f"makale_sekil.sekil_{i}").ciz())
    print(importlib.import_module("makale_sekil.ek_sekil_1").ciz())
