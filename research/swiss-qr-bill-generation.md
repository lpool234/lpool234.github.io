# Swiss QR-Rechnung (QR-bill) programmatisch generieren: SPC-Payload, QR-Bild, Validierung, Bibliotheken

> Recherche vom 29.12.2026 · ausschliesslich Primärquellen: die offiziellen SIX-Dokumente «Swiss Implementation Guidelines for the QR-bill» (IG) und «Style Guide QR-bill» (six-group.com / paymentstandards.ch), das offizielle SIX-Validierungstool samt User Guide, sowie die Repos/Docs der vorgestellten Bibliotheken. Jede Aussage ist mit der Quell-URL belegt.

**Kontext:** jungegrueneluzern.ch möchte für Spenden eine QR-Rechnung generieren (offener Betrag, CHF, Konto CH24 0839 0038 5598 1000 5, creditor «Junge Grüne Kanton Luzern, Brügligasse 9, 6004 Luzern, CH»). Diese Recherche beantwortet Payload-Struktur, Bild-Anforderungen, Validierung und konkrete Bibliotheken.

---

## 1. SPC-Payload-Struktur (Schweizer QR-Code)

Quelle: SIX, *Swiss Implementation Guidelines for the QR-bill*, Version 2.4: <https://www.six-group.com/dam/download/banking-services/standardization/qr-bill/ig-qr-bill-v2.4-en.pdf> (ältere stabile Version 2.3: <https://www.six-group.com/dam/download/banking-services/standardization/qr-bill/ig-qr-bill-v2.3-en.pdf>); Übersicht: <https://www.paymentstandards.ch/en/standards/qr-bill.html>

Der Payload ist ein **Textblock aus 31–32 Zeilen** (Felder), getrennt durch **CR+LF**; laut IG ist statt CR+LF auch **LF allein** zulässig. Kodierung: **ISO-8859-1 (Latin-1)** (Coding Type `1` im Header — NICHT UTF-8). Leere Felder **müssen als leere Zeilen присутств** sein, damit die Position der Folgefelder stimmt.

| Zeilen | Block | Feld | Format / Länge |
| --- | --- | --- | --- |
| 1 | Header | `SPC` | fix, «Swiss Payments Code» |
| 2 | Header | Version | `0200` |
| 3 | Header | Coding Type | `1` = ISO-8859-1 (Latin-1) |
| 4 | Konto | IBAN des Creditor | 21 Zeichen, CH/LI, ohne Leerzeichen, Checksumme mod-97 |
| 5–11 | Creditor | Coding Type (`K` oder `S`), Name, Adresszeile 1 (bzw. Strasse), Adresszeile 2 (bzw. Hausnummer), PLZ, Ort, Land | K = kombinierte Adresse (2 Adresszeilen), S = strukturiert (Strasse + Hausnummer getrennt); Name max. 70, Adresse max. 70, Hausnr. max. 16, PLZ max. 16, Ort max. 35, Land 2 Buchstaben (ISO 3166-1 alpha-2, z. B. `CH`) |
| 12–18 | Ultimate Creditor | 7 Felder wie Creditor | aktuell **immer leer** lassen |
| 19 | Betrag | Amount | optional; leer = **offener Betrag**; max. 15 Zeichen inkl. Dezimalpunkt, Punkt als Dezimaltrennzeichen, keine Tausendertrennzeichen |
| 20 | Betrag | Währung | `CHF` oder `EUR` (3 Zeichen) |
| 21–27 | Ultimate Debtor | 7 Felder wie Creditor | optional, meist leer |
| 28 | Referenz | Referenztyp | `QRR`, `SCOR` oder `NON` |
| 29 | Referenz | Referenzwert | QRR: exakt 27 Ziffern (inkl. Prüfziffer, mod-10 rekursiv); SCOR: ISO 11649 «RF» + 2 Prüfziffern + bis 21 alphanumerisch (max. 25 Zeichen); NON: **leer** |
| 30 | Additional Information | Unstructured Message | max. 140 Zeichen (mit Zeile 31 zusammen max. 140) |
| 31 | Additional Information | Billing Information (StrdBkgInf) | optional, strukturierte Rechnungsinfo |
| 31/32 | Trailer | `EPD` | letzte Zeile, fix |

**Referenztypen und IBAN-Abhängigkeit** (IG v2.4): Eine **QR-IBAN** (IID-Bereich **30000–31999**) ist ausschliesslich mit Referenztyp **QRR** zulässig. Eine **reguläre IBAN** ist mit **SCOR** oder **NON** zulässig; QRR mit regulärer IBAN (bzw. SCOR/NON mit QR-IBAN) wird von den Banken abgelehnt.

