"""
Convert Aristotle De Mundo XML from betacode word forms to Greek Unicode,
producing a new file with <w> tags matching the Plato Apology format.

Capitalisation rules:
  - Words tagged POS="proper" keep whatever case the betacode specifies.
  - All other words are lowercased (sentence-initial capitals are removed).
  - Words at paragraph starts are manually recapitalised below and get a
    preceding <paragraph_start/> sibling tag.

Paragraph-start word IDs (global, as they appear in the output token counter):
  Fill this list in once you have read the Bekker pages and identified which
  token ID begins each paragraph.
"""

import unicodedata
import xml.etree.ElementTree as ET

# ── Paragraph-start token IDs ─────────────────────────────────────────────────
# Each entry is the global token ID (as assigned by the counter in this script)
# of the first word of a paragraph, taken by hand from the Bekker edition.
# Add IDs here; the script will insert <paragraph_start/> before that token
# and capitalise its first letter (unless it is already a proper noun).

PARAGRAPH_START_IDS: set[int] = {
    1,     # Πολλάκις μὲν ἔμοιγε
    339,   # Κόσμος μὲν οὖν
    999,   # Ἑξῆς δὲ τῆς
    1299,  # Τῶν δὲ νήσων
    1369,  # Πέλαγος δὲ τὸ  (proper noun — already capitalised)
    1747,  # Εὐρώπη μὲν     (proper noun — already capitalised)
    1909,  # Περὶ δὲ τῶν
    2247,  # Ἐκ δὲ τῆς
    3098,  # Ἐμπεριέχει δὲ καὶ
    3439,  # Τὰ δὲ ἀνάλογον
    3579,  # Καίτοι γέ τις
    3820,  # Οὕτως οὖν καὶ τὴν
    4352,  # Λοιπὸν δὴ περὶ
    6720,  # Εἷς δὲ ὢν πολυώνυμός
}

# ── Betacode → Unicode conversion ─────────────────────────────────────────────

DIACRITICS = {
    ')': '̓',  # COMBINING COMMA ABOVE (smooth breathing / psili)
    '(': '̔',  # COMBINING REVERSED COMMA ABOVE (rough breathing / dasia)
    '/': '́',  # COMBINING ACUTE ACCENT
    '\\': '̀', # COMBINING GRAVE ACCENT
    '=': '͂',  # COMBINING GREEK PERISPOMENI
    '+': '̈',  # COMBINING DIAERESIS
    '|': 'ͅ',  # COMBINING GREEK YPOGEGRAMMENI (iota subscript)
}

LETTERS = {
    'a': 'α', 'b': 'β', 'g': 'γ', 'd': 'δ', 'e': 'ε',
    'z': 'ζ', 'h': 'η', 'q': 'θ', 'i': 'ι', 'k': 'κ',
    'l': 'λ', 'm': 'μ', 'n': 'ν', 'c': 'ξ', 'o': 'ο',
    'p': 'π', 'r': 'ρ', 's': 'σ', 't': 'τ', 'u': 'υ',
    'f': 'φ', 'x': 'χ', 'y': 'ψ', 'w': 'ω',
}

UPPER_LETTERS = {k: v.upper() for k, v in LETTERS.items()}


def betacode_to_greek(text: str) -> str:
    """Convert a betacode string to precomposed Greek Unicode."""
    result = []
    i = 0
    n = len(text)

    while i < n:
        ch = text[i]

        if ch == '*':
            # Uppercase: optional pre-letter diacritics, then the letter,
            # then optional post-letter diacritics.
            i += 1
            pre = []
            while i < n and text[i] in DIACRITICS:
                pre.append(DIACRITICS[text[i]])
                i += 1
            if i < n and text[i].lower() in LETTERS:
                letter = UPPER_LETTERS[text[i].lower()]
                i += 1
                post = []
                while i < n and text[i] in DIACRITICS:
                    post.append(DIACRITICS[text[i]])
                    i += 1
                combined = letter + ''.join(pre) + ''.join(post)
                result.append(unicodedata.normalize('NFC', combined))
            else:
                result.extend(pre)

        elif ch.lower() in LETTERS:
            letter = LETTERS[ch.lower()] if ch.islower() else UPPER_LETTERS[ch.lower()]
            i += 1
            diacritics = []
            while i < n and text[i] in DIACRITICS:
                diacritics.append(DIACRITICS[text[i]])
                i += 1
            combined = letter + ''.join(diacritics)
            result.append(unicodedata.normalize('NFC', combined))

        else:
            result.append(ch)
            i += 1

    word = ''.join(result)
    word = apply_final_sigma(word)
    return word


