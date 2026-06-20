import unicodedata
from pathlib import Path

xml_dir = Path(__file__).parent / "Aristotle xmls"
out_dir = Path(__file__).parent / "new xmls"

orig_files = sorted(xml_dir.glob("*.xml"))
issues = []

for orig_path in orig_files:
    out_path = out_dir / orig_path.name

    if not out_path.exists():
        issues.append(f"MISSING: {orig_path.name}")
        continue

    text = out_path.read_text(encoding="utf-8")
    nfc  = unicodedata.normalize("NFC", text)

    if text != nfc:
        # Find first offending position
        for i, (a, b) in enumerate(zip(text, nfc)):
            if a != b:
                snippet = text[max(0,i-10):i+10]
                issues.append(f"NOT FULLY NFC: {orig_path.name} at char {i} near {snippet!r}")
                break
    else:
        # Confirm it actually differs from the original (was genuinely changed)
        orig_text = orig_path.read_text(encoding="utf-8")
        if orig_text == text:
            issues.append(f"UNCHANGED (no normalization applied?): {orig_path.name}")

print(f"Checked {len(orig_files)} files against '{out_dir.name}/'")
if issues:
    print(f"\n{len(issues)} issue(s) found:")
    for msg in issues:
        print(f"  {msg}")
else:
    print("All files: present, fully NFC-normalized, and differ from originals. OK.")
