#!/usr/bin/env python3
"""Holt die Gemeinden des Kantons Luzern einmalig von der GeoAdmin-API
und speichert sie projiziert als assets/gemeinden-lu.json.

Ausführen:  python tools/fetch_lu_gemeinden.py
"""

import json
import time
import urllib.parse
import urllib.request
from pathlib import Path

BASE = Path(__file__).resolve().parent.parent
OUT = BASE / "assets" / "gemeinden-lu.json"

API = "https://api3.geo.admin.ch/rest/services/api/MapServer/identify"
LAYER = "ch.swisstopo.swissboundaries3d-gemeinde-flaeche.fill"
LIMIT = 200

# abbr, BFS-Kantonsnummer, LV95 bbox [minE, minN, maxE, maxN]
KANTON = ("LU", 3, [2630506, 1180969, 2681183, 1237018])


def fetch_gemeinden() -> list:
    abbr, _nummer, bbox = KANTON
    bbox_str = ",".join(str(v) for v in bbox)
    seen = set()
    features = []
    offset = 0
    year = time.localtime().tm_year
    for _page in range(40):
        params = {
            "geometry": bbox_str,
            "geometryType": "esriGeometryEnvelope",
            "tolerance": "0",
            "mapExtent": bbox_str,
            "imageDisplay": "780,500,96",
            "layers": "all:" + LAYER,
            "timeInstant": str(year),  # Zeitreihen-Layer: nur aktuelle Grenzen
            "geometryFormat": "geojson",
            "sr": "2056",
            "limit": str(LIMIT),
            "offset": str(offset),
        }
        url = API + "?" + urllib.parse.urlencode(params)
        req = urllib.request.Request(url, headers={"User-Agent": "jg-luzern-ideen"})
        with urllib.request.urlopen(req, timeout=60) as resp:
            data = json.loads(resp.read().decode("utf-8"))
        results = data.get("results", [])
        if not results:
            break
        new_ones = 0
        for f in results:
            attrs = f.get("properties", {})
            if attrs.get("is_current_jahr") is not True:
                continue  # historische Gemeindeversionen überspringen
            kanton = attrs.get("kanton")
            if kanton is not None and str(kanton).upper() != abbr:
                continue
            key = str(attrs.get("gde_nr") or f.get("featureId") or f.get("id") or attrs.get("gde_hist_id"))
            if key in seen:
                continue
            seen.add(key)
            features.append(f)
            new_ones += 1
        if new_ones == 0 or len(results) < LIMIT:
            break
        offset += LIMIT
    return features


def project(features: list) -> tuple:
    """LV95-Koordinaten auf 780 Pixel Breite skalieren (wie Karten-Erstellung)."""
    min_e = min_n = max_e = max_n = None
    polys_per_feature = []
    for f in features:
        geom = f["geometry"]
        polys = [geom["coordinates"]] if geom["type"] == "Polygon" else geom["coordinates"]
        kept = []
        for poly in polys:
            rings = []
            for ring in poly:
                pts = []
                for e, n in ring:
                    if min_e is None or e < min_e: min_e = e
                    if max_e is None or e > max_e: max_e = e
                    if min_n is None or n < min_n: min_n = n
                    if max_n is None or n > max_n: max_n = n
                    pts.append([e, n])
                rings.append(pts)
            kept.append(rings)
        polys_per_feature.append(kept)
    if min_e is None:
        raise SystemExit("Keine Geometrien erhalten.")

    pad, width = 20, 780
    scale = (width - 2 * pad) / max(max_e - min_e, max_n - min_n)
    height = max(200, round((max_n - min_n) * scale) + 2 * pad)

    def px(e, n):
        return f"{(e - min_e) * scale + pad:.1f} {(max_n - n) * scale + pad:.1f}"

    out = []
    for polys in polys_per_feature:
        d = "".join(
            "".join(
                ("M" if i == 0 else "L") + px(e, n)
                for i, (e, n) in enumerate(ring)
            ) + "Z"
            for poly in polys for ring in poly
        )
        out.append(d)
    return height, out


def main() -> None:
    features = fetch_gemeinden()
    if not features:
        raise SystemExit("Keine Gemeinden erhalten – API nicht erreichbar?")
    height, paths = project(features)

    gemeinden = []
    for f, d in zip(features, paths):
        attrs = f.get("properties", {})
        name = attrs.get("gemname") or attrs.get("gemeinde_name") or "Gemeinde"
        bfs = attrs.get("gde_nr") or attrs.get("gemcode") or attrs.get("gemeinde_bfs") or ""
        gemeinden.append({"name": name, "bfs": bfs, "d": d})

    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(
        json.dumps({"stand": time.strftime("%Y-%m-%d"), "abbr": "LU",
                    "height": height, "features": gemeinden},
                   ensure_ascii=False, indent=1) + "\n",
        encoding="utf-8",
    )
    print(f"{len(gemeinden)} Gemeinden -> {OUT}")


if __name__ == "__main__":
    main()
