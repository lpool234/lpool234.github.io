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

# Wahl-Organe (Reihenfolge = Anzeigereihenfolge auf der Seite)
ELECTIONS = ["lucerne_executive", "lucerne_city_legislative", "lucerne_country_legislative"]
DEFAULT_ELECTION = "lucerne_country_legislative"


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
    municipalities = overrides.get("municipality", {})
    popups = overrides.get("popup", {})
    election_groups = overrides.get("elections", {})
    order = overrides.get("order", [])

    for election in election_groups:
        if election not in ELECTIONS:
            raise SystemExit(f"Unbekanntes Wahl-Organ «{election}» in overrides.json "
                             f"(erlaubt: {', '.join(ELECTIONS)})")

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
        kandidaten.append({
            "name": name,
            "slug": slug,
            "highlighted": bool(highlighted.get(slug, False)),
            "description": descriptions.get(slug, ""),
            "municipality": municipalities.get(slug, ""),
            "popup": popups.get(slug, ""),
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

    # Wahl-Zuordnung: slug -> Wahl-Organ. Nicht zugeordnete Personen laufen unter
    # DEFAULT_ELECTION. Namen in overrides, die niemandem entsprechen, sind ein Fehler.
    by_slug = {k["slug"] for k in kandidaten}
    election_of = {}
    for election in ELECTIONS:
        for entry in election_groups.get(election, []):
            slug = slugify(entry)
            if slug not in by_slug:
                raise SystemExit(f"«{entry}» (elections/{election}) ist keine zugesagte Kandidatin "
                                 "und fehlt auch in overrides/extra.")
            if slug in election_of:
                raise SystemExit(f"«{entry}» ist mehreren Wahl-Organen zugeordnet.")
            election_of[slug] = election
    for k in kandidaten:
        k["candidateFor"] = election_of.get(k["slug"], DEFAULT_ELECTION)

    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(
        json.dumps({"source": "2027Kandidaten.xlsx", "candidates": kandidaten},
                   ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    summary = ", ".join(
        f"{e}: {sum(1 for k in kandidaten if k['candidateFor'] == e)}" for e in ELECTIONS
    )
    print(f"{len(kandidaten)} Kandidat*innen -> {OUT} ({summary})")


if __name__ == "__main__":
    main()
