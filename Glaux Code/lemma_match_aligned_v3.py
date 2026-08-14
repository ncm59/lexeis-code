#!/usr/bin/env python3
"""
Assign GLAUx lemmas to First1k (Perseus/OGL) tokens.
ALIGNED v3. Changes from lemma_match_aligned_v2.py:

1. GLOBAL alignment: the local resync (10-token window) is replaced by a
   whole-file alignment (difflib.SequenceMatcher over the normalized token
   streams). "equal" runs get the GLAUx lemma at that aligned slot;
   "replace"/"delete" runs fall back to the corpus lookup, so genuine
   edition divergence still surfaces as problem rows.

2. Diacritic-tolerant positional match, done conservatively: a diacritic-
   only aligned slot is resolved by the First1k token's OWN corpus lemma
   first (v2 behaviour), and only takes GLAUx's positional lemma when the
   token spelling is unattested (a pure typo GLAUx has correct).

3. Per-word corpus-fallback override (FALLBACK_DEFAULTS): ἐάν only. GLAUx
   tags a few ἐάν tokens as ἄν, poisoning the lexicon; in the fallback we
   default this one word to ἐάν. Not a general majority rule.

4. Numeral keraia re-attachment: First1k writes the keraia/prime as its own
   id-less <w>′</w> token, stranding numerals/elisions as a bare letter.
   parse_first1k_words() re-attaches a lone keraia sign to the immediately
   preceding word (like GLAUx's combined δʹ), so position can assign the
   numeral (δ′ -> δʹ = 4) or, when it cannot, flag it for review. Narrowly
   guarded; affects only tlg036 (5 signs).

The success CSV has a Method column (positional / positional_diacritic /
diacritic_own / corpus_lookup / fallback_default). Output -> Output/aligned_v3/.

Usage:
    python3 lemma_match_aligned_v3.py 0086-011.xml [more GLAUx files...]
    python3 lemma_match_aligned_v3.py --all
"""
import csv
import re
import sys
import difflib
import unicodedata
import xml.etree.ElementTree as ET
from collections import defaultdict
from pathlib import Path

BASE = Path(__file__).resolve().parent
GLAUX_DIR = BASE / "GLAUx xmls"
FIRST1K_DIR = BASE / "First1k xmls"
OUT_DIR = BASE / "Output" / "aligned_v3"

TEI_NS = "{http://www.tei-c.org/ns/1.0}"

APOSTROPHES = "'ʼ᾽᾿῾‘’΄´"
KERAIA = "ʹ′´"
# true Greek numeral signs (keraia / prime) as opposed to apostrophes.
# Used ONLY to decide when a lone sign token should be re-attached to
# the preceding letter (U+0374 numeral sign, U+02B9 modifier prime,
# U+2032 prime). U+00B4 acute is excluded -- it doubles as an apostrophe.
KERAIA_SIGNS = "\u0374\u02b9\u2032"
LEAD_BREATHINGS = "῾᾿’ʼ'"
VOWELS = set("αεηιουωρΑΕΗΙΟΥΩΡ")

PSILI, DASIA = "̓", "̔"


def normalize(s: str) -> str:
    s = unicodedata.normalize("NFC", s.strip())
    if len(s) >= 2 and s[0] in LEAD_BREATHINGS and s[1] in VOWELS:
        rest = unicodedata.normalize("NFD", s[1:])
        if PSILI in rest or DASIA in rest:
            s = s[1:]
        else:
            mark = DASIA if s[0] == "῾" else PSILI
            s = unicodedata.normalize("NFC", s[1] + mark + s[2:])
    for k in KERAIA:
        s = s.replace(k, "ʹ")
    for a in APOSTROPHES:
        s = s.replace(a, "’")
    s = unicodedata.normalize("NFD", s).replace("̀", "́")
    return unicodedata.normalize("NFC", s)


def strip_diacritics(s: str) -> str:
    """Accent-/breathing-/case-insensitive key, applied to normalize()'d
    text. Used ONLY as the alignment anchor and to detect diacritic-only
    positional matches -- never as a corpus-lookup key."""
    d = unicodedata.normalize("NFD", s)
    return "".join(c for c in d if not unicodedata.combining(c)).casefold()


