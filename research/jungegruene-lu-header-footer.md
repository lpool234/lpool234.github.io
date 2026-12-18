# Recherche: jungegruene.ch/lu/ — Header & Footer als Vorbild

**Stand der Erhebung:** 2026 (Live-Fetch via curl). **Primärquelle:** https://jungegruene.ch/lu/ (HTML), sowie die dort verlinkten Assets (CSS, Fonts, Logo).

---

## 1. Plattform / CMS

- **TYPO3 CMS.** Belege: `<meta name="generator" content="TYPO3 CMS">` und der TYPO3-Kommentarblock am Anfang von `<head>` (https://jungegruene.ch/lu/, Zeilen 4–8); TYPO3-typische Pfade `/typo3temp/assets/css/...` und `/fileadmin/_processed_/...` im selben HTML.
- **Bundling:** Alle Styles liegen in einer Tailwind-CSS-Datei: `/_assets/ceea055a178fb1b09f5e774072fbb21f/Css/layout.min.css?1795698603` (Tailwind-Utilities wie `lg:hidden`, `bg-white`, plus `!important`-Overrides — Beleg: `<link rel="stylesheet">` im HTML + Klassennamen im Markup). Daneben eine kleine TYPO3-Frontend-Basis-CSS: `/typo3temp/assets/css/7015c8c4ac5ff815b57530b221005fc6.css?1785331900` (nur `ce-*`-Content-Styles, für Header/Footer irrelevant).
- **JS:** Ein einziges Bundle `/_assets/ceea055a178fb1b09f5e774072fbb21f/JavaScript/Dist/scripts.js?1795698604` (Beleg: `<script src=...>` am Ende des `<body>`). Enthält **Alpine.js** (9 Treffer für `Alpine` in scripts.js) — wird für das mobile Akkordeon-Menü gebraucht (`x-data`, `x-show`, `@click` im HTML).
- **Sprachversion:** `<html lang="de-CH">`; die Seite ist der Kanton-Auftritt «Junge Grüne Luzern» innerhalb der nationalen TYPO3-Instanz (Canonical `https://jungegruene.ch/lu/`).
- **Relevanz für uns:** Es gibt keine offizielle Embed-API. Der Header/Footer sind aber **normales, gut kopierbares HTML + Tailwind-Utilities + ein kleines Vanilla-JS-Snippet**. Für einen statischen Nachbau reicht es, das Markup zu reproduzieren und die paar gebrauchten Utility-Klassen selbst zu definieren.

## 2. Header

### Struktur (Beleg: `<nav class="bg-white shadow z-20 sticky top-0" aria-label="Main">`, https://jungegruene.ch/lu/, Zeile 36)

- **Sticky:** Ja — `sticky top-0`, `z-20`, weisser Hintergrund (`bg-white`) mit leichtem Schatten (`shadow` = `0 1px 3px 0 rgba(0,0,0,.1), 0 1px 2px -1px rgba(0,0,0,.1)`, Beleg: `.shadow{...}` in layout.min.css).
- **Container:** `max-w-8xl mx-auto px-2 sm:px-4 lg:px-8`, innere Zeile `flex justify-between h-16` (64 px Höhe). `max-w-8xl` ist ein Custom-Wert: `max-width: 90rem` (Beleg: `.max-w-8xl{max-width:90rem!important}` in layout.min.css).
- **Logo links:** `<a href="/" title="homepage">` → `<img class="block h-12 w-auto" src="/_assets/ceea055a178fb1b09f5e774072fbb21f/Images/logo-green-de.svg" alt="Logo">` (48 px hoch). Auf der /lu/-Seite zeigt der Logo-Link auf `/` (nationale Startseite), nicht auf `/lu/`.
- **Desktop-Navigation** (ab `lg`, d. h. ≥1024 px; `hidden lg:ml-6 lg:flex lg:space-x-8 text-lg`):
  - Top-Level-Einträge (Beleg: `<a id="desktop-nav-inactive-N">` bzw. `<button id="desktop-nav-N">`, Zeilen 62–395):

    | Label | Typ | Ziel |
    |---|---|---|
    | Luzern | direkter Link (`jungegruenech-desktopnav-direct`) | `https://jungegruene.ch/lu/luzern` |
    | Personen | Dropdown-Button | Flyout: Co-Präsidium `/lu/ueber-uns/co-praesidium`, Vorstand `/lu/vorstand`, Parlamentarier*innen `/lu/parlamentarierinnen`, Statuten `/lu/ueber-uns/statuten` |
    | Aktuelles | Dropdown-Button | Flyout: Agenda `/lu/aktuelles/agenda`, Parolen `/lu/parolen`, Blog `/lu/blog`, Medienmitteilungen `/lu/medienmitteilungen` |
    | Spenden | direkter Link | `https://jungegruene.ch/lu/100er-club` |
    | Kontakt | direkter Link | `https://jungegruene.ch/lu/kontakt` |

  - **Desktop-Dropdown («Flyout»):** Beim Klick auf «Personen»/«Aktuelles» öffnet JS ein **fast vollflächiges Panel**: `fixed bg-white z-20 top-20 right-5 bottom-5 left-5 hidden lg:hidden p-4 shadow-lg drop-shadow-lg text-base flex-row justify-center`, Inhalt zentriert, Unterpunkte in Spalten (`flex flex-col pr-12`), Links in `text-xl font-bold text-magenta hover:text-magenta-800`. Toggle-Vanilla-JS: Inline-`<script>` im HTML (Zeilen 915–1065), tauscht `lg:hidden` ↔ `lg:flex` anhand der IDs `desktop-nav-flyout-N`. Hinweis: Im produzierten CSS existiert keine Klasse `.text-magenta-800` (grep in layout.min.css: 0 Treffer) — der Hover fällt praktisch auf Magenta zurück.
  - Direkt-Links (Luzern, Spenden, Kontakt) haben Klasse `jungegruenech-desktopnav-direct`; die Click-Handler springen bei diesen früh raus (Inline-Script, `if (...classList.contains("jungegruenech-desktopnav-direct")) return;`).
  - **Link-Styling Top-Level:** `no-underline border-transparent hover:border-magenta text-black hover:text-magenta inline-flex items-center px-1 pt-1 border-b-2` — also schwarzer Text, 2-px-Unterstreichung, die bei Hover **magenta** wird; Fokus-Ring in Magenta.
- **CTA rechts:** «Mitmachen»-Button, `hidden lg:ml-4 lg:flex lg:items-center` → `<a class="... bg-magenta ... rounded-md py-2 px-4 text-base font-medium text-white hover:bg-white hover:text-magenta hover:border-magenta ..." href="/ueber-uns/mitmachen/mitglied-werden">Mitmachen</a>` (Zeilen 360–380). Magenta-Fläche, weisser Text, `rounded-md` (0.375rem), Hover invertiert zu Weiss/Magenta. Ziel: `https://jungegruene.ch/ueber-uns/mitmachen/mitglied-werden` (nationaler Pfad, **ohne** `/lu`).
- **Mobile (unter `lg`):** Burger-Button `lg:hidden`, `rounded-md text-black`, zwei inline SVGs (Heroicons `outline/menu` und `outline/x`), IDs `mobile-menu-button`, `mobile-menu-button-closed`, `mobile-menu-button-open`. Toggle-Logik im selben Inline-Script: setzt `aria-expanded`, zeigt `#mobile-menu` (`hidden` ↔ `flex`) und **sperrt Body-Scroll** (`document.body.style.overflow = "hidden"`).
- **Mobiles Menü-Panel:** `<div id="mobile-menu" class="lg:hidden hidden text-2xl fixed z-20 top-16 bottom-0 right-0 left-0 bg-white flex-col justify-between overflow-y-auto">` — also unterhalb des 64-px-Headers vollflächig fixiert, weiss, scrollbar.
  - Ganz oben: Link «Mitglied werden» in `text-magenta font-madabold` mit magenta `<hr>`.
  - **Akkordeon:** Alpine.js (`x-data="{ openItemIndex: -1 }"`). Geschlossene Ebene: Top-Level-Links (`text-black font-magabold`… genauer `font-madabold`), getrennt durch gestrichelte graue Linien (`hr class="border-t border-gray-300 border-dashed"`). Offene Sektion zeigt einen «Zurück»-Kopf in Magenta mit Pfeil-Icon (SVG `d="M9 15 3 9m0 0 6-6M3 9h12a6 6 0 0 1 0 12h-3"`) und `hr border-magenta`; darunter die Unterpunkte.
  - Unten im Panel: mobiler Sprachwähler-Container (auf /lu/ **leer** — nur eine Sprache, Beleg: «Only show non-active languages»-Loop ohne Einträge, Zeilen 876–906).
- **Sprachumschaltung Desktop:** Container vorhanden (Zeilen 465–471, `ml-4 relative flex-shrink-0 text-black`, Trenner-`|` via `[&>.language-item:not(:first-child)]:before:content-['|']`), auf /lu/ ebenfalls **leer** — die LU-Seite ist einsprachig de. Für unseren Nachbau: Muster vorhanden, aber keine sichtbaren Sprachlinks.
- **Breadcrumbs** (direkt unter dem Header, nicht Teil davon): `Home` → `https://jungegruene.ch/`, `Kantone` → `https://jungegruene.ch/kantone`, dann «Luzern» (aktuell, Zeilen 1095–1115) — Hinweis darauf, dass /lu/ in der nationalen Site-Hierarchie liegt.

## 3. Footer

Beleg: `<footer class="bg-white mt-12" aria-labelledby="footer-heading">`, https://jungegruene.ch/lu/, Zeilen 1509–1655.

- **Layout:** Weisser Hintergrund, Container `max-w-8xl mx-auto py-12 px-4 sm:px-6 lg:py-16 lg:px-8`. Raster: `lg:grid lg:grid-cols-3 lg:gap-8`, linke 2 Spalten (`lg:col-span-2`) enthalten wiederum `sm:grid sm:grid-cols-3` — effektiv **3 Inhaltsspalten** (mobil gestapelt):
  1. **Kontakt:** `<h3 class="font-madabold text-green">Junge Grüne Kanton Luzern</h3>` + Text in `text-base text-gray-500`: `sekretariat@jungegrueneluzern.ch` (nicht verlinkt, reiner Text!), `Brüggligasse 9, 6004 Luzern`, `IBAN CH24 0839 0038 5598 1000 5`.
  2. **Rechtliches:** Links `Impressum` → `/impressum`, `Datenschutz` → `/datenschutz` (nationale Pfade, relativ!). Styling: `text-base text-gray-500 hover:text-gray-900 no-underline`.
  3. **Engagiere dich:** `Mitglied werden` → `/ueber-uns/mitmachen/mitglied-werden`, `Spenden` → `/ueber-uns/mitmachen/spenden` (gleiche Link-Styling-Klasse).
- **Untere Zeile:** `mt-8 border-t border-gray-200 pt-8 sm:flex sm:items-center sm:justify-between` mit `© Junge Grüne` in `text-base text-gray-400`. Ein Social-Media-Block (Facebook/Instagram/Twitter-SVG-Icons) ist **komplett auskommentiert** (HTML-Kommentar im Footer-Quelltext) — im Live-Footer also **keine Social-Icons**.
- **Kein Logo im Footer**, keine Newsletter-Anmeldung, keine zusätzlichen Navigationslisten.

## 4. Styling / Design-Tokens

Quelle: `/_assets/ceea055a178fb1b09f5e774072fbb21f/Css/layout.min.css?1795698603` (Tailwind-Build mit `!important`-Overrides).

### Farben

| Zweck | Wert | CSS-Beleg (layout.min.css) |
|---|---|---|
| Grün (Marke, Footer-Headlines) | `rgb(130 182 35)` = `#82B623` | `.text-green`, `.bg-green` |
| Magenta (Akzent, Hover, CTA) | `rgb(225 0 120)` = `#E10078` | `.text-magenta`, `.bg-magenta`, `.jungegruenech-heading-span-magenta` |
| Text schwarz | `text-black` (Tailwind-Default `#000`/`rgb(0 0 0)`) | Markup-Klasse |
| Grau Footer-Text | `rgb(107 114 128)` = `#6B7280` (gray-500) | `.text-gray-500` |
| Grau Copyright | gray-400 = `#9CA3AF` | `.text-gray-400` |
| Grau Hover Rechtliches | gray-900 = `#111827` | Markup `hover:text-gray-900` |
| Trennlinien Footer | gray-200 = `#E5E7EB`, mobile Menü gray-300 = `#D1D5DB` | `.border-gray-200`, `.border-gray-300` |
| Hero-Verlauf Grün/Magenta | `#82b623` / `#e10078` (nur Seitenkopf-Bild-Headline) | `.jungegruenech-heading-span-green/-magenta` |

### Typografie

- **Grundschrift:** `font-family: Mada, sans-serif` auf `html` (Beleg: `html{...font-family:Mada,sans-serif...}` in layout.min.css).
- **Fett/Headlines im Header & Footer:** `.font-madabold{font-family:"Mada Bold",Mada,sans-serif!important}`.
- **Hero-Headline (nicht Header):** `font-family:"Bowlby One SC",Mada,sans-serif` (`.jungegruenech-heading-h`) — für Header/Footer irrelevant, aber Teil der CI.
- **Font-Laden:** lokal via `@font-face`, **kein Google Fonts/Typekit**:
  - `@font-face{font-family:Mada;src:url(../Fonts/Mada-Regular.ttf)}`
  - `@font-face{font-family:"Mada Bold";src:url(../Fonts/Mada-Bold.ttf)}`
  - `@font-face{font-family:"Bowlby One SC";src:url(../Fonts/BowlbyOneSC-Regular.ttf)}`
  - Aufgelöst (alle HTTP 200, geprüft am Fetch-Tag):
    - `https://jungegruene.ch/_assets/ceea055a178fb1b09f5e774072fbb21f/Fonts/Mada-Regular.ttf`
    - `https://jungegruene.ch/_assets/ceea055a178fb1b09f5e774072fbb21f/Fonts/Mada-Bold.ttf`
    - `https://jungegruene.ch/_assets/ceea055a178fb1b09f5e774072fbb21f/Fonts/BowlbyOneSC-Regular.ttf`

### Radien / Schatten / Breakpoints

- `rounded-md` = `border-radius: 0.375rem` (CTA, Burger); Formulare `rounded` 0.375–0.5rem. Header/Footer selbst sind **eckig** (kein Radius).
- Header-Schatten: `shadow` = `0 1px 3px 0 rgba(0,0,0,.1), 0 1px 2px -1px rgba(0,0,0,.1)`; Flyout-Panel `shadow-lg` + `drop-shadow-lg`.
- **Breakpoints = Tailwind-Defaults** (Beleg: `@media (min-width:…)`-Auftreten in layout.min.css): `sm` 640 px, `md` 768 px, `lg` 1024 px, `xl` 1280 px, `2xl` 1536 px. Der entscheidende Schalter Header desktop/mobil ist **`lg` = 1024 px**.

## 5. Konkrete Asset-URLs

| Asset | URL | Status |
|---|---|---|
| Logo DE (SVG, 317.5×195.6 viewBox) | `https://jungegruene.ch/_assets/ceea055a178fb1b09f5e774072fbb21f/Images/logo-green-de.svg` | 200 |
| Logo FR | `https://jungegruene.ch/_assets/ceea055a178fb1b09f5e774072fbb21f/Images/logo-green-fr.svg` | 200 |
| Favicon | `https://jungegruene.ch/_assets/ceea055a178fb1b09f5e774072fbb21f/Icons/favicon.ico` | verlinkt im HTML |
| Mada Regular (TTF) | `https://jungegruene.ch/_assets/ceea055a178fb1b09f5e774072fbb21f/Fonts/Mada-Regular.ttf` | 200 |
| Mada Bold (TTF) | `https://jungegruene.ch/_assets/ceea055a178fb1b09f5e774072fbb21f/Fonts/Mada-Bold.ttf` | 200 |
| Bowlby One SC (TTF) | `https://jungegruene.ch/_assets/ceea055a178fb1b09f5e774072fbb21f/Fonts/BowlbyOneSC-Regular.ttf` | 200 |
| Tailwind-CSS | `https://jungegruene.ch/_assets/ceea055a178fb1b09f5e774072fbb21f/Css/layout.min.css` | 200 |
| JS-Bundle (Alpine) | `https://jungegruene.ch/_assets/ceea055a178fb1b09f5e774072fbb21f/JavaScript/Dist/scripts.js` | 200 |

⚠️ Der Segment-Hash `ceea055a178fb1b09f5e774072fbb21f` in `/_assets/…` ist ein TYPO3-Build-Hash — bei einem Redesign/Abräumen der Alt-Instanz können sich alle URLs ändern. Für unseren statischen Nachbau: **Assets herunterladen und lokal einbinden**, nicht hotlinken.

## 6. Technische Randbedingungen für Verlinkung

- **Absolute vs. relative Links:** Die Seite mischt beides. Auf /lu/ sind die Kanton-Links relativ (`/lu/luzern`), Rechts-/Aktions-Links relativ zur nationalen Domain (`/impressum`, `/ueber-uns/mitmachen/mitglied-werden`), Breadcrumbs absolut (`https://jungegruene.ch/`). **Für unseren statischen Aufbau:** vollständige absolute URLs (`https://jungegruene.ch/lu/...`) verwenden — funktionieren unabhängig vom Pfad-Kontext.
- **`target`:** 25 Links mit `target=""` (leer, = gleiches Fenster), genau **1** `target="_blank"` — der Instagram-Link `https://www.instagram.com/jungegrueneluzern/` mit `rel="noreferrer"` (Zeile 1413, im Inhaltsbereich). Normale Navigation öffnet also im selben Tab; nur externe Social-Links in neuem Tab.
- **Keine Abhängigkeit unserer Seite von ihrem JS nötig:** das Menü-Verhalten besteht aus (a) einem kleinen Vanilla-Toggle-Script (direkt aus dem HTML kopierbar/adaptierbar) und (b) Alpine.js für das mobile Akkordeon — beides können wir ohne ihr Bundle nachbauen (Vanilla-JS-Toggle reicht; fürs Akkordeon genügt ein Klassen-Toggle).
- **Copyright/Marken:** Logo, Farbwerte und Fonts sind die CI der Grünen Schweiz/Jungen Grünen; bei Übernahme sollten wir das Logo lokal hosten und die Verwendung mit dem Kanton abklären (Pflicht hinter dem Link zur Logo-Datei nicht einsehbar).
- Die TYPO3-Asset-Hash-URLs (`/_assets/<hash>/…`) und `?17…`-Timestamps sind Cache-Buster; nicht auf Stabilität der Query-Params verlassen (Assets ohne Query laden problemlos, HTTP 200).

---

## Empfehlung für den Nachbau

1. **Eigenständige statische Umsetzung, kein Hotlinking.** Header/Footer als eigenes HTML/CSS (Tailwind nicht zwingend — die gebrauchten Utilities lassen sich in ~150 Zeilen handgeschriebenem CSS abbilden). Logo (`logo-green-de.svg`) und Fonts (Mada Regular/Bold als WOFF2 konvertieren oder TTF übernehmen) herunterladen und unter `/assets/` lokal einbinden.
2. **Design-Tokens übernehmen:** Grün `#82B623`, Magenta `#E10078`, Grautöne `#6B7280`/`#9CA3AF`/`#E5E7EB`, Schrift «Mada» (+ «Mada Bold» für Headlines), Header 64 px hoch, weiss mit `shadow`, sticky, Inhalt max. 90 rem breit.
3. **Header-Struktur:** Links Logo (48 px hoch, Link auf unsere Startseite), Desktop-Menü ab 1024 px: Luzern, Personen (Dropdown), Aktuelles (Dropdown), Spenden, Kontakt — Top-Level-Links mit 2-px-Unterstreichung, Hover Magenta; rechts der «Mitmachen»-CTA (magenta, `rounded-md`, Hover-Invert). Verweise auf die echten Ziele in absoluter Form, z. B. `https://jungegruene.ch/lu/vorstand`, `https://jungegruene.ch/lu/aktuelles/agenda` usw. (Liste oben in Abschnitt 2).
4. **Mobil (unter 1024 px):** Burger (Heroicon-Menu/X-SVGs, `aria-expanded`), vollflächiges weisses Panel unter dem Header (`fixed top-16 bottom-0`), Body-Scroll sperren; «Mitglied werden»-Link in Magenta oben, Top-Level-Links durch gestrichelte graue Linien getrennt. Statt Alpine.js genügt ein kleines Vanilla-Script mit Klassen-Toggle; das Zwei-Ebenen-Akkordeon mit «Zurück»-Kopf optional nachbauen oder Unterpunkte einfach aufklappen.
5. **Footer:** weiss, 3 Spalten (ab `sm` 2-spaltig gerastert, mobil gestapelt): (a) Kontakt — Junge Grüne Kanton Luzern, sekretariat@jungegrueneluzern.ch, Brüggligasse 9, 6004 Luzern (IBAN optional), Headlines in Grün/Mada Bold; (b) Rechtliches — Impressum, Datenschutz; (c) Engagiere dich — Mitglied werden, Spenden. Darunter Trennlinie (gray-200) und «© Junge Grüne» in gray-400. Links in gray-500 mit Hover gray-900. Social-Icons gibt es im Original nicht mehr — wir können bewusst darauf verzichten oder (abweichend) den Instagram-Account `https://www.instagram.com/jungegrueneluzern/` mit `target="_blank" rel="noreferrer"` verlinken.
6. **Robustheit:** Absolute URLs zu `jungegruene.ch` verwenden; die `/_assets/<hash>/…`-Pfade nur als Download-Quelle, nie als Live-Referenz. Beim Nachbau barrierefrei bleiben (`aria-label="Main"`, `aria-controls`/`aria-expanded` am Burger, sichtbare Fokus-Ringe in Magenta).
