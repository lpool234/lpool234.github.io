#!/usr/bin/env python3
"""Konvertiert alle Design-Elemente in WebP für die Bausteine-Galerie.

Quelle:  assets/raw/          (jpg, jpeg, png, bmp, tiff)
Ziel:    images/<dateiname>.webp

Dateinamen ohne Endung entsprechen dem slug der Person in
<datei>.webp (z.B. 261226_Herz_green.png -> images/261226_Herz_green.webp).

Optionen:
  --quality N     WebP-Qualität 1-100 (Standard: 85)
  --max-size N    Längste Kante maximal N Pixel (Standard: 900, 0 = unverändert)
  --delete        Quelldatei nach erfolgreicher Konvertierung löschen

Ausführen:  python tools/convert_webp.py
"""

import argparse
import sys
from pathlib import Path

from PIL import Image

BASE = Path(__file__).resolve().parent.parent
RAW = BASE / "assets" / "raw"
OUT = BASE / "images"

FORMATS = {".jpg", ".jpeg", ".png", ".bmp", ".tif", ".tiff"}


def convert(path: Path, quality: int, max_size: int, delete: bool) -> Path:
    target = OUT / (path.stem + ".webp")
    with Image.open(path) as img:
        if max_size > 0:
            img.thumbnail((max_size, max_size), Image.LANCZOS)
        img.save(target, "WEBP", quality=quality, method=6)
    if delete:
        path.unlink()
    return target


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--quality", type=int, default=85, help="WebP-Qualität 1-100")
    parser.add_argument("--max-size", type=int, default=900, help="Maximale längste Kante in Pixeln (0 = unverändert)")
    parser.add_argument("--delete", action="store_true", help="Quelldatei nach Konvertierung löschen")
    args = parser.parse_args()

    if not RAW.exists():
        sys.exit(f"Quellordner fehlt: {RAW} (Fotos dort ablegen und erneut ausführen)")

    files = sorted(p for p in RAW.iterdir() if p.suffix.lower() in FORMATS)
    if not files:
        sys.exit(f"Keine konvertierbaren Bilder in {RAW} gefunden")

    OUT.mkdir(parents=True, exist_ok=True)

    ok = failed = 0
    for path in files:
        try:
            target = convert(path, args.quality, args.max_size, args.delete)
            kb = target.stat().st_size / 1024
            print(f"OK   {path.name} -> {target.relative_to(BASE)} ({kb:.0f} KB)")
            ok += 1
        except Exception as e:  # noqa: BLE001 - weitermachen, Fehler sammeln
            print(f"FEHLER {path.name}: {e}")
            failed += 1

    print(f"\n{ok} konvertiert, {failed} fehlgeschlagen -> {OUT}")


if __name__ == "__main__":
    main()
