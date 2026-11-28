"""Check a figure PDF's text layer, embedded fonts and optional target width."""

import argparse
import math
from pathlib import Path
import re
import sys

import pymupdf


# This is a script check, not a full language detector. Keep symbols such as
# Greek letters and degree signs available for oceanographic notation.
CJK = re.compile(
    r"[\u3040-\u30ff\u3100-\u312f\u31a0-\u31bf\u3400-\u4dbf"
    r"\u4e00-\u9fff\uac00-\ud7af\uf900-\ufaff\U00020000-\U000323af]"
)


def normalized_name(name):
    name = re.sub(r"^[A-Z]{6}\+", "", name)
    return re.sub(r"[^a-z0-9]", "", name.casefold())


def inspect_figure(path, expected_families, width_mm):
    errors = []
    expected = [normalized_name(name) for name in expected_families]
    if not all(expected):
        raise ValueError("Enter a font family name with letters or digits.")
    with pymupdf.open(path) as doc:
        if not doc.is_pdf or doc.needs_pass or len(doc) == 0:
            raise ValueError("An accessible PDF with at least one page is required.")
        for page in doc:
            page_id = page.number + 1
            width = page.rect.width * 25.4 / 72
            height = page.rect.height * 25.4 / 72
            print(f"Page {page_id}: {width:.2f} x {height:.2f} mm")
            if width_mm is not None and abs(width - width_mm) > 0.25:
                errors.append(f"Page {page_id}: width differs from {width_mm:g} mm.")
            text = page.get_text()
            if not text.strip():
                errors.append(f"Page {page_id}: no extractable text; inspect rasterized labels.")
            if CJK.search(text):
                errors.append(f"Page {page_id}: CJK characters in the selectable text.")
            if "\ufffd" in text:
                errors.append(f"Page {page_id}: text extraction contains replacement glyphs.")
            fonts = page.get_fonts()
            if not fonts:
                errors.append(f"Page {page_id}: no font resources.")
            for xref, _, _, base_name, *_ in fonts:
                font_bytes = doc.extract_font(xref)[3] if xref else None
                print(f"  {base_name}: {'embedded' if font_bytes else 'no embedded font file'}")
                if not font_bytes:
                    errors.append(f"Page {page_id}: {base_name} lacks an embedded font file.")
                if not any(normalized_name(base_name).startswith(name) for name in expected):
                    errors.append(f"Page {page_id}: unexpected font {base_name}.")
    return errors


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("pdf", type=Path)
    parser.add_argument("--font", action="append", dest="families",
                        help="Allowed family (repeatable); defaults to Times New Roman.")
    parser.add_argument("--width-mm", type=float,
                        help="Expected final width, with a tolerance of 0.25 mm.")
    args = parser.parse_args()
    if args.width_mm is not None and (not math.isfinite(args.width_mm) or args.width_mm <= 0):
        parser.error("--width-mm must be finite and positive")
    try:
        errors = inspect_figure(args.pdf, args.families or ["Times New Roman"], args.width_mm)
    except (OSError, ValueError, RuntimeError) as error:
        parser.exit(2, f"Cannot inspect figure: {error}\n")
    for error in errors:
        print(error, file=sys.stderr)
    if errors:
        return 1
    print("PDF checks passed. Inspect the rendered panels, symbols and raster layers visually.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
