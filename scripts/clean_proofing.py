#!/usr/bin/env python3
"""
Clean DrawingML proofing marks in a PPTX file to prevent red spell-check squiggles
in PowerPoint Edit View, without altering fonts, language, colors, or underlines.

Usage:
    python clean_proofing.py input.pptx output.pptx

Zero external dependencies (Python 3 standard library only).
"""

import re
import sys
import zipfile
from pathlib import Path

TARGET_PREFIXES = (
    "ppt/slides/slide",
    "ppt/slideMasters/slideMaster",
    "ppt/slideLayouts/slideLayout",
    "ppt/charts/chart",
)

RPR_PATTERN = re.compile(r"<a:rPr\b([^>]*?)(/?)>")
# Ensure <a:r>, <a:fld>, <a:br> elements that lack <a:rPr> get one inserted
MISSING_RPR_PATTERN = re.compile(r"(<a:(?:r|fld|br)\b[^>]*>)(?!\s*<a:rPr\b)")


def _clean_rpr_tag(match: re.Match) -> str:
    attrs = match.group(1)
    self_close = match.group(2)
    attrs = re.sub(r'\s+err="[^"]*"', "", attrs)
    attrs = re.sub(r'\s+dirty="[^"]*"', "", attrs)
    attrs = re.sub(r'\s+noProof="[^"]*"', "", attrs)
    return f'<a:rPr{attrs} dirty="0" noProof="1"{self_close}>'


def clean_xml(xml_text: str) -> str:
    xml_text = MISSING_RPR_PATTERN.sub(r'\1<a:rPr dirty="0" noProof="1"/>', xml_text)
    xml_text = RPR_PATTERN.sub(_clean_rpr_tag, xml_text)
    return xml_text


def verify_cleaned(pptx_path: Path) -> tuple[int, int]:
    """Read back the output PPTX and verify zero err flags and all rPr have noProof='1'."""
    err_count = 0
    missing_noproof = 0
    with zipfile.ZipFile(pptx_path, "r") as zf:
        for name in zf.namelist():
            if name.endswith(".xml") and name.startswith(TARGET_PREFIXES):
                text = zf.read(name).decode("utf-8", errors="ignore")
                err_count += len(re.findall(r'<a:rPr\b[^>]*\berr="', text))
                for m in RPR_PATTERN.finditer(text):
                    if 'noProof="1"' not in m.group(1):
                        missing_noproof += 1
    return err_count, missing_noproof


def clean_pptx(src: Path, dst: Path) -> None:
    if src.resolve() == dst.resolve():
        raise ValueError("Output path must differ from input path to preserve the original file.")

    modified_parts = 0
    with zipfile.ZipFile(src, "r") as zin, zipfile.ZipFile(dst, "w", compression=zipfile.ZIP_DEFLATED) as zout:
        for item in zin.infolist():
            data = zin.read(item.filename)
            if item.filename.endswith(".xml") and item.filename.startswith(TARGET_PREFIXES):
                cleaned = clean_xml(data.decode("utf-8")).encode("utf-8")
                if cleaned != data:
                    modified_parts += 1
                data = cleaned
            zout.writestr(item, data)

    err_count, missing_noproof = verify_cleaned(dst)
    if err_count != 0 or missing_noproof != 0:
        raise RuntimeError(
            f"Verification failed on {dst}: err_count={err_count}, missing_noproof={missing_noproof}"
        )
    print(f"Cleaned {modified_parts} XML part(s) -> {dst} (verified: 0 err, 0 missing noProof)")


def main() -> None:
    if len(sys.argv) != 3:
        print("Usage: python clean_proofing.py <input.pptx> <output.pptx>", file=sys.stderr)
        sys.exit(1)
    src = Path(sys.argv[1])
    dst = Path(sys.argv[2])
    if not src.is_file():
        print(f"Error: input file not found: {src}", file=sys.stderr)
        sys.exit(1)
    clean_pptx(src, dst)


if __name__ == "__main__":
    main()
