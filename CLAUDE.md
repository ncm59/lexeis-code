# CLAUDE.md

## Required reading before any work

Before starting **any** task in this repository, read **all** documentation under:

```
C:\Users\navee\code\lexeis\docs
```

This directory holds the project context, conventions, and instructions you need to do work correctly. Always read it first — do not begin work without it.

Current contents (read every file, including any added later):

- `Bonitz for Claude/CLAUDE.md`
- `Bonitz for Claude/Instructions.md`
- `Bonitz for Claude/Bonitz_entry_format.md`
- `Bonitz for Claude/PROJECT-NOTES.md`
- `Bonitz for Claude/Tasks.md`
- `Bonitz for Claude/Bonitz_title_abbreviations.md`
- `Bonitz for Claude/Context/overview.md`
- `Bonitz for Claude/Context/conventions.md`
- `Bonitz for Claude/Context/decoding-and-sigla.md`
- `Bonitz for Claude/Context/transkribus-misreadings.md`

The file list above is a snapshot and may be out of date. Re-enumerate the `docs` directory each session and read whatever is present, not just the files listed here.

## Repository documentation

Each repo or major subsystem that has code or structured data should be documented under `docs/` in **this repo** (`lexeis-code`). Use one subdirectory per repo/subsystem, e.g.:

```
docs/
└── Lexeis-Aristotle-Texts/
    ├── repo-structure.md   # directory layout, naming conventions, what lives where
    └── xml-formats.md      # data format specs, schema details, format comparison
```

`docs/Lexeis-Aristotle-Texts/` is the reference example of this pattern.

## Lexeis-Aristotle-Texts commit policy

`Lexeis-Aristotle-Texts` is owned by Prof. Rusten; we are contributors, not owners. Rules:
- **Never commit to `main`** in that repo.
- Only commit to branches explicitly specified by the repo owner.
- Commits there should be rare — only when delivering finalized output XML.
- All scripts and documentation live here in `lexeis-code`, not in `Lexeis-Aristotle-Texts`.
