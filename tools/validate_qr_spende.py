#!/usr/bin/env python3
"""Validiert den generierten Swiss QR-Bill gegen die SIX Implementation Guidelines.

Dekodiert images/malinezimmermann.ch/qr-spende.webp (OpenCV) und prüft den
SPC-Payload strukturiert: Header, Feldreihenfolge, leere Pflicht-Platzhalter,
IBAN-Prüfziffer (mod-97), Creditor-Felder, Betrag/Währung, Referenztyp, EPD-Trailer.

Referenz: SIX «Swiss Implementation Guidelines for the QR-bill» v2.4
(siehe research/swiss-qr-bill-generation.md). Offizieller Gegencheck:
https://qr-validation.iso-payments.ch/

Aufruf:  python tools/validate_qr_spende.py
Exit-Code 0 = valide, 1 = Fehler gefunden.
"""

import glob
import os
import sys

sys.stdout.reconfigure(encoding="utf-8", errors="replace")

import cv2

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
QR_GLOB = os.path.join(REPO_ROOT, "images", "malinezimmermann.ch", "qr-spende-*.webp")

errors: list[str] = []
notes: list[str] = []


def check(ok: bool, msg: str) -> None:
    (notes if ok else errors).append(("OK  " if ok else "FAIL") + " " + msg)


def iban_mod97_ok(iban: str) -> bool:
    """ISO 13616 mod-97: Ziffern an den Anfang rotieren, Rest mod 97 == 1."""
    rearranged = iban[4:] + iban[:4]
    digits = "".join(str(int(c, 36)) for c in rearranged)  # A=10 … Z=35
    return int(digits) % 97 == 1


def main() -> int:
    matches = sorted(glob.glob(QR_GLOB))
    if not matches:
        print(f"FAIL keine Datei gefunden: {QR_GLOB}")
        return 1
    qr_file = matches[-1]
    print(f"prüfe: {os.path.basename(qr_file)}")
    img = cv2.imread(qr_file)
    if img is None:
        print(f"FAIL Datei nicht lesbar: {qr_file}")
        return 1
    data, _, _ = cv2.QRCodeDetector().detectAndDecode(img)
    if not data:
        print("FAIL QR-Code konnte nicht dekodiert werden")
        return 1
    check(True, "QR-Code dekodierbar")

    # IG: Felder getrennt durch CR+LF (LF allein zulässig, aber CR+LF bevorzugt)
    sep = "\r\n" if "\r\n" in data else "\n"
    check("\r\n" in data, "Zeilenenden CR+LF (IG-Standard)")
    lines = data.split(sep)
    if lines and lines[-1] == "":
        lines = lines[:-1]  # trailing newline nach EPD tolerieren

    # --- Header ---
    check(len(lines) >= 31, f"Zeilenanzahl {len(lines)} (IG: 31–32)")
    check(lines[0] == "SPC", f"Zeile 1 = SPC (ist: {lines[0]!r})")
    check(lines[1] == "0200", f"Zeile 2 = 0200 (ist: {lines[1]!r})")
    check(lines[2] == "1", f"Zeile 3 = Coding Type 1 = ISO-8859-1/Latin-1 (ist: {lines[2]!r})")

    # --- Konto ---
    iban = lines[3] if len(lines) > 3 else ""
    check(len(iban) == 21 and iban.startswith("CH") and iban.isalnum(),
          f"Zeile 4 = IBAN, 21 Zeichen CH (ist: {iban!r})")
    check(iban_mod97_ok(iban), f"IBAN-Prüfziffer mod-97 für {iban}")
    iid = iban[4:9]
    notes.append(f"INFO IID {iid} → {'QR-IBAN (QRR nötig)' if '30000' <= iid <= '31999' else 'reguläre IBAN (NON/SCOR)'}")

    # --- Creditor: K = kombiniert (6 Felder), S = strukturiert (7 Felder) ---
    cred_type = lines[4] if len(lines) > 4 else "<fehlt>"
    n_cred = 6 if cred_type == "K" else 7
    cred = lines[4:4 + n_cred] if len(lines) >= 4 + n_cred else []
    check(cred_type in ("K", "S"), f"Zeile 5 = Creditor-Typ K/S (ist: {cred_type!r})")
    if cred_type == "K" and len(cred) == 6:
        name, addr, zip_, town, country = cred[1], cred[2], cred[3], cred[4], cred[5]
        check(len(name) <= 70, f"Creditor-Name ≤70 Zeichen ({name!r})")
        check(len(addr) <= 70, f"Creditor-Adresse ≤70 Zeichen ({addr!r})")
        check(len(zip_) <= 16, f"PLZ ≤16 Zeichen ({zip_!r})")
        check(len(town) <= 35, f"Ort ≤35 Zeichen ({town!r})")
        check(len(country) == 2, f"Land = 2 Buchstaben ISO 3166-1 ({country!r})")
    if cred_type == "S" and len(cred) == 7:
        name, street, house, zip_, town, country = cred[1:7]
        check(len(name) <= 70, f"Creditor-Name ≤70 Zeichen ({name!r})")
        check(len(street) <= 70, f"Strasse ≤70 Zeichen ({street!r})")
        check(len(house) <= 16, f"Hausnr. ≤16 Zeichen ({house!r})")
        check(len(zip_) <= 16, f"PLZ ≤16 Zeichen ({zip_!r})")
        check(len(town) <= 35, f"Ort ≤35 Zeichen ({town!r})")
        check(len(country) == 2, f"Land = 2 Buchstaben ISO 3166-1 ({country!r})")

    i = 4 + n_cred  # nächste Zeile nach dem Creditor-Block
    # --- Ultimate Creditor: 7 leere Pflicht-Platzhalter ---
    uc = lines[i:i + 7]
    check(len(uc) == 7 and all(l == "" for l in uc), f"Ultimate Creditor leer (Zeilen {i+1}–{i+7})")
    i += 7

    # --- Betrag / Währung ---
    amount = lines[i] if len(lines) > i else "<fehlt>"
    currency = lines[i + 1] if len(lines) > i + 1 else "<fehlt>"
    check(amount == "" or (len(amount) <= 15 and amount.replace(".", "", 1).isdigit()),
          f"Betrag leer=offen oder ≤15 Zeichen ({amount!r})")
    check(currency in ("CHF", "EUR"), f"Währung CHF/EUR (ist: {currency!r})")
    i += 2

    # --- Ultimate Debtor: 7 Felder ---
    ud = lines[i:i + 7]
    check(len(ud) == 7, f"Ultimate Debtor (7 Felder, Zeilen {i+1}–{i+7}, hier leer)")
    i += 7

    # --- Referenz ---
    ref_type = lines[i] if len(lines) > i else "<fehlt>"
    ref = lines[i + 1] if len(lines) > i + 1 else "<fehlt>"
    check(ref_type in ("QRR", "SCOR", "NON"), f"Referenztyp (ist: {ref_type!r})")
    if ref_type == "NON":
        check(ref == "", "NON → Referenz leer")
    if ref_type == "QRR":
        check('30000' <= iid <= '31999', "QRR erfordert QR-IBAN (IID 30000–31999)")

    # --- Additional Information (2 Zeilen) + Trailer ---
    check(lines[-1] == "EPD", f"letzte Zeile = EPD (ist: {lines[-1]!r})")

    for n in notes:
        print(n)
    for e in errors:
        print(e)
    print(f"\n{len(errors)} Fehler, Payload-Zeilen: {len(lines)}")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
