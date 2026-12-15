#!/usr/bin/env python3
"""Extrahiert Kandidat*innen mit Status «zugesagt» aus der Excel-Liste
(assets/2027Kandidaten.xlsx) und schreibt data/kandidaten.json.

Ausführen:  python tools/build_kandidaten.py
"""

import json
import re
import unicodedata
import zipfile
from pathlib import Path

BASE = Path(__file__).resolve().parent.parent
XLSX = BASE / "assets" / "2027Kandidaten.xlsx"
OUT = BASE / "data" / "kandidaten.json"


def slugify(name: str) -> str:
    """Dateisicherer Slug für spätere Bildzuordnung, z.B. 'billie-maude-schweizer'."""
    text = unicodedata.normalize("NFKD", name)
    text = text.encode("ascii", "ignore").decode("ascii")
    text = re.sub(r"[^a-zA-Z0-9]+", "-", text).strip("-").lower()
    return text


def main() -> None:
    with zipfile.ZipFile(XLSX) as z:
        sheet = z.read("xl/worksheets/sheet1.xml").decode("utf-8")
        shared = z.read("xl/sharedStrings.xml").decode("utf-8")

    strings = [
        "".join(re.findall(r"<t[^>]*>(.*?)</t>", si, re.S))
        for si in re.findall(r"<si>(.*?)</si>", shared, re.S)
    ]

    kandidaten = []
    seen = set()
    for row in re.findall(r"<row[^>]*>(.*?)</row>", sheet, re.S):
        cells = re.findall(r'<c([^>]*)>(?:<v>(.*?)</v>)?', row)
        values = []
        for attrs, v in cells:
            if v == "":
                values.append("")
            elif 't="s"' in attrs:
                values.append(strings[int(v)])
            else:
                values.append(v)
        if len(values) < 2:
            continue
        name, status = values[0].strip(), values[1].strip().lower()
        if not name or status != "zugesagt":
            continue
        if name.lower() in seen:
            continue
        seen.add(name.lower())
        kandidaten.append({"name": name, "slug": slugify(name), "status": "zugesagt"})

    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(
        json.dumps({"stand": "2027Kandidaten.xlsx", "count": len(kandidaten),
                    "kandidaten": kandidaten}, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    print(f"{len(kandidaten)} Kandidat*innen mit Status «zugesagt» -> {OUT}")


if __name__ == "__main__":
    main()