---

## 2. Anforderungen an das QR-Bild

Quelle: SIX, *Style Guide QR-bill*: <https://www.six-group.com/dam/download/banking-services/standardization/qr-bill/style-guide-qr-bill-en.pdf> (deutsche Fassung: <https://www.six-group.com/dam/download/banking-services/standardization/qr-bill/style-guide-qr-bill-de.pdf>)

- **QR-Code-Grösse im Druck:** immer **46 × 46 mm** (ohne Ruhezone), unabhängig von der QR-Version.
- **Ruhezone (Quiet Zone):** weisse Fläche um den Code auf allen Seiten, **mindestens 5 mm**.
- **Fehlerkorrektur-Level:** **M** (Pflicht).
- **Schweizerkreuz:** zentriert über dem Code, **7 × 7 mm**, schwarzes Kreuz auf weissem Grund.
- **Minimale Modulgrösse:** 0.4 mm (bei 46 × 46 mm entspricht das je nach Version ca. 0,4–0,5 mm pro Modul; für den Druck entsprechend skalieren, damit das Bild die geforderte reale Grösse erreicht).

---

## 3. Offizieller Validator

- SIX-Tools-Seite mit Verweis auf das Validierungsportal: <https://www.six-group.com/en/products-services/banking-services/payment-standardization/expertise/tools.html>
- Offizielles Handbuch: SIX, *Validation of a Swiss QR Code – User Guide*: <https://www.six-group.com/dam/download/banking-services/standardization/validation-swiss-qr-code-user-guide-en.pdf>

