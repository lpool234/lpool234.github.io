#!/usr/bin/env python3
"""Generiert den Swiss QR-Bill (QR-Rechnung) für Spenden deterministisch.

Payload-Spezifikation: SIX Implementation Guidelines QR-bill v2.4
(siehe research/swiss-qr-bill-generation.md). Offener Betrag, CHF,
Referenztyp NON (reguläre IBAN, keine QR-IBAN), EPD-Trailer.

Aufruf:  python tools/generate_qr_spende.py
Output:  images/malinezimmermann.ch/qr-spende.webp (lossless, EC-Level M,
         Schweizerkreuz 7/46 der Codebreite zentriert)
"""

import hashlib
import io
import os

import qrcode
from PIL import Image, ImageDraw

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
QR_DIR = os.path.join(REPO_ROOT, "images", "malinezimmermann.ch")

CREDITOR = {
    "iban": "CH2408390038559810005",
    "name": "Junge Grüne Kanton Luzern",
    "street": "Brügligasse",   # Typ S: Strasse und Hausnummer getrennt
    "house": "9",
    "zip": "6004",
    "town": "Luzern",
    "country": "CH",
}

ADDITIONAL_INFO = "Regierungsrat 2027 JG Luzern"


def build_payload() -> str:
    """SPC-Payload nach SIX IG v2.4, Feldpositionen fix (leere Felder = leere Zeilen).

    Adresskodierung wie beim SP-QR-Code: Typ S (strukturiert, 7 Creditor-Felder).
    """
    lines = (
        ["SPC", "0200", "1"]                                   # Header
        + [CREDITOR["iban"]]                                    # Konto
        + ["S", CREDITOR["name"], CREDITOR["street"], CREDITOR["house"],
           CREDITOR["zip"], CREDITOR["town"], CREDITOR["country"]]  # Creditor (S = strukturiert)
        + [""] * 7                                             # Ultimate Creditor (leer)
        + ["", "CHF"]                                          # Betrag (leer = offen), Währung
        + [""] * 7                                             # Ultimate Debtor (leer)
        + ["NON", ""]                                          # Referenztyp NON, Referenz leer
        + [ADDITIONAL_INFO, ""]                                # Additional Information
        + ["EPD"]                                              # Trailer
    )
    # IG: CR+LF ist der Standard; LF allein ist zwar zulässig, aber einzelne
    # Banking-Apps bestehen auf CR+LF — deshalb CR+LF verwenden.
    return "\r\n".join(lines)


def render_qr(payload: str) -> Image.Image:
    """QR-Code mit EC-Level M, Quiet Zone 4 Module und zentriertem Schweizerkreuz."""
    qr = qrcode.QRCode(error_correction=qrcode.constants.ERROR_CORRECT_M, border=4)
    qr.add_data(payload)
    qr.make(fit=True)
    img = qr.make_image(fill_color="black", back_color="white").convert("RGB")

    modules = qr.modules_count
    scale = img.size[0] // (modules + 8)          # border=4 -> 8 Quiet-Zone-Module
    code_w = modules * scale
    cross = round(code_w * 7 / 46)              # Schweizerkreuz: 7/46 der Codebreite
    arm = round(cross * 7 / 20)                  # Schweizer Kreuz: Arm 7 breit auf 20
    ox = (img.size[0] - cross) // 2
    oy = (img.size[1] - cross) // 2
    d = ImageDraw.Draw(img)
    d.rectangle([ox, oy, ox + cross, oy + cross], fill="white")
    d.rectangle([ox + (cross - arm) // 2, oy, ox + (cross + arm) // 2, oy + cross], fill="black")
    d.rectangle([ox, oy + (cross - arm) // 2, ox + cross, oy + (cross + arm) // 2], fill="black")
    return img


def main() -> None:
    img = render_qr(build_payload())
    os.makedirs(QR_DIR, exist_ok=True)
    # Inhalt hashen und Dateiname mit Hash versehen: bei neuem Inhalt ändert
    # sich die URL von selbst — echtes Cache-Busting ohne manuelles ?v=
    buf = io.BytesIO()
    img.save(buf, "WEBP", lossless=True)
    digest = hashlib.sha256(buf.getvalue()).hexdigest()[:12]
    output = os.path.join(QR_DIR, f"qr-spende-{digest}.webp")
    with open(output, "wb") as f:
        f.write(buf.getvalue())
    for old in os.listdir(QR_DIR):
        if old.startswith("qr-spende-") and old.endswith(".webp") and old != os.path.basename(output):
            os.remove(os.path.join(QR_DIR, old))
            print(f"entfernt: {old}")
    print(f"geschrieben: {output} ({img.size[0]}x{img.size[1]})")


if __name__ == "__main__":
    main()
