#!/usr/bin/env python3
"""Extrahiert Kandidat*innen mit Status «zugesagt» aus der Excel-Liste
(assets/2027Kandidaten.xlsx) und schreibt data/kandidaten.json.

Manuelle Angaben (highlighted, description, zusätzliche Personen ohne
Excel-Eintrag) stehen in data/overrides.json und bleiben beim Neubau
erhalten.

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
OVERRIDES = BASE / "data" / "overrides.json"

# Wahl-Organe mit Anzeige-Text auf der Karte
ELECTIONS = {
    "lucerne-city_legislative": "Für Luzern Stadt in den Kantonsrat",
    "lucerne-country_legislative": "Für Luzern Land in den Kantonsrat",
    "lucerne_executive": "In den Regierungsrat",
}
DEFAULT_ELECTION = "lucerne-country_legislative"


def slugify(name: str) -> str:
    """Dateisicherer Slug für spätere Bildzuordnung, z.B. 'billie-maude-schweizer'."""
    text = unicodedata.normalize("NFKD", name)
    text = text.encode("ascii", "ignore").decode("ascii")
    text = re.sub(r"[^a-zA-Z0-9]+", "-", text).strip("-").lower()
    return text


def load_overrides() -> dict:
    if OVERRIDES.exists():
        return json.loads(OVERRIDES.read_text(encoding="utf-8"))
    return {}


def main() -> None:
    with zipfile.ZipFile(XLSX) as z:
        sheet = z.read("xl/worksheets/sheet1.xml").decode("utf-8")
        shared = z.read("xl/sharedStrings.xml").decode("utf-8")

    strings = [
        "".join(re.findall(r"<t[^>]*>(.*?)</t>", si, re.S))
        for si in re.findall(r"<si>(.*?)</si>", shared, re.S)
    ]

    overrides = load_overrides()
    highlighted = overrides.get("highlighted", {})
    descriptions = overrides.get("description", {})
    elections = overrides.get("election", {})
    order = overrides.get("order", [])

    def rank(k: dict) -> int:
        # Slugs aus 'order' pinnt an den Anfang, in der angegebenen Reihenfolge.
        return order.index(k["slug"]) if k["slug"] in order else len(order)

    kandidaten = []
    seen = set()

    def add(name: str) -> None:
        name = name.strip()
        if not name or name.lower() in seen:
            return
        seen.add(name.lower())
        slug = slugify(name)
        election = elections.get(slug, DEFAULT_ELECTION)
        if election not in ELECTIONS:
            raise SystemExit(f"Unbekanntes Wahl-Organ «{election}» für {name} "
                             f"(erlaubt: {', '.join(ELECTIONS)})")
        kandidaten.append({
            "name": name,
            "slug": slug,
            "highlighted": bool(highlighted.get(slug, False)),
            "description": descriptions.get(slug, ""),
            "election": election,
        })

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
        add(name)

    # Personen ohne Excel-Eintrag (z.B. manuell gepflegt)
    for extra in overrides.get("extra", []):
        add(extra.get("name", ""))

    kandidaten.sort(key=rank)

    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(
        json.dumps({"stand": "2027Kandidaten.xlsx", "count": len(kandidaten),
                    "kandidaten": kandidaten}, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    print(f"{len(kandidaten)} Kandidat*innen -> {OUT}")


if __name__ == "__main__":
    main()