def apply_final_sigma(word: str) -> str:
    """Replace a word-final σ with ς."""
    idx = len(word) - 1
    while idx >= 0 and unicodedata.combining(word[idx]):
        idx -= 1
    if idx >= 0 and word[idx] == 'σ':
        word = word[:idx] + 'ς' + word[idx + 1:]
    return word


def lowercase_first(word: str) -> str:
    """Lowercase the first base character of a (possibly diacritic-bearing) word.

    After NFC normalisation Greek precomposed characters are single code points,
    so word[0].lower() + word[1:] is sufficient in practice; but we walk past
    any leading combining characters defensively.
    """
    if not word:
        return word
    # Find first non-combining character
    idx = 0
    while idx < len(word) and unicodedata.combining(word[idx]):
        idx += 1
    if idx < len(word):
        word = word[:idx] + word[idx].lower() + word[idx + 1:]
    return word


def capitalize_first(word: str) -> str:
    """Uppercase the first base character of a word."""
    if not word:
        return word
    idx = 0
    while idx < len(word) and unicodedata.combining(word[idx]):
        idx += 1
    if idx < len(word):
        word = word[:idx] + word[idx].upper() + word[idx + 1:]
    return word


# ── XML transformation ────────────────────────────────────────────────────────

def transform(input_path: str, output_path: str) -> None:
    tree = ET.parse(input_path)
    root = tree.getroot()

    title_el   = root.find('./teiHeader/fileDesc/titleStmt/title')
    title_text = title_el.text if title_el is not None else 'De Mundo'
    tei_header = root.find('teiHeader')

    new_root = ET.Element('TEI.2')
    if tei_header is not None:
        new_root.append(tei_header)

    text_el = ET.SubElement(new_root, 'text')
    body_el = ET.SubElement(text_el,  'body')
    div1_el = ET.SubElement(body_el,  'div1')
    head_el = ET.SubElement(div1_el,  'head')
    head_el.text = title_text
    p_el    = ET.SubElement(div1_el,  'p')

    old_body = root.find('./text/body')
    if old_body is None:
        raise ValueError("Could not find <text><body> in source document.")

    counter = 1  # global token counter; increments for words AND punct, never resets

    for sentence in old_body.findall('sentence'):
        for child in sentence:
            if child.tag == 'word':
                betacode_form = child.get('form', '')
                greek = betacode_to_greek(betacode_form)

                lemma_el    = child.find('lemma')
                lemma_entry = lemma_el.get('entry', '') if lemma_el is not None else ''
                pos         = lemma_el.get('POS', '')   if lemma_el is not None else ''

                is_proper = (pos == 'proper')

                # ── Capitalisation rules ──────────────────────────────────────
                # paragraph_start marker is inserted for ALL paragraph openings,
                # regardless of whether the word is a proper noun.
                if counter in PARAGRAPH_START_IDS:
                    ET.SubElement(p_el, 'paragraph_start')
                    if not is_proper:
                        greek = capitalize_first(greek)
                    # proper nouns keep their betacode capitalisation as-is
                elif is_proper:
                    pass  # proper nouns elsewhere: keep as-is
                else:
                    # All other words: strip sentence-initial capitalisation.
                    greek = lowercase_first(greek)

                w = ET.SubElement(p_el, 'w')
                w.set('id', str(counter))
                if lemma_entry:
                    w.set('lemma', lemma_entry)
                w.text = greek
                counter += 1

            elif child.tag == 'punct':
                mark = child.get('mark', '')
                w = ET.SubElement(p_el, 'w')
                w.text = mark
                counter += 1  # punct occupies an id slot but gets no id attribute

    new_tree = ET.ElementTree(new_root)
    ET.indent(new_tree, space='  ')
    new_tree.write(output_path, encoding='utf-8', xml_declaration=True)
    print(f"Done. Written to: {output_path}")


# ── Entry point ───────────────────────────────────────────────────────────────

if __name__ == '__main__':
    import os

    base_dir    = os.path.dirname(os.path.abspath(__file__))
    input_file  = os.path.join(base_dir, 'Aristotle (0086) - De Mundo (028).xml')
    output_file = os.path.join(base_dir, 'Aristotle (0086) - De Mundo (028) Greek (cap fix) (para fix).xml')

    transform(input_file, output_file)
