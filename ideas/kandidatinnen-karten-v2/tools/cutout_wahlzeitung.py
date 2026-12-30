#!/usr/bin/env python3
"""Cutouts aus den Wahlzeitung-Sammelbildern (KöpfeNamen) erzeugen.

Die Sammelbilder in "6 Bausteine_New" (261227_Wahlzeitung_*_KöpfeNamen*.png)
zeigen ein Raster einzelner Headshots mit Namensschild. Dieses Script

1. erkennt das Raster (Projektion der Nicht-Weiss-Werte),
2. schneidet jede Zelle aus,
3. entfernt das grüne Namensschild (Farbmaske),
4. erzeugt pro Person einen transparenten Cutout mit rembg (U^2-Net).

Ausgabe:  output/<bezirk>/<zeile>-<spalte>.webp  (mit Alpha)
          output/<bezirk>/contact-sheet.png        (Übersicht zum Zuordnen)

Quelle:   D:/Projects/jg/6 Bausteine_New  (oder --src)
Ausgabe:  ../output/                       (oder --out)

Ausführen:  python tools/cutout_wahlzeitung.py [--src DIR] [--out DIR] [--model u2net]
"""

import argparse
import re
import sys
from pathlib import Path

import numpy as np
from PIL import Image
from rembg import new_session, remove

BASE = Path(__file__).resolve().parent.parent
DEFAULT_SRC = Path("D:/Projects/jg/6 Bausteine_New")
DEFAULT_OUT = BASE / "output"


def find_grid(mask: np.ndarray, min_area: int = 2000):
    """Raster via Connected Components: jede Person = eine Komponente.

    Liefert Zellen als Liste von (x0, y0, x1, y1), zeilenweise sortiert.
    """
    import cv2
    n, _, stats, centroids = cv2.connectedComponentsWithStats(mask.astype(np.uint8), connectivity=8)
    cells = []
    for i in range(1, n):
        x, y, w, h, area = stats[i]
        if area < min_area:
            continue
        cells.append((int(x), int(y), int(x + w), int(y + h), float(centroids[i][1]), float(centroids[i][0])))
    if not cells:
        return []
    # Zeilen clustern über die Zentroid-Y-Werte
    cells.sort(key=lambda c: c[4])
    rows, cur, last_y = [], [], cells[0][4]
    for c in cells:
        if c[4] - last_y > 60:
            rows.append(cur)
            cur = []
        cur.append(c)
        last_y = c[4]
    rows.append(cur)
    out = []
    for row in rows:
        row.sort(key=lambda c: c[5])
        out.extend((c[0], c[1], c[2], c[3]) for c in row)
    return out


