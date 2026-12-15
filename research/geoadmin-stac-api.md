# STAC API von data.geo.admin.ch (swisstopo) als Datenquelle für Kanton- und Gemeindegrenzen

> Recherche vom 15.12.2026 · Quellen: docs.geo.admin.ch (STAC-API-Tutorials), die offizielle OpenAPI-Spezifikation des Dienstes, www.geo.admin.ch (Nutzungsbedingungen) sowie Live-Tests gegen die eigentliche API. Jede Aussage ist mit der Quell-URL belegt; eigenständig verifizierte Live-Tests sind als «Live-Test» markiert.

**Kontext:** jungegrueneluzern.ch bezieht Gemeindegrenzen aktuell zur Laufzeit über den GeoAdmin MapServer (`api3.geo.admin.ch`, Layer `ch.swisstopo.swissboundaries3d-gemeinde-flaeche.fill`, `timeInstant`). Diese Recherche prüft, ob und wie die STAC-API als Alternative (Bulk-Download zur Build-Zeit) dienen kann.

---

## 1. Basis-URL und Katalogstruktur

**Basis-URL der aktuellen Version v1:** `https://data.geo.admin.ch/api/stac/v1/`

Die Landing Page identifies itself als Catalog `id: "ch"`, Titel `data.geo.admin.ch`, Beschreibung «Data Catalog of the Swiss Federal Spatial Data Infrastructure», `stac_version: 1.0.0` ([Live-Test](https://data.geo.admin.ch/api/stac/v1/)). Die Landing Page verlinkt (`rel`-Links):

- `service-doc` – menschenlesbare API-Doku: <https://data.geo.admin.ch/api/stac/static/spec/v1/api.html>
- `service-desc` – OpenAPI-Beschreibung: <https://data.geo.admin.ch/api/stac/static/spec/v1/openapi.yaml>
- `conformance`, `search`, `collections`, `sortables`
- `alternate` – STAC Browser (durchklickbare UI): <https://data.geo.admin.ch/browser/index.html>

**Achtung:** Es gibt noch die alte Version `https://data.geo.admin.ch/api/stac/v0.9/`. Sie ist veraltet («deprecated»); swisstopo empfiehlt v1. Ein Abschalttermin steht nicht fest, v0.9 wird «at least be operated till end of 2026» ([docs.geo.admin.ch/download-data/stac-api/overview.html](https://docs.geo.admin.ch/download-data/stac-api/overview.html)).

**Struktur (Katalog → Collections → Items → Assets):** ([www.geo.admin.ch/en/rest-interface-stac-api](https://www.geo.admin.ch/en/rest-interface-stac-api))

- **Collection** = ein Geodataset, z. B. `ch.swisstopo.swissboundaries3d` (swissBOUNDARIES3D). Enthält Name, Beschreibung, räumliche/zeitliche Ausdehnung.
- **Item** = eine Version/Scheibe des Datasets (Zeitstempel oder Kachel), z. B. `swissboundaries3d_2026-01` (= Ausgabe Januar 2026). Items sind GeoJSON-Features und verweisen auf die eigentlichen Dateien.
- **Asset** = die konkrete Download-Datei (GeoPackage, Shapefile, …) mit direkter `href`-URL.

Wichtig für uns: Der STAC-Collection-ID entspricht dem **Datensatz**, nicht dem Karten-Layer. Unser Laufzeit-Layer `ch.swisstopo.swissboundaries3d-gemeinde-flaeche.fill` (Gemeindeflächen) ist ein Layer **im** Datensatz swissBOUNDARIES3D; im STAC-Katalog heisst die Collection `ch.swisstopo.swissboundaries3d`. («The STAC collection ID can differ from the layer ID» — [docs.geo.admin.ch/get-started/overview.html](https://docs.geo.admin.ch/get-started/overview.html))

Die Collection `ch.swisstopo.swissboundaries3d` ([Live-Test](https://data.geo.admin.ch/api/stac/v1/collections/ch.swisstopo.swissboundaries3d)):
- Titel «swissBOUNDARIES3D», zeitliche Ausdehnung 2016-01-01 bis 2026-01-01, `license: "proprietary"` (Details zur Lizenz siehe Abschnitt 4).
- Items sind Ausgaben mit `datetime` wie `2026-01-01`, `2025-04`, `2025-01`, `2024-01`, `2023-01`, `2022-05` ([Live-Test](https://data.geo.admin.ch/api/stac/v1/collections/ch.swisstopo.swissboundaries3d/items?limit=6&sortby=-properties.datetime)): zu Jahresbeginn eine umfassende Aktualisierung, bei Gemeindefusionen im Jahresverlauf eine «Spezialnachführung» ([swisstopo Produktseite swissBOUNDARIES3D](https://www.swisstopo.admin.ch/de/landschaftsmodell-swissboundaries3d)). Das entspricht unserem bisherigen `timeInstant`-Modell — nur dass man hier den passenden Item-Stichtag wählt.

---

## 2. Dataset finden: Search-Endpoint und Filter

**Endpoint-Übersicht** ([www.geo.admin.ch/en/rest-interface-stac-api](https://www.geo.admin.ch/en/rest-interface-stac-api) und [API-Spezifikation](https://data.geo.admin.ch/api/stac/static/spec/v1/api.html)):

| Endpoint | Zweck |
| --- | --- |
| `GET /` | API-Capabilities (Landing Page) |
| `GET /collections` | Liste aller Collections (Datasets) |
| `GET /collections/{id}` | Metadaten einer Collection |
| `GET /collections/{id}/items` | Items einer Collection |
| `GET /collections/{id}/items/{itemId}` | Einzelnes Item |
| `GET /search` | Items über alle Collections suchen («simple filtering») |
| `POST /search` | Suche mit vollem Filterumfang («full-featured filtering») |

**Verifizierte GET-Filter** ([Live-Tests](https://data.geo.admin.ch/api/stac/v1/search), Parameter lt. [API-Spezifikation](https://data.geo.admin.ch/api/stac/static/spec/v1/api.html)):

- `bbox=minLon,minLat,maxLon,maxLat` — räumlicher Filter; funktioniert (Live-Test: Interlaken-BBox liefert swisstlm3d-/swissalti3d-Kacheln, die sich schneiden).
- `datetime=<RFC 3339>` oder Zeitraum `<start>/<end>` — funktioniert; `datetime=2024-01-01T00:00:00Z` liefert z. B. Item `swissboundaries3d_2024-01`.
- `collections=<id>[,<id>…]` — auf bestimmte Collections einschränken.
- `limit` — Seitengrösse (bei `/collections` laut Spezifikation 1–100, Default 100); bei `/search` via `next`-Link weiterblättern (siehe Abschnitt 6).
- `sortby=-properties.datetime` — funktioniert (neueste Ausgabe zuerst).
- **`q` (Freitextsuche): funktioniert auf `GET /search` in v1 nachweislich nicht.** Live-Test: `q=zzzzqnonexistent` liefert trotzdem Treffer; `q=swissboundaries3d` liefert unrelated Collections (`swisstlm3d`, `swissalti3d`). Der Parameter `q` stammte aus der v0.9-Doku ([v0.9-Spezifikation](https://data.geo.admin.ch/api/stac/static/spec/v0.9/api.html)). In v1 ist die Freitext-/Volltextsuche dem `POST /search` («full-featured filtering») vorbehalten ([API-Spezifikation](https://data.geo.admin.ch/api/stac/static/spec/v1/api.html)). Praktisch umgeht man das Problem, indem man die Collection-ID kennt und direkt filtert, oder den [STAC Browser](https://data.geo.admin.ch/browser/index.html) zum Suchen benutzt.

**Beispiel-Request (Suche):** aktuelle swissBOUNDARIES3D-Ausgabe finden

```
https://data.geo.admin.ch/api/stac/v1/search?collections=ch.swisstopo.swissboundaries3d&limit=1&sortby=-properties.datetime
```

oder mit Stichtag (entspricht unserem bisherigen `timeInstant=<Jahr>`):

```
https://data.geo.admin.ch/api/stac/v1/search?collections=ch.swisstopo.swissboundaries3d&datetime=2026-01-01T00:00:00Z&limit=1
```

Beide wurden live getestet und liefern das Item `swissboundaries3d_2026-01`.

---

## 3. Formate und Assets der Grenz-Datasets

Das Item `swissboundaries3d_2026-01` ([Live-Test](https://data.geo.admin.ch/api/stac/v1/collections/ch.swisstopo.swissboundaries3d/items/swissboundaries3d_2026-01)) bietet **vier Assets** (alle `proj:epsg: 2056` = LV95, alle mit `file:checksum`):

| Asset | Media Type | Inhalt |
| --- | --- | --- |
| `…_2056_5728.gpkg.zip` | `application/x.geopackage+zip` | **GeoPackage** (empfohlen für Weiterverarbeitung) |
| `…_2056_5728.shp.zip` | `application/x.shapefile+zip` | ESRI Shapefile |
| `…_2056_5728.gdb.zip` | `application/x.filegdb+zip` | ESRI File Geodatabase |
| `…_2056_5728.xtf.zip` | `application/x.interlis+zip; version=2.3` | INTERLIS 2 |

**Beispiel-Request (Asset-Download, direkt und ohne Authentifizierung):**

```
https://data.geo.admin.ch/ch.swisstopo.swissboundaries3d/swissboundaries3d_2026-01/swissboundaries3d_2026-01_2056_5728.gpkg.zip
```

- Die Asset-URLs sind **direkte Download-Links** auf `https://data.geo.admin.ch/ch.swisstopo.swissboundaries3d/…` — kein API-Wrapper, keine Authentifizierung (Live-Test: `HTTP 200`, `Server: AmazonS3` hinter CloudFront, Header `X-Amz-Meta-Sha256` mit Prüfsumme).
- **Grössen (Live-Test, `Content-Length`):** GeoPackage-Zip ≈ 37,4 MB (37'361'779 Bytes), Shapefile-Zip ≈ 36 MB (35'969'375 Bytes) — jeweils **gesamte Schweiz + Fürstentum Liechtenstein** mit allen Ebenen (Landes-, Kantons-, Bezirks- und Gemeindegrenzen als Linien sowie Gemeindeflächen, Bezirks-/Kantons-/Landesgebiete als Polygone; [swisstopo Produktseite](https://www.swisstopo.admin.ch/de/landschaftsmodell-swissboundaries3d)).
- **Es gibt kein GeoJSON- und kein CSV-Asset** für die Grenzen. Für den Browsergebrauch muss man also selbst konvertieren (Build-Zeit-Skript, z. B. `ogr2ogr` oder mapshaper: GeoPackage → vereinfachtes GeoJSON/TopoJSON).
- Hintergrund zur Produktqualität: Geometrische Genauigkeit ±0,5 m, Nachführung auf Basis der Amtlichen Vermessung und BFS-Daten ([swisstopo Produktseite](https://www.swisstopo.admin.ch/de/landschaftsmodell-swissboundaries3d)).
- Allgemeine Liste der unterstützten Medientypen der Plattform (u. a. GeoPackage, Shapefile, Parquet, TIFF, GRIB): [docs.geo.admin.ch/download-data/stac-api/supported-media.html](https://docs.geo.admin.ch/download-data/stac-api/supported-media.html)

---

## 4. Rate Limits, Nutzungsbedingungen, Authentifizierung

**Authentifizierung:** Nur Schreib-Requests (Upload/Verwaltung, `POST`/`PUT`) brauchen einen JWT bzw. eine Session ([docs.geo.admin.ch/download-data/stac-api/authentication.html](https://docs.geo.admin.ch/download-data/stac-api/authentication.html)). Lesen und Asset-Downloads sind völlig offen (Live-Test bestätigt).

**Kosten / Registrierung:** Der Bezug und die Nutzung der Daten und Geodienste der FSDI ist kostenlos und ohne Registrierung ([Nutzungsbedingungen FSDI](https://www.geo.admin.ch/en/general-terms-of-use-fsdi/)).

**Fair-Use-Limits** für `*.geo.admin.ch` (seit 01.01.2025, verdoppelt; [www.geo.admin.ch/en/change-limits-fair-use](https://www.geo.admin.ch/en/change-limits-fair-use) und [Nutzungsbedingungen FSDI](https://www.geo.admin.ch/en/general-terms-of-use-fsdi/)):

| Service | Limit (Jahr) | Limit (Minute) |
| --- | --- | --- |
| API Rest Services (allgemein, inkl. STAC und MapServer) | 21 Mio Requests | 40 Requests |

Empfehlungen von swisstopo für automatisierten Zugriff ([docs.geo.admin.ch/get-started/overview.html](https://docs.geo.admin.ch/get-started/overview.html)):

- Ganze Datasets über die **STAC-API** beziehen, **nicht** über viele kleine BBox-Abfragen an Feature-Endpunkte wie `identify` — «We block clients that do this.»
- `User-Agent`-Header mit Applikationsname + Kontakt mitsenden.
- Bei `HTTP 429` mit exponentiellem Backoff warten/neu versuchen; bei `403` stoppen.
- Bei hohem Request-Volumen vorher an webgis@swisstopo.ch wenden.

**Lizenz swissBOUNDARIES3D:** freie Nutzung für alle Zwecke (auch kommerziell), einzige Pflicht ist die Quellenangabe «Quelle: Bundesamt für Landestopografie swisstopo» bzw. «© swisstopo»; CC-Lizenzen werden bewusst nicht verwendet ([swisstopo FAQ kostenlose Geodaten](https://www.swisstopo.admin.ch/de/faq-kostenlose-geodaten)). Datensatzspezifische Einschränkungen stehen in geocat.ch unter «Legal restrictions» ([Nutzungsbedingungen FSDI](https://www.geo.admin.ch/en/general-terms-of-use-fsdi/)); der STAC-Eintrag trägt generisch `license: "proprietary"`. Für die Website heisst das: Quellenangabe (z. B. im Fussnote/Frontend) einbauen.

**Caching:** Asset-Objekte werden standardmässig 2 h gecacht; alle Endpunkte unterstützen `If-Match`/`If-None-Match` (ETag) — swisstopo empfiehlt ausdrücklich `If-None-Match` für effiziente Update-Checks ([docs.geo.admin.ch/download-data/stac-api/caching.html](https://docs.geo.admin.ch/download-data/stac-api/caching.html)). Live-Test: API-Antworten mit `Cache-Control: max-age=600, public` und ETag; Assets mit `max-age=7200`.

---

## 5. Praxisvergleich: STAC-Bulk-Download (Build-Zeit) vs. MapServer `identify` (Laufzeit)

| | STAC-API (Bulk-Download) | MapServer `identify` (`api3.geo.admin.ch`) |
| --- | --- | --- |
| Granularität | Ganzer Datensatz: alle Gemeinden/Kantone in einer Datei | Ein Feature (bzw. BBox-Ausschnitt) pro Request |
| Zeitpunkt | Build-Zeit/Deployment, statisches Artefakt | Laufzeit, «immer aktuell» |
| Last für swisstopo | 1 Request pro Update (fair-use-freundlich) | 1 Request pro Gemeinde/Klick — laut swisstopo genau dafür gedacht: «Use `identify` … for interactive use: one user, one map click» ([docs.geo.admin.ch/get-started/overview.html](https://docs.geo.admin.ch/get-started/overview.html)) |
| Browserfreundlichkeit | Assets sind 35–37-MB-Zips (GeoPackage/Shapefile) — **nicht** direkt im Browser ladbar; Konvertierung nötig | GeoJSON-Response pro Feature, direkt konsumierbar |
| Aktualität bei Fusionen | Neues Item pro Jahr (Januar) + Spezialnachführungen bei Fusionen im Jahresverlauf ([swisstopo Produktseite](https://www.swisstopo.admin.ch/de/landschaftsmodell-swissboundaries3d)) | `timeInstant` liefert den aktuellen Stand direkt |
| Rate Limit | irrelevant (1 Request) | 40 Requests/Minute — bei vielen Gemeinden pro Seitenaufruf schnell erreicht |

**Empfehlung für jungegrueneluzern.ch:**

1. **Build-Zeit-Pipeline mit der STAC-API** für die Karten: aktuelles Item via `/search?collections=ch.swisstopo.swissboundaries3d&limit=1&sortby=-properties.datetime` finden, GeoPackage herunterladen, Gemeindeflächen extrahieren, vereinfachen (Verlustgeneralisierung; die Originalgeometrie ist mit ±0,5 m viel zu detailliert für SVG-Karten) und als kompaktes GeoJSON/TopoJSON ins Repo/CDN legen. Ergebnis: keine Laufzeit-Abhängigkeit von api3.geo.admin.ch, keine Rate-Limit-Risiken, schnelle Ladezeiten, funktioniert offline im Build.
2. **Aktualität:** beim Build einfach den neuesten Item-Stichtag nehmen; swisstopo veröffentlicht bei Gemeindefusionen eine Spezialnachführung (erkennbar an Items wie `swissboundaries3d_2022-05`, `2025-04`). Der Build kann vor der Konvertierung per `If-None-Match`/ETag bzw. per Item-Liste prüfen, ob es eine neuere Ausgabe gibt ([caching.html](https://docs.geo.admin.ch/download-data/stac-api/caching.html)).
3. Den **MapServer-`identify` nur behalten**, falls etwas zur Laufzeit interaktiv pro Klick abgefragt werden muss (z. B. Detail-Infos zu einer Gemeinde). Für das reine Rendern von Grenz-Geometrien ist er der falsche Mechanismus — swisstopo blockiert Clients, die Bulk-Downloads über `identify` fahren ([docs.geo.admin.ch/get-started/overview.html](https://docs.geo.admin.ch/get-started/overview.html)).

---

## 6. JavaScript-/Browser-relevante Hinweise

- **CORS: verifiziert, inklusive Asset-URLs.** Live-Test mit `Origin`-Header: Sowohl die STAC-API-Endpunkte als auch die Asset-Downloads auf `data.geo.admin.ch` antworten mit `Access-Control-Allow-Origin: *` und `Access-Control-Allow-Methods: GET, HEAD`. `fetch()` aus dem Browser funktioniert also ohne Proxy. Beachten: erlaubte Request-Header sind nur `Content-Type, Accept, Accept-Language` — keine Custom-Header setzen.
- **Dateigrössen:** Das Ro-GeoPackage ist ≈ 37 MB (Zip). Für einen Ladevorgang im Browser ungeeignet — unbedingt Build-Zeit konvertieren und stark vereinfachen. (Für Dateien > 50 GB bräuchte es Range-Requests, weil CloudFront dort `GET`/`HEAD` blockiert — [docs.geo.admin.ch/download-data/stac-api/large-assets.html](https://docs.geo.admin.ch/download-data/stac-api/large-assets.html); für unsere Grenzdaten irrelevant, aber gut zu wissen.)
- **Paginierung:** STAC-Seitennavigation läuft über `links` mit `rel: "next"`, die eine `cursor=<opaque>`-URL enthalten ([Live-Test](https://data.geo.admin.ch/api/stac/v1/search?collections=ch.swisstopo.swissboundaries3d&limit=2): next-Link `…&cursor=cD0xNjA4Njk%3D&limit=2`). Immer dem `next`-Link folgen statt eigene Page-Parameter zu erfinden; bei leeren Ergebnissen gibt es keinen `next`.
- **HTTP-Kompression:** Dateien zwischen 1 und 10 MB werden bei passendem `Accept-Encoding` automatisch gzip/brotli komprimiert (CloudFront); bereits gepackte Dateien wie unsere Zips nicht ([docs.geo.admin.ch/download-data/stac-api/compression.html](https://docs.geo.admin.ch/download-data/stac-api/compression.html)). `fetch()` verhandelt das transparent.
- **ETag/If-None-Match** ist auf allen Endpunkten verfügbar und für günstige Update-Checks zu empfehlen ([caching.html](https://docs.geo.admin.ch/download-data/stac-api/caching.html)).
- **Item-Ablauf:** Items und Assets bleiben standardmässig unbegrenzt verfügbar; ein `expires`-Property (nach Ablauf automatische Löschung) gibt es nur bei transitorischen Datensätzen — bei den Grenz-Ausgaben nicht relevant ([docs.geo.admin.ch/download-data/stac-api/item-expiration.html](https://docs.geo.admin.ch/download-data/stac-api/item-expiration.html)).
- **Fair Use aus dem Browser:** Da der `User-Agent` im Browser nicht gesetzt werden kann, gilt umso mehr: wenige Requests, Caching auf eigener Seite (die API sendet ohnehin `Cache-Control`), Bulk nie zur Laufzeit.

---

## 7. Empfohlene Tools und Libraries für den Konsum der STAC-API

Wichtig vorab: swisstopo empfiehlt **keine spezialisierten STAC-Client-Libraries** (weder `pystac-client` noch `stac-js` o. Ä.). Die Doku-Tutorials arbeiten mit rohem `curl` bzw. Python-Standardmitteln; benannte Frameworks betreffen Visualisierung und Kachel-Handling. Wir haben dazu alle Tutorial-Seiten von docs.geo.admin.ch sowie die Service-Beschreibung durchsucht (Suchbegriffe u. a. `pystac`, `stac-client`, `GDAL`, `ogr2ogr`, `tippecanoe`, `mapshaper`, `OpenLayers`, `Leaflet`, `QGIS`).

### 7.1 Was die swisstopo-Dokumentation konkret nennt

| Tool / Library | Wo genannt | Zweck im Kontext swisstopo |
| --- | --- | --- |
| **MapLibre** | [docs.geo.admin.ch/visualize-data/vector-tiles.html](https://docs.geo.admin.ch/visualize-data/vector-tiles.html) | Beispiel-Client für den Vector-Tiles-Dienst (Light Base Map) |
| **OpenLayers** + **ol-mapbox-style** | [vector-tiles.html](https://docs.geo.admin.ch/visualize-data/vector-tiles.html), [WMTS](https://docs.geo.admin.ch/visualize-data/wmts.html), [WMS](https://docs.geo.admin.ch/visualize-data/wms.html) | Beispiele für Vector Tiles und WMTS, inkl. Variante im LV95-Frame (EPSG:2056) |
| **QGIS** (bzw. «Quantum GIS») | [pmtiles.html](https://docs.geo.admin.ch/download-data/stac-api/pmtiles.html), [WMS](https://docs.geo.admin.ch/visualize-data/wms.html) | Desktop-GIS zum Einbinden der Dienste und PMTiles-Archive |
| **pmtiles** CLI + **pmtiles.js** | [pmtiles.html](https://docs.geo.admin.ch/download-data/stac-api/pmtiles.html) | Regionen aus PMTiles-Archiven extrahieren (`pmtiles extract`), lokal servieren (`pmtiles serve`), lokal im Browser lesen (`pmtiles.js`, `FileSource`) |
| **curl** | durchgängig in den Tutorials | Beispiel-Requests gegen MapServer und STAC-Assets |
| **Python** (`urllib.parse`, `requests`) | [identify-features.html](https://docs.geo.admin.ch/access-data/identify-features.html), [caching.html](https://docs.geo.admin.ch/download-data/stac-api/caching.html) | URL-Encoding bzw. Polling-Skript mit ETag/`If-None-Match` |
| **STAC Browser** | verlinkt von der API (`alternate`-Link jeder Collection, [Live-Test](https://data.geo.admin.ch/api/stac/v1/collections/ch.swisstopo.swissboundaries3d)) | Offizielle Browsing-UI, Instanz unter <https://data.geo.admin.ch/browser/index.html> |

**Nicht** genannt werden: `pystac-client` (Python), `stac-js`, GDAL/`ogr2ogr`, `tippecanoe`, `mapshaper` sowie Leaflet. Wer STAC-Standard-Client-Bibliotheken sucht, muss auf das STAC-Ökosystem ausweichen, nicht auf swisstopo-Doku.

### 7.2 Bewertung für JavaScript/Browser (unser Fall: interaktive SVG-Karten)

Alle untenstehenden Angaben npm-Registry, Live-Verifikation vom 15.12.2026:

| Package | Version | Lizenz | Unpacked-Grösse (npm) | Browser-tauglich |
| --- | --- | --- | --- | --- |
| [`maplibre-gl`](https://registry.npmjs.org/maplibre-gl/latest) | 6.22.0 | BSD-3-Clause | ≈ 30 MB | Ja (WebGL-Map-Framework) |
| [`ol` (OpenLayers)](https://registry.npmjs.org/ol/latest) | 10.11.0 | BSD-2-Clause | ≈ 13 MB | Ja (Map-Framework) |
| [`ol-mapbox-style`](https://registry.npmjs.org/ol-mapbox-style/latest) | 13.11.0 | BSD-2-Clause | ≈ 1,2 MB | Ja (Add-on zu `ol`) |
| [`pmtiles`](https://registry.npmjs.org/pmtiles/latest) | 4.5.0 | BSD-3-Clause | ≈ 380 KB | Ja (liest PMTiles-Archive, `FileSource`) |
| [`stac-js`](https://registry.npmjs.org/stac-js/latest) | 0.5.9 | Apache-2.0 | ≈ 160 KB | Ja (leichtgewichtiges STAC-Datenmodell, [github.com/moregeo-it/stac-js](https://github.com/moregeo-it/stac-js)) |
| [`@radiantearth/stac-browser`](https://registry.npmjs.org/@radiantearth/stac-browser/latest) | 4.0.1 | ISC | ≈ 960 KB | Ja, aber als eigenständige App (Vue) gedacht, nicht als Bibliothek ([github.com/radiantearth/stac-browser](https://github.com/radiantearth/stac-browser)) |
| [`mapshaper`](https://registry.npmjs.org/mapshaper/latest) | 0.8.23 | MPL-2.0 | — | Node-CLI (Browser-Build existiert, aber CLI ist der Normalfall) |

Einschätzung für jungegrueneluzern.ch:

- **MapLibre/OpenLayers sind überdimensioniert** für interaktive SVG-Karten von Kantonen/Gemeinden: Beide sind vollwertige Web-Mapping-Frameworks (WebGL/Canvas-Kachelwelten, jeweils mehrhundert-KB-Bundles), während wir wenige hundert Polygone statisch rendern. swisstopo nennt sie für seine **Dienste** (Vector Tiles, WMTS) — nicht als Voraussetzung für die STAC-API, die schliesslich nur REST + Datei-Downloads ist.
- **`pmtiles.js`** ist nur relevant, wenn wir Kachel-Hintergrundkarten (z. B. national maps offline) einbinden wollten — für Grenz-Polygone irrelevant.
- **`stac-js`** wäre die einzige sinnvolle Browser-Library für STAC-Metadaten (klein, Apache-2.0, aktiv). Brauchen wir aber nicht, wenn — wie in Abschnitt 5 empfohlen — die STAC-API nur zur Build-Zeit benutzt wird und im Browser nur das fertige GeoJSON/TopoJSON liegt. Ein einzelner `fetch()` auf `/search?…` reicht für den Build.
- **Lizenzmässig** sind alle genannten Packages (BSD/ISC/Apache/MPL) unproblematisch für eine Website.

### 7.3 Tooling für die Konvertierung (GeoPackage → GeoJSON/TopoJSON)

swisstopo empfiehlt hierfür **nichts Explizites** — die Tutorials behandeln Download und Formatliste, aber keine Weiterverarbeitung ([supported-media.html](https://docs.geo.admin.ch/download-data/stac-api/supported-media.html)); am nächsten kommt die PMTiles-Seite mit `pmtiles extract`, die aber nur Kachel-Archive betrifft ([pmtiles.html](https://docs.geo.admin.ch/download-data/stac-api/pmtiles.html)). De-facto-Standard ausserhalb der swisstopo-Doku:

- **GDAL/`ogr2ogr`** (`ogr2ogr -f GeoJSON out.geojson swissboundaries3d….gpkg`) — allgegenwärtig in der STAC-/Geo-Welt, aber von swisstopo nirgends benannt.
- **[`mapshaper`](https://github.com/mbloch/mapshaper)** (npm `mapshaper`, 0.8.23, MPL-2.0) — liest GeoPackage nicht direkt, aber GeoJSON/Shapefile: kombinierbar, z. B. `ogr2ogr` → `mapshaper -simplify 5% -o format=topojson`. Vorteil für uns: Generalisierung + TopoJSON-Export in einem Werkzeug, als npm-Dev-Dependency ohne Systeminstallation.
- Empfehlung (nicht von swisstopo, sondern unsere): **`ogr2ogr` zum Auslesen des GeoPackage, `mapshaper` für Vereinfachung + TopoJSON** — beides Build-Zeit-Tools im Node-Ökosystem, passend zum Stack der Website.

---

## Anhang: Alle verwendeten Quellen

- <https://docs.geo.admin.ch/download-data/stac-api/overview.html> — Übersicht, v0.9-Deprecation
- <https://docs.geo.admin.ch/download-data/stac-api/authentication.html> — Auth nur für Schreibzugriff
- <https://docs.geo.admin.ch/download-data/stac-api/caching.html> — ETag/If-None-Match, 2-h-Cache
- <https://docs.geo.admin.ch/download-data/stac-api/compression.html> — gzip/brotli-Verhalten
- <https://docs.geo.admin.ch/download-data/stac-api/large-assets.html> — 50-GB-CloudFront-Limit, Range-Requests
- <https://docs.geo.admin.ch/download-data/stac-api/item-expiration.html> — `expires`-Property
- <https://docs.geo.admin.ch/download-data/stac-api/supported-media.html> — Medientypen-Liste
- <https://docs.geo.admin.ch/get-started/overview.html> — Fair-Use-Regeln, STAC statt identify, 429/403-Verhalten
- <https://data.geo.admin.ch/api/stac/static/spec/v1/api.html> — OpenAPI/Spezifikation v1 (GET simple / POST full-featured search)
- <https://data.geo.admin.ch/api/stac/static/spec/v0.9/api.html> — Spezifikation v0.9 (u. a. `q`-Parameter-Doku)
- <https://www.geo.admin.ch/en/rest-interface-stac-api> — Endpoint-Übersicht, Collection/Item/Asset-Modell
- <https://www.geo.admin.ch/en/change-limits-fair-use> — Fair-Use-Limits ab 2025 (40 req/min, 21 Mio/Jahr)
- <https://www.geo.admin.ch/en/general-terms-of-use-fsdi/> — General Terms of Use FSDI (kostenlos, keine Registrierung, geocat.ch «Legal restrictions»)
- <https://www.swisstopo.admin.ch/de/landschaftsmodell-swissboundaries3d> — Produktseite swissBOUNDARIES3D (Layer, Formate, LV95, Nachführung)
- <https://www.swisstopo.admin.ch/de/faq-kostenlose-geodaten> — Lizenz: freie Nutzung, Quellenangabe «© swisstopo», keine CC-Lizenzen
- <https://opendata.swiss/de/dataset/swissboundaries3d> — opendata.swiss-Eintrag (jährliche Aktualisierung)
- <https://docs.geo.admin.ch/download-data/stac-api/pmtiles.html> — PMTiles-Archive, `pmtiles` CLI, `pmtiles.js`, QGIS
- <https://docs.geo.admin.ch/visualize-data/vector-tiles.html> — MapLibre- und OpenLayers/ol-mapbox-style-Beispiele
- <https://docs.geo.admin.ch/visualize-data/wmts.html> — OpenLayers-Beispiele (inkl. LV95/EPSG:2056)
- <https://docs.geo.admin.ch/visualize-data/wms.html> — OpenLayers-, QGIS-/ArcGIS-Beispiele
- <https://registry.npmjs.org/pmtiles/latest>, <https://registry.npmjs.org/maplibre-gl/latest>, <https://registry.npmjs.org/ol/latest>, <https://registry.npmjs.org/ol-mapbox-style/latest>, <https://registry.npmjs.org/stac-js/latest>, <https://registry.npmjs.org/@radiantearth/stac-browser/latest>, <https://registry.npmjs.org/mapshaper/latest> — Versions-, Lizenz- und Grössenverifikation (15.12.2026)
- <https://github.com/radiantearth/stac-browser> und <https://github.com/moregeo-it/stac-js> — Repos der JS-STAC-Tools
- Live-Tests (15.12.2026): Landing Page, `/collections`, Collection-/Item-/Asset-URLs von `ch.swisstopo.swissboundaries3d`, `/search`-Filter (`bbox`, `datetime`, `collections`, `sortby`, `cursor`, negatives `q`-Test), `curl`-Header-Checks (CORS, Content-Length, Cache-Control, ETag), npm-Registry-Abfragen
