# Lexeis-Aristotle-Texts: XML Formats

There are three distinct XML formats used across the corpus, corresponding to the three source types. Each has different structural conventions and serves a different purpose.

---

## 1. 1st1k (TEI P5 / EpiDoc)

**Files:** `tlg0086.tlgXXX.1st1K-grc{1,2}.xml`  
**Standard:** TEI P5 with EpiDoc extensions, CTS/CITE citation architecture  
**Coverage:** First ~1 000 words of each work  
**License:** CC-BY-SA 4.0

### Structure skeleton

```xml
<TEI xmlns="http://www.tei-c.org/ns/1.0">
  <teiHeader>
    <fileDesc>
      <titleStmt>...</titleStmt>
      <publicationStmt>...</publicationStmt>
      <sourceDesc>...</sourceDesc>
    </fileDesc>
  </teiHeader>
  <text>
    <body>
      <div type="edition" n="urn:cts:greekLit:tlg0086.tlgXXX.1st1K-grc1">
        <div type="textpart" subtype="book" n="...">
          <div type="textpart" subtype="part" n="...">
            <div type="textpart" subtype="chapter" n="...">
              <p>Greek text here…</p>
            </div>
          </div>
        </div>
      </div>
    </body>
  </text>
</TEI>
```

### Key points
- The `n` attribute on the outermost `<div type="edition">` is a full CTS URN.
- Hierarchy is `book → part → chapter`, but depth varies by work.
- `grc1` = original character set; `grc2` = normalized (alternative encoding of some diacritics).
- Page break markers (`<pb>`) appear inline to link to the source print edition.
- No tokenization or lemmatization — raw running text only.

---

## 2. Diorisis (TEI.2)

**Files:** `Aristotle (0086) - <Title> (XXX).xml`  
**Standard:** TEI.2 (legacy TEI; predates TEI P5)  
**Coverage:** Complete work  
**License:** funded by The Alan Turing Institute; see file header for terms

### Structure skeleton

```xml
<TEI.2>
  <teiHeader>
    <fileDesc>
      <titleStmt>...</titleStmt>
      <publicationStmt>
        <p>Funding: The Alan Turing Institute</p>
      </publicationStmt>
    </fileDesc>
    <profileDesc>
      <textClass>
        <keywords>
          <term>genre: Technical/Science</term>
          <term>subgenre: ...</term>
        </keywords>
      </textClass>
    </profileDesc>
  </teiHeader>
  <text>
    <body>
      <sentence id="1" location="...">
        <word id="1" lemma="πολλάκις">Πολλάκις</word>
        <word id="2" lemma="μέν">μὲν</word>
        ...
      </sentence>
      ...
    </body>
  </text>
</TEI.2>
```

### Lemma elements

Full morphological data is stored in a separate `<lemma>` block:

```xml
<lemma id="nlsj2565" entry="Ἀθηναῖος" POS="proper" TreeTagger="false">
  <analysis morph="masc nom/voc pl"/>
</lemma>
```

| Attribute | Meaning |
|---|---|
| `id` | Unique lemma identifier (links to LSJ/other lexicon) |
| `entry` | Canonical dictionary headword |
| `POS` | Part of speech (`noun`, `verb`, `proper`, `adverb`, etc.) |
| `TreeTagger` | Whether this lemma was assigned by TreeTagger (`true`/`false`) |
| `morph` | Morphological analysis string (gender, case, number / person, tense, mood, voice) |

### Key points
- **Primary source for NLP work** — the only format with full lemmatization and morphology.
- `<word>` elements carry surface form as text content and the lemma headword as `lemma=""` attribute.
- Sentence boundaries are explicit (`<sentence id="N" location="Bekker-ref">`).
- `location` attribute on `<sentence>` gives the Bekker page/column/line reference.
- Punctuation marks are tokenized as separate `<word>` elements with no `lemma`.

---

## 3. Perseus (TEI P5)

**Files:** `tlg0086.tlgXXX.perseus-grc2.xml`  
**Standard:** TEI P5 (modern)  
**Coverage:** Complete work  
**License:** CC-BY-SA 4.0 (Perseus Digital Library)

### Structure skeleton

```xml
<TEI xmlns="http://www.tei-c.org/ns/1.0">
  <teiHeader>
    <fileDesc>...</fileDesc>
    <revisionDesc>
      <!-- 40+ revision entries tracking editorial changes -->
      <change when="YYYY-MM-DD" who="...">...</change>
    </revisionDesc>
  </teiHeader>
  <text>
    <body>
      <div type="edition">
        <div type="textpart" subtype="section" n="1">
          <div type="textpart" subtype="subsection" n="1">
            <p>Greek text here…</p>
          </div>
        </div>
      </div>
    </body>
  </text>
</TEI>
```

### Critical apparatus tags

| Tag | Meaning |
|---|---|
| `<gap/>` | Missing or illegible text |
| `<add>` | Editorial addition / conjecture |
| `<del>` | Deletion / athetesis |
| `<app>` / `<rdg>` | Variant readings |

### Key points
- No tokenization or lemmatization — scholarly running text only.
- Revision history is extensive; check `<revisionDesc>` to see editorial history.
- Section/subsection numbering follows standard scholarly citation conventions.
- Some works use `digicorpus` as the source name instead of `perseus` (e.g. Ars Poetica).

---

## Format comparison at a glance

| | 1st1k | Diorisis | Perseus |
|---|---|---|---|
| Coverage | ~1 000 words | Complete | Complete |
| Tokenized | No | Yes | No |
| Lemmatized | No | Yes | No |
| Morphology | No | Yes | No |
| Critical apparatus | No | No | Yes |
| Revision history | No | No | Yes |
| TEI version | P5 | TEI.2 | P5 |
| Best used for | Quick reference, sampling | NLP, lexical analysis | Scholarly reading, textual criticism |
