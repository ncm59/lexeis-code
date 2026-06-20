import csv
from collections import Counter
from pathlib import Path
import xml.etree.ElementTree as ET

out_dir = Path(__file__).parent / "new xmls"
xml_files = sorted(out_dir.glob("*.xml"))

counts = Counter()

for path in xml_files:
    tree = ET.parse(path)
    for word in tree.iter("word"):
        lemma = word.get("lemma")
        if lemma:
            counts[lemma] += 1

out_path = Path(__file__).parent / "lemma_frequencies.csv"
with open(out_path, "w", encoding="utf-8", newline="") as f:
    writer = csv.writer(f)
    writer.writerow(["lemma", "frequency"])
    for lemma, freq in counts.most_common():
        writer.writerow([lemma, freq])

print(f"Done. {len(counts)} unique lemmas written to {out_path.name}")
