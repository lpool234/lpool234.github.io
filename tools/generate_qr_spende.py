#!/usr/bin/env python3
"""Generiert den Swiss QR-Bill (QR-Rechnung) für Spenden deterministisch.

Payload-Spezifikation: SIX Implementation Guidelines QR-bill v2.4
(siehe research/swiss-qr-bill-generation.md). Offener Betrag, CHF,
Referenztyp NON (reguläre IBAN, keine QR-IBAN), EPD-Trailer.

Aufruf:  python tools/generate_qr_spende.py
Output:  images/malinezimmermann.ch/qr-spende.webp (lossless, EC-Level M,
         Schweizerkreuz 7/46 der Codebreite zentriert)
"""

import os

import qrcode
from PIL import Image, ImageDraw

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUTPUT = os.path.join(REPO_ROOT, "images", "malinezimmermann.ch", "qr-spende.webp")

CREDITOR = {
    "iban": "CH2408390038559810005",
    "name": "Junge Grüne Kanton Luzern",
    "address": "Brügligasse 9",
    "zip": "6004",
    "town": "Luzern",
    "country": "CH",
}


def build_payload() -> str:
    """SPC-Payload nach SIX IG v2.4, Feldpositionen fix (leere Felder = leere Zeilen)."""
    lines = (
        ["SPC", "0200", "1"]                                   # Header
        + [CREDITOR["iban"]]                                    # Konto
        + ["K", CREDITOR["name"], CREDITOR["address"],
           CREDITOR["zip"], CREDITOR["town"], CREDITOR["country"]]  # Creditor (K = kombiniert)
        + [""] * 7                                             # Ultimate Creditor (leer)
        + ["", "CHF"]                                          # Betrag (leer = offen), Währung
        + [""] * 7                                             # Ultimate Debtor (leer)
        + ["NON", ""]                                          # Referenztyp NON, Referenz leer
        + ["", ""]                                             # Additional Information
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
    os.makedirs(os.path.dirname(OUTPUT), exist_ok=True)
    img.save(OUTPUT, "WEBP", lossless=True)
    print(f"geschrieben: {OUTPUT} ({img.size[0]}x{img.size[1]})")


if __name__ == "__main__":
    main()