def is_word(form: str) -> bool:
    return any(c.isalpha() for c in form)


# Per-word overrides for the CORPUS FALLBACK ONLY (lookup()). GLAUx tags a
# handful of ἐάν tokens as the particle ἄν, which poisons the lexicon so the
# form ἐάν resolves to {ἄν, ἐάν} and every corpus-fallback ἐάν would become
# an ambiguous "multiple_matches". For THIS ONE WORD we default to ἐάν when
# position has not already supplied a lemma. This is a single hand-checked
# exception -- NOT a general majority rule for ambiguous forms, and it does
# not touch positional assignments (where GLAUx's own ἄν tag is respected).
FALLBACK_DEFAULTS = {}
def _init_fallback_defaults():
    for form, lemma in {"ἐάν": "ἐάν"}.items():
        FALLBACK_DEFAULTS[normalize(form)] = normalize(lemma)
_init_fallback_defaults()


def fallback_choice(key, cands):
    """If `key` (a normalized token form) has a per-word fallback default and
    that lemma is among `cands`, return the corpus's own spelling of it;
    else None. Lexicon lemmas are stored raw (often decomposed), so match on
    normalize(). Handles a paragraph-initial capital via a lowercase retry."""
    default = FALLBACK_DEFAULTS.get(key)
    if not default and key and key[:1].isupper():
        default = FALLBACK_DEFAULTS.get(key[:1].lower() + key[1:])
    if default:
        for c in cands:
            if normalize(c) == default:
                return c
    return None


# ---------------------------------------------------------------- GLAUx side

def parse_glaux_units(path: Path):
    units = []
    for w in ET.parse(path).getroot().iter("word"):
        form = w.get("form", "")
        lemma = w.get("lemma", "")
        postag = w.get("postag", "")
        if w.get("artificial"):
            continue
        if postag.startswith("u") or not is_word(form):
            continue
        if form.startswith("-") and units:
            units[-1].append((form.lstrip("-"), lemma))
        else:
            units.append([(form, lemma)])
    return units


def unit_form(unit) -> str:
    return "".join(f for f, _ in unit)


def unit_lemmas(unit) -> str:
    return " + ".join(l for _, l in unit)


def build_corpus_lexicon():
    lex = defaultdict(set)
    for path in sorted(GLAUX_DIR.glob("*.xml")):
        for unit in parse_glaux_units(path):
            lex[normalize(unit_form(unit))].add(unit_lemmas(unit))
            if len(unit) > 1:
                for f, l in unit:
                    lex[normalize(f)].add(l)
    return lex


# -------------------------------------------------------------- Perseus side

def is_latin(tok: str) -> bool:
    latin = greek = 0
    for c in tok:
        if c.isalpha():
            if "a" <= c.lower() <= "z":
                latin += 1
            else:
                greek += 1
    return latin > greek


def parse_first1k_words(path: Path):
    """Return (words, n_note, n_latin, n_keraia). Some First1k editions write
    the numeral keraia / prime as its OWN <w>′</w> token (no id) sitting
    right after the letter, so a numeral or an elision (δ′ = the number 4,
    or δ′ = δέ) would otherwise be stranded as a bare letter. We
    re-attach such a sign to the immediately preceding word -- mirroring
    GLAUx's combined form δʹ -- so alignment can give it the right lemma.
    The merge is deliberately narrow (see the guard below) so it fires only
    on a lone keraia sign directly following a real word token."""
    root = ET.parse(path).getroot()
    in_note = set()
    for note in root.iter(f"{TEI_NS}note"):
        for w in note.iter(f"{TEI_NS}w"):
            in_note.add(id(w))
    ws = list(root.iter(f"{TEI_NS}w"))
    words = []
    n_latin = 0
    n_keraia = 0
    last_word_elem = None   # <w> element currently at words[-1] (adjacency guard)
    for idx, w in enumerate(ws):
        if id(w) in in_note:
            last_word_elem = None
            continue
        tok = "".join(w.itertext()).strip()
        # lone keraia/prime sign -> re-attach to the immediately preceding
        # word. Guards, ALL required: the token is nothing but keraia signs;
        # a word was already appended; and that word is the element directly
        # before this one (no note/punctuation/other <w> in between).
        if tok and all(c in KERAIA_SIGNS for c in tok):
            if (words and last_word_elem is not None
                    and idx > 0 and ws[idx - 1] is last_word_elem):
                pid, ptok = words[-1]
                words[-1] = (pid, ptok + tok)
                n_keraia += 1
            continue    # the sign is never emitted as its own token
        wid = w.get("id")
        if wid is None or not is_word(tok):
            last_word_elem = None
            continue
        if is_latin(tok):
            n_latin += 1
            last_word_elem = None
            continue
        words.append((wid, tok))
        last_word_elem = w
    return words, len(in_note), n_latin, n_keraia


