"""
Converts Greek text in XML files from decomposed Unicode (NFD, where accents/breathing marks
are separate code points following the base letter) to precomposed Unicode (NFC, where each
letter+mark combination is a single code point).

The greek_diacritic_decompositions.json documents exactly this set of transformations for
Greek characters. Python's unicodedata.normalize('NFC', ...) applies them via the Unicode
standard, which is guaranteed complete and handles all combining-mark orderings correctly.
"""

import json
import os
import unicodedata
from pathlib import Path


def load_mapping(json_path: str) -> dict[str, str]:
    """Build decomposed->precomposed map from the provided table (for reference/validation)."""
    with open(json_path, encoding="utf-8") as f:
        entries = json.load(f)
    mapping = {}
    for entry in entries:
        decomposed = entry["base"] + entry["combining_chars"]
        mapping[decomposed] = entry["precomposed"]
    return mapping


def normalize_xml(xml_path: str, out_path: str) -> int:
    """
    Read an XML file, normalize all Greek text from NFD to NFC, write to out_path.
    Returns the number of characters changed.
    """
    with open(xml_path, encoding="utf-8") as f:
        original = f.read()

    normalized = unicodedata.normalize("NFC", original)
    changed = sum(1 for a, b in zip(original, normalized) if a != b)

    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    with open(out_path, "w", encoding="utf-8") as f:
        f.write(normalized)

    return changed


def process_all(xml_dir: str, out_dir: str, json_path: str, single: str | None = None):
    mapping = load_mapping(json_path)
    print(f"Loaded {len(mapping)} decomposed->precomposed mappings from table.\n")

    xml_files = sorted(Path(xml_dir).glob("*.xml"))
    if single:
        xml_files = [f for f in xml_files if f.name == single]

    for xml_file in xml_files:
        out_file = Path(out_dir) / xml_file.name
        changed = normalize_xml(str(xml_file), str(out_file))
        print(f"  {xml_file.name}: {changed} characters normalized -> {out_file}")

    print(f"\nDone. {len(xml_files)} file(s) processed.")


if __name__ == "__main__":
    base = Path(__file__).parent
    xml_dir  = base / "Aristotle xmls"
    out_dir  = base / "new xmls"
    json_path = base / "greek_diacritic_decompositions.json"

    # Change single=None to process all files; pass a filename to do just one.
    process_all(str(xml_dir), str(out_dir), str(json_path), single=None)
