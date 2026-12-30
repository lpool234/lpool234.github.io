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

# Einheitliche Canvas für alle Cutouts (gleichmässige Grösse/Skalierung im Grid)
CANVAS_W, CANVAS_H = 400, 500


def cluster_1d(values, gap_ratio=0.5):
    """1D-Clustering: sortierte Werte in Gruppen splitten, wo die Lücke > gap_ratio * Median-Lücke."""
    vals = sorted(values)
    if len(vals) < 2:
        return [vals]
    gaps = [b - a for a, b in zip(vals, vals[1:])]
    big = [g for g in gaps if g > 0.3 * max(gaps)]
    pitch = float(np.median(big)) if big else float(np.median(gaps))
    thresh = max(60.0, pitch * gap_ratio)
    groups, cur = [], [vals[0]]
    for a, b in zip(vals, vals[1:]):
        if b - a > thresh:
            groups.append(cur)
            cur = []
        cur.append(b)
    groups.append(cur)
    return groups


def find_grid(mask: np.ndarray, label_mask: np.ndarray, min_area: int = 2000):
    """Pro Person eine Zelle. Funktioniert auch bei unregelmässigem Raster (jede
    gruppierte PNG hat eigene Spalten-/Zeilen-Abstände): Die Zelle ist die
    Body-BBox der Komponente, erweitert um das eigene Namensschild.
    Liefert (cells, body_mask); cells als Liste von (x0, y0, x1, y1), zeilenweise sortiert."""
    import cv2
    n, _, stats, centroids = cv2.connectedComponentsWithStats(mask.astype(np.uint8), connectivity=8)
    H, W = mask.shape
    # Body-Maske ohne grüne Labels (für Fremd-Körper-Entfernung nach dem Crop)
    body_mask = mask & ~label_mask

    comps_boxes = []
    for i in range(1, n):
        x, y, w, h, area = stats[i]
        if area < min_area:
            continue
        comps_boxes.append((int(x), int(y), int(x + w), int(y + h), float(centroids[i][0]), float(centroids[i][1])))
    if not comps_boxes:
        return [], body_mask

    cells = []
    for ci, (x0, y0, x1, y1, cx, cy) in enumerate(comps_boxes):
        # Label-Zone: unterhalb des Bodies bis 260px. Den Label-Run um die eigene Spalte
        # aufnehmen, aber an den Mitten zu den Nachbar-Personen kappen (keine Fremdetiketten).
        zone = label_mask[min(H, y1):min(H, y1 + 260), :]
        if zone.any():
            col_has = zone.any(axis=0)
            c_near = int(min(range(W), key=lambda c: abs(c - cx)))
            if col_has[c_near]:
                others = sorted(abs(b[4] - cx) for b in comps_boxes if b is not comps_boxes[ci])
                limit = min(others) / 2 if others else W
                lo = c_near
                while lo > 0 and col_has[lo - 1] and (cx - (lo - 1)) <= limit:
                    lo -= 1
                hi = c_near
                while hi < W - 1 and col_has[hi + 1] and ((hi + 1) - cx) <= limit:
                    hi += 1
                x0 = min(x0, lo)
                x1 = max(x1, hi + 1)
            rows_lbl = np.where(zone.any(axis=1))[0]
            if len(rows_lbl):
                y1 = min(H, y1 + int(rows_lbl.max()) + 8)
        # Puffer um Kopf und Label
        x0 = max(0, x0 - 30)
        y0 = max(0, y0 - 30)
        x1 = min(W, x1 + 30)
        y1 = min(H, y1 + 10)
        cells.append((x0, y0, x1, y1, ci))
    # zeilenweise sortiert zurückgeben
    cells.sort(key=lambda c: (c[1], c[0]))
    return cells, body_mask, [(c[4], c[5]) for c in comps_boxes]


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
        cells, body_mask, comp_centers = find_grid(mask, green_text)
        if not cells:
            print(f"{path.name}: keine Personen erkannt, übersprungen")
            continue
        prepared.append((path, bezirk, img, cells, body_mask, comp_centers))
        all_cells.extend(cells)
    if not all_cells:
        sys.exit("Keine Personen in den Sammelbildern erkannt")
    widths = sorted(c[2] - c[0] for c in all_cells)
    cell_w = int(np.median(widths) * 1.35)
    cell_h = int(cell_w * 1.25)
    print(f"globale Zellgrösse: {cell_w}x{cell_h}")

    for path, bezirk, img, cells, body_mask, comp_centers in prepared:
        n_cols = max(1, round(len(cells) ** 0.5))
        print(f"{path.name}: {len(cells)} Personen erkannt -> {bezirk}")

        outdir = args.out / bezirk
        outdir.mkdir(parents=True, exist_ok=True)
        sheet = Image.new("RGB", (n_cols * 200, ((len(cells) + n_cols - 1) // n_cols) * 260), (255, 255, 255))

        for idx, (x0, y0, x1, y1, ci) in enumerate(cells):
            # Die Sammelbilder sind bereits freigestellt (RGBA, ~82 % transparent):
            # Zelle direkt ausschneiden, KEIN rembg nötig. Anschliessend fremde Körper-Pixel
            # (Nachbarn) in der Alpha-Maske entfernen, damit breite Labels über die
            # Zellgrenze hinausragen können, ohne Ghost-Bilder.
            cut = img.crop((x0, y0, x1, y1))
            a = np.array(cut)
            sub_body = body_mask[y0:y1, x0:x1]
            import cv2 as _c
            nn, lbl, st, ce = _c.connectedComponentsWithStats(sub_body.astype(np.uint8), connectivity=8)
            own = np.zeros(sub_body.shape, dtype=bool)
            # nur relevante Komponenten (grösser als Rausch) betrachten
            big = [i for i in range(1, nn) if st[i][4] > 500]
            if big:
                ref = comp_centers[ci]
                k = min(big, key=lambda i: abs(ce[i][0] - (ref[0] - x0)) + abs(ce[i][1] - (ref[1] - y0)))
                own = lbl == k
            elif nn == 2:
                own = lbl == 1  # nur der eigene Körper in der Zelle
            a[(sub_body & ~own), 3] = 0  # fremde Körper entfernen
            cut = Image.fromarray(a, "RGBA")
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