def find_first1k_files(glaux_name: str):
    m = re.match(r"(\d+)-(\d+)", glaux_name)
    if not m:
        return []
    corpus, work = m.groups()
    pattern = f"tlg{corpus}.tlg{work}.1st1K-grc*.xml"
    return sorted(FIRST1K_DIR.glob(pattern))


# ----------------------------------------------------------------- matching

def lookup(pid, ptok, lexicon, glaux_here, successes, problems, stats):
    """Corpus-wide fallback for one Perseus token."""
    key = normalize(ptok)
    cands = lexicon.get(key, set())
    lc_key = None
    if not cands and key and key[0].isalpha() and key[0].isupper():
        lc_key = key[0].lower() + key[1:]
        cands = lexicon.get(lc_key, set())
    if len(cands) == 1:
        successes.append((pid, ptok, next(iter(cands)), "corpus_lookup"))
        stats["corpus_lookup"] += 1
    elif len(cands) > 1:
        # single-word fallback override (e.g. ἐάν, poisoned to {ἄν, ἐάν})
        chosen = fallback_choice(lc_key or key, cands)
        if chosen is not None:
            successes.append((pid, ptok, chosen, "fallback_default"))
            stats["fallback_default"] += 1
        else:
            problems.append((pid, ptok, "multiple_matches",
                             "; ".join(sorted(cands)), glaux_here))
            stats["multiple_matches"] += 1
    else:
        problems.append((pid, ptok, "no_match", "", glaux_here))
        stats["no_match"] += 1


def match_work(perseus_words, glaux_units, lexicon):
    """
    Global alignment. Returns (successes, problems, stats).
      successes: (id, token, lemma, method)
      problems:  (id, token, category, candidate_lemmas, glaux_form_at_pos)
    """
    successes, problems = [], []
    stats = defaultdict(int)
    P, G = perseus_words, glaux_units

    # accent- and case-insensitive alignment keys
    Pk = [strip_diacritics(normalize(t)) for _, t in P]
    Gk = [strip_diacritics(normalize(unit_form(u))) for u in G]

    sm = difflib.SequenceMatcher(a=Pk, b=Gk, autojunk=False)
    for tag, i1, i2, j1, j2 in sm.get_opcodes():
        if tag == "equal":
            for k in range(i2 - i1):
                pid, ptok = P[i1 + k]
                gunit = G[j1 + k]
                pn = normalize(ptok)
                gn = normalize(unit_form(gunit))
                if pn == gn or pn.casefold() == gn.casefold():
                    # tokens truly agree -> GLAUx positional lemma (best)
                    successes.append((pid, ptok, unit_lemmas(gunit),
                                      "positional"))
                    stats["direct"] += 1
                else:
                    # aligned slot but forms differ only in diacritics. Do
                    # NOT blindly take GLAUx's lemma: GLAUx sometimes carries
                    # its own garbled token (e.g. form "οὗν" mis-lemmatised
                    # "ἐν") and trusting it would import that error onto a
                    # perfectly good First1k word. Instead resolve the
                    # First1k token by its OWN corpus lemma first (identical
                    # to v2's lookup), and only when that spelling is
                    # unattested -- a pure First1k typo that GLAUx has
                    # correctly (ᾳὐτῷ -> αὐτῷ, missing iota subscript) --
                    # fall back to GLAUx's positional lemma.
                    gl = unit_lemmas(gunit)
                    key = pn
                    cands = lexicon.get(key, set())
                    if (not cands and key and key[0].isalpha()
                            and key[0].isupper()):
                        cands = lexicon.get(key[0].lower() + key[1:], set())
                    if len(cands) == 1:
                        successes.append((pid, ptok, next(iter(cands)),
                                          "diacritic_own"))
                        stats["corpus_lookup"] += 1
                    elif len(cands) > 1:
                        # ambiguous spelling. If GLAUx's positional reading is
                        # one of its attested lemmas, position resolves it;
                        # otherwise apply any per-word fallback default (ἐάν).
                        if gl in cands:
                            successes.append((pid, ptok, gl,
                                              "positional_diacritic"))
                            stats["positional_diacritic"] += 1
                        else:
                            chosen = fallback_choice(key, cands)
                            if chosen is not None:
                                successes.append((pid, ptok, chosen,
                                                  "fallback_default"))
                                stats["fallback_default"] += 1
                            else:
                                problems.append((pid, ptok, "multiple_matches",
                                                 "; ".join(sorted(cands)),
                                                 unit_form(gunit)))
                                stats["multiple_matches"] += 1
                    else:
                        # unattested spelling -> pure typo; GLAUx has it right
                        successes.append((pid, ptok, gl,
                                          "positional_diacritic"))
                        stats["positional_diacritic"] += 1
        else:
            # replace / delete: Perseus tokens that have no equal-run
            # counterpart -> corpus fallback. insert (i1==i2) adds nothing.
            glaux_here = unit_form(G[j1]) if j1 < len(G) else ""
            for i in range(i1, i2):
                pid, ptok = P[i]
                lookup(pid, ptok, lexicon, glaux_here,
                       successes, problems, stats)
    return successes, problems, stats