def strip_label(img: Image.Image) -> Image.Image:
    """Namensschild BEHALTEN (nur RGBA sicherstellen) — der Name soll im Cutout
    sichtbar bleiben. (Für die Raster-Erkennung wird das Grün separat maskiert.)"""
    return img.convert("RGBA")


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--src", type=Path, default=DEFAULT_SRC)
    p.add_argument("--out", type=Path, default=DEFAULT_OUT)
    p.add_argument("--model", default="u2net")
    p.add_argument("--pattern", default=r"261227_Wahlzeitung_(.+?)_KöpfeNamen(\d*)\.png")
    args = p.parse_args()

    files = sorted(args.src.glob("261227_Wahlzeitung_*_KöpfeNamen*.png"))
    if not files:
        sys.exit(f"Keine Wahlzeitung-Bilder in {args.src} gefunden")

    session = new_session(args.model)
    args.out.mkdir(parents=True, exist_ok=True)
    manifest = {}

    # 1. Pass: alle Personen-Zellen sammeln, um eine globale einheitliche Zellgrösse zu bestimmen
    all_cells = []
    prepared = []
    for path in files:
        m = re.match(args.pattern, path.name)
        bezirk = m.group(1) + (m.group(2) or "")
        img = Image.open(path).convert("RGBA")
        arr = np.array(img).astype(np.int16)
        gray = np.array(img.convert("L"))
        r, g, b = arr[..., 0], arr[..., 1], arr[..., 2]
        green_text = (g > r + 30) & (g > b + 30) & (g > 90)
        mask = (gray < 245) & ~green_text
        cells = find_grid(mask)
        if not cells:
            print(f"{path.name}: keine Personen erkannt, übersprungen")
            continue
        prepared.append((path, bezirk, img, cells))
        all_cells.extend(cells)
    if not all_cells:
        sys.exit("Keine Personen in den Sammelbildern erkannt")
    widths = sorted(c[2] - c[0] for c in all_cells)
    cell_w = int(np.median(widths) * 1.35)
    cell_h = int(cell_w * 1.25)
    print(f"globale Zellgrösse: {cell_w}x{cell_h}")

    for path, bezirk, img, cells in prepared:
        n_cols = max(1, round(len(cells) ** 0.5))
        print(f"{path.name}: {len(cells)} Personen erkannt -> {bezirk}")

        outdir = args.out / bezirk
        outdir.mkdir(parents=True, exist_ok=True)
        sheet = Image.new("RGB", (n_cols * 200, ((len(cells) + n_cols - 1) // n_cols) * 260), (255, 255, 255))

        # Pro Zeile die Mitten zwischen benachbarten Personen -> Zellen greifen nie in die Nachbarzelle
        row_mates = {}
        for c in cells:
            row_mates.setdefault(c[1] // 100, []).append(c)
        limits = {}  # (x0,y0) -> (min_bx0, max_bx1)
        for row in row_mates.values():
            row.sort(key=lambda c: c[0])
            for a, b in zip(row, row[1:]):
                mid = (a[2] + b[0]) // 2
                limits.setdefault((a[0], a[1]), [0, img.width])[1] = min(limits.get((a[0], a[1]), [0, img.width])[1], mid)
                limits.setdefault((b[0], b[1]), [0, img.width])[0] = max(limits.get((b[0], b[1]), [0, img.width])[0], mid)

        arr_c = np.array(img).astype(np.int16)
        gr, gg, gb = arr_c[..., 0], arr_c[..., 1], arr_c[..., 2]
        green = (gg > gr + 30) & (gg > gb + 30) & (gg > 90)

        for idx, (x0, y0, x1, y1) in enumerate(cells):
            # Die Sammelbilder sind bereits freigestellt (RGBA, ~82 % transparent):
            # Zelle direkt ausschneiden, KEIN rembg nötig — so bleiben Kanten und
            # Namensschild exakt wie in der Quelle.
            cx, cy = (x0 + x1) // 2, (y0 + y1) // 2
            # Breite: global einheitlich, aber mindestens so breit wie das Namensschild
            region = green[max(0, y1 - 10):min(img.height, y1 + 220), max(0, x0 - 80):min(img.width, x1 + 80)]
            label_w = 0
            if region.any():
                cols = np.where(region.any(axis=0))[0]
                label_w = int(cols.max() - cols.min()) + 60
            w = max(cell_w, label_w)
            min_bx0, max_bx1 = limits.get((x0, y0), (0, img.width))
            bx0 = max(min_bx0, min(max_bx1 - w, cx - w // 2))
            bx0 = max(0, min(img.width - w, bx0))
            by0 = max(0, min(img.height - cell_h, cy - int(cell_h * 0.42)))
            cut = img.crop((bx0, by0, bx0 + w, by0 + cell_h))
            name = f"{idx + 1:02d}.webp"
            cut.save(outdir / name, "WEBP", lossless=True)
            thumb = cut.convert("RGB")
            thumb.thumbnail((200, 260))
            sheet.paste(thumb, ((idx % n_cols) * 200, (idx // n_cols) * 260))
            print(f"  {bezirk}/{name}")
        sheet.save(outdir / "contact-sheet.png")
        manifest[bezirk] = sorted(p.name for p in outdir.glob("*.webp"))
    import json
    (args.out / "manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Fertig -> {args.out}")


if __name__ == "__main__":
    main()