Das offizielle SIX-Validierungstool («Validation of a Swiss QR Code», Portal gelistet auf der Tools-Seite, erreichbar über <https://qr-validation.iso-payments.ch/>) nimmt **Bilddateien (PNG/JPG) oder Textdateien** entgegen und prüft den QR-bill gemäss IG: Dekodierbarkeit des QR-Codes, Payload-Struktur (Header `SPC`/`0200`/Coding, Feldreihenfolge, EPD-Trailer), IBAN-Prüfziffer (mod-97) und QR-IBAN-IID-Bereich, Referenztyp-/Referenz-Kombination inkl. QRR-Prüfziffer (mod-10 rekursiv) und SCOR (ISO 11649), Adressfelder und deren Längen, Betrag/Währung sowie die «Additional Information».

---

## 4. Bibliotheken (Primärquellen: offizielle Repos/Docs)

| Sprache | Bibliothek | Offizielle Quelle |
| --- | --- | --- |
| Python | `qrbill` (claudep/swiss-qr-bill) | PyPI: <https://pypi.org/project/qrbill/> · Repo: <https://github.com/claudep/swiss-qr-bill> (Spiegel: <https://codeberg.org/claudep/swiss-qr-bill>) |
| Python | `chqr` (balsigergil) | PyPI: <https://pypi.org/project/chqr/> · Repo: <https://github.com/balsigergil/chqr> (gemäss README konform mit IG v2.3) |
| JavaScript | `swissqrbill` (schoero) | npm: <https://www.npmjs.com/package/swissqrbill> · Repo/Docs: <https://github.com/schoero/swissqrbill> |
| JavaScript | `@qr-bill/core` (qr-bill) | Repo: <https://github.com/qr-bill/qr-bill> (laut README IG v2.4, zero dependencies, Node + Browser) |

### Minimalbeispiel Python (`qrbill`)

```python
from qrbill import QRBill

bill = QRBill(
    account='CH2408390038559810005',          # reguläre IBAN -> Referenztyp NON/SCOR
    creditor={
        'name': 'Junge Grüne Kanton Luzern',
        'street': 'Brügligasse 9',
        'pcode': '6004',
        'city': 'Luzern',
        'country': 'CH',
    },
    amount=None,                              # None = offener Betrag
    currency='CHF',
    reference_type='NON',                      # kein Referenzwert nötig
    additional_information='Spende Junge Grüne Luzern',
)
bill.as_svg('qrbill.svg')                      # SVG (Vektor, ideal für Druck)
```

### Minimalbeispiel JavaScript (`swissqrbill`, Node oder Browser)

```javascript
import { SwissQRBill } from 'swissqrbill';

const bill = new SwissQRBill({
  account: 'CH2408390038559810005',
  creditor: {
    name: 'Junge Grüne Kanton Luzern',
    street: 'Brügligasse 9',
    postalCode: '6004',
    city: 'Luzern',
    country: 'CH',
  },
  currency: 'CHF',
  // amount weglassen = offener Betrag
  referenceType: 'NON',
  message: 'Spende Junge Grüne Luzern',
});

bill.save('qrbill.pdf'); // auch .svg / .png möglich (gemäss README/Docs)
```

Beide Beispiele erzeugen einen gültigen QR-bill für den offenen Betrag; das fertige Bild/Fullbill sollte anschliessend mit dem offiziellen SIX-Validator (Abschnitt 3) geprüft werden.

---

## 5. Gotchas

- **QR-IBAN vs. reguläre IBAN:** QR-IBANs haben eine IID im Bereich **30000–31999** und erfordern zwingend Referenztyp **QRR** (27-stellig). Unser Konto **CH24 0839 …** hat die IID 08390 → **reguläre IBAN**, daher ist **QRR nicht zulässig**; Referenztyp **NON** (leer) oder **SCOR** (ISO 11649, «RF…») verwenden. Quelle: IG v2.4, <https://www.six-group.com/dam/download/banking-services/standardization/qr-bill/ig-qr-bill-v2.4-en.pdf>
- **Kodierung/Zeilenenden:** Payload ist ISO-8859-1 (Latin-1); als Zeilentrenner gilt CR+LF, LF allein ist laut IG ebenfalls zulässig. Keine BOM verwenden.
- **Feldlängen:** Name/Adresszeilen max. 70 Zeichen, Hausnummer max. 16, PLZ max. 16, Ort max. 35, Land exakt 2 Zeichen; IBAN exakt 21 Zeichen **ohne Leerzeichen**; Betrag max. 15 Zeichen (Punkt als Dezimaltrennzeichen, keine Tausendertrennzeichen); Unstructured Message + Billing Information zusammen max. 140 Zeichen; Währung nur `CHF` oder `EUR`.
- **Großschreibung:** IBAN, Ländercode (z. B. `CH`), Referenztyp (`QRR`/`SCOR`/`NON`) und Header (`SPC`, `EPD`) sind fixed uppercase; QRR-Referenzen sind rein numerisch, SCOR beginnt mit `RF` + 2 Prüfziffern (ISO 11649).
- **Leere Felder:** Feldpositionen sind fix — leere optionale Felder (Ultimate Creditor, Ultimate Debtor, Referenz bei NON, Betrag bei offenem Betrag) müssen als **leere Zeilen** im Payload stehen; das Abschneiden von End-Leerzeilen kann Validatoren/Scanner stören. Der Payload endet immer mit der Zeile `EPD`.
- **Erlaubte Zeichen:** laut IG Basic Latin + Latin-1 Supplement + Latin Extended-A (u. a. ȘșȚț, €) — Umlaute (z. B. «Grüne») sind in Latin-1 als Einzelbyte enthalten.

---

## Quellenverzeichnis (Primärquellen)

- SIX, Swiss Implementation Guidelines for the QR-bill v2.4 (EN): <https://www.six-group.com/dam/download/banking-services/standardization/qr-bill/ig-qr-bill-v2.4-en.pdf>
- SIX, Implementation Guidelines v2.3 (EN): <https://www.six-group.com/dam/download/banking-services/standardization/qr-bill/ig-qr-bill-v2.3-en.pdf>
- SIX, Style Guide QR-bill (EN): <https://www.six-group.com/dam/download/banking-services/standardization/qr-bill/style-guide-qr-bill-en.pdf>
- SIX, Validation of a Swiss QR Code – User Guide: <https://www.six-group.com/dam/download/banking-services/standardization/validation-swiss-qr-code-user-guide-en.pdf>
- SIX Tools & Validation Portals: <https://www.six-group.com/en/products-services/banking-services/payment-standardization/expertise/tools.html>
- SIX QR-bill Übersichtsseite: <https://www.six-group.com/en/products-services/banking-services/payment-standardization/standards/qr-bill.html>
- paymentstandards.ch QR-bill: <https://www.paymentstandards.ch/en/standards/qr-bill.html>
- Python `qrbill`: <https://pypi.org/project/qrbill/> · <https://github.com/claudep/swiss-qr-bill>
- Python `chqr`: <https://pypi.org/project/chqr/> · <https://github.com/balsigergil/chqr>
- JS `swissqrbill`: <https://www.npmjs.com/package/swissqrbill> · <https://github.com/schoero/swissqrbill>
- JS `@qr-bill/core`: <https://github.com/qr-bill/qr-bill>