# ------------------------------------------------------------------- driver

def process(glaux_path: Path, lexicon):
    glaux_units = parse_glaux_units(glaux_path)
    first1k_files = find_first1k_files(glaux_path.name)
    if not first1k_files:
        print(f"  !! no First1k file found for {glaux_path.name}")
        return
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    for f1k in first1k_files:
        perseus_words, n_note, n_latin, n_keraia = parse_first1k_words(f1k)
        succ, prob, stats = match_work(perseus_words, glaux_units, lexicon)
        stem = f1k.stem
        with open(OUT_DIR / f"{stem}_success.csv", "w", newline="",
                  encoding="utf-8") as fh:
            wtr = csv.writer(fh)
            wtr.writerow(["ID", "Token", "Lemma", "Method"])
            wtr.writerows(succ)
        with open(OUT_DIR / f"{stem}_problem.csv", "w", newline="",
                  encoding="utf-8") as fh:
            wtr = csv.writer(fh)
            wtr.writerow(["ID", "Token", "Category", "CandidateLemmas",
                          "GlauxFormAtPosition"])
            wtr.writerows(prob)
        total = len(perseus_words)
        print(f"  {stem}: {total} tokens "
              f"({n_note} note + {n_latin} Latin excluded, "
              f"{n_keraia} keraia merged) | "
              f"positional {stats['direct']} | "
              f"pos-diacritic {stats['positional_diacritic']} | "
              f"corpus-lookup {stats['corpus_lookup']} | "
              f"fallback-default {stats['fallback_default']} | "
              f"multiple {stats['multiple_matches']} | "
              f"no-match {stats['no_match']}"
              + (f" | ok {100 * (len(succ)) / total:.1f}%" if total else ""))


def main(argv):
    if not argv:
        print(__doc__)
        sys.exit(1)
    if argv == ["--all"]:
        targets = sorted(GLAUX_DIR.glob("*.xml"))
    else:
        targets = [GLAUX_DIR / a if not Path(a).is_file() else Path(a)
                   for a in argv]
    print("Building corpus lexicon from GLAUx files...")
    lexicon = build_corpus_lexicon()
    print(f"  {len(lexicon)} distinct normalized forms\n")
    for t in targets:
        print(t.name)
        process(t, lexicon)


if __name__ == "__main__":
    main(sys.argv[1:])
