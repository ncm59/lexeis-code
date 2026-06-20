# Lexeis-Aristotle-Texts: Repository Structure

## What this repo is

`Lexeis-Aristotle-Texts` is the **final output store** for the Lexeis project. Processed and corrected XML files for Aristotle's works are committed there. It is a sibling repo to `lexeis-code` (which holds the processing scripts).

**Important:** This repo is owned by Prof. Rusten, not by the Lexeis code team. Commits should be rare and only to branches explicitly specified by the owner — never to `main`.

## Top-level layout

```
Lexeis-Aristotle-Texts/
├── public-files/          # Main corpus — one subdirectory per Aristotelian work
├── tokenized-files/       # In-progress tokenized output (De Mundo only so far)
└── README.md
```

## Work directory naming

Every work lives under a directory named with TLG (Thesaurus Linguae Graecae) codes:

```
tlg0086-tlgXXX/
```

- `0086` — TLG author code for Aristotle (fixed for all dirs in this repo)
- `XXX` — TLG work number (e.g. `001` = Prior Analytics, `028` = De Mundo)

A `README.md` inside each work directory gives the plain-English title.

## Subdirectory types inside each work directory

Each `tlg0086-tlgXXX/` may contain up to three source subdirectories:

| Subdirectory | Coverage | Format | Purpose |
|---|---|---|---|
| `1st1k/` | First 1 000 words | TEI P5 / EpiDoc | Quick reference samples; multiple edition variants |
| `Diorisis/` | Complete work | TEI.2 | Fully tokenized + lemmatized; primary NLP source |
| `Perseus/` | Complete work | TEI P5 | Scholarly edition from Perseus Digital Library |

Not every work has all three. Coverage as of June 2026:
- **All 49 works** have `1st1k/`
- **21 works** have `Diorisis/`
- **9 works** have `Perseus/`

## File naming inside subdirectories

### 1st1k
```
tlg0086.tlgXXX.1st1K-grc1.xml   # original encoding
tlg0086.tlgXXX.1st1K-grc2.xml   # normalized encoding (alternative character set)
```

### Diorisis
```
Aristotle (0086) - <WorkTitle> (XXX).xml
```
Example: `Aristotle (0086) - De Mundo (028).xml`

### Perseus
```
tlg0086.tlgXXX.perseus-grc2.xml
```

## tokenized-files/

Parallel to `public-files/`, this directory holds XML produced by the Lexeis tokenization pipeline. Currently only `tlg0086-tlg028` (De Mundo) is present. Structure mirrors `public-files/` as output accumulates.

## What goes where

| Content | Location |
|---|---|
| Final output XML | `Lexeis-Aristotle-Texts` repo (commit to owner-specified branch only) |
| Processing scripts | `lexeis-code` repo (`Diorisis Code/`, `Glaux Code/`) |
| Session captures / working drafts | `Output/` in the Bonitz working folder |
| Transkribus correction conventions | `Context/` in the Bonitz working folder |
