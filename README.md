# lithuanian-grammar skill

An agent skill (Claude Code, pi) for writing correct standard Lithuanian. It is distilled from
*Praktinė bendrinės lietuvių kalbos gramatika* (Balčiūnienė, Drukteinis, Kazlauskaitė, Vaskelienė;
Vilnius University Press, 2024; approved by the State Commission of the Lithuanian Language, VLKK),
which VLKK publishes as a free PDF. The reference files summarise its rules in English and quote short
examples from it; the book remains © its authors and VLKK.

## Layout

| Path | What it is |
|---|---|
| `lithuanian-grammar/SKILL.md` | The skill: six quick checks, core rules, index of reference files |
| `lithuanian-grammar/references/*.md` | 24 lookup files, one per topic, with book page numbers |
| `install.sh` | Links (or copies) the skill into `~/.claude/skills` and `~/.pi/agent/skills` |
| `tools/` | Extraction and checking scripts, and the briefs used to distil and verify the references |
| `source/`, `build/` | Not in the repository: the grammar PDF and the text extracted from it (see below) |

## Install

```
./install.sh              # symlink: edits here take effect immediately
./install.sh --copy       # independent copy
./install.sh --uninstall
```

Claude Code loads the skill on its own when a task involves Lithuanian. In pi a local model may not
load it unprompted; force it with `/skill:lithuanian-grammar <request>`.

## Conventions in the reference files

- `✗` non-standard form, `✓` its replacement; "(p. 180)" is the book page.
- `[+]` marks a standard form or rule that is not printed in the book and was added to fill a gap.
- For cases and prepositions the book separates main from peripheral meanings; peripheral ones sit at
  the edge of the norm.

## Rebuilding and checking

The book itself is not redistributed here. It is published free of charge by VLKK; the scripts fetch it
and rebuild the text the checkers need:

```
tools/fetch-source.sh                              # download the PDF from vlkk.lt into source/
tools/extract.sh                                   # PDF -> build/book/*.txt
python3 -I tools/check_forms.py   lithuanian-grammar/references/nouns.md   # words not found in the book
python3 -I tools/check_phrases.py lithuanian-grammar/references/nouns.md   # examples not found verbatim
python3 -I tools/find_in_book.py "sakė jis"        # locate a phrase, even if letter-spaced in the book
tools/render_page.sh 180                           # page image, for checking tables
```

The PDF stores stressed letters as private-use glyphs of the Palemonas font; `tools/decode.py` maps
them back to real letters. Tables come out scrambled in the extracted text, so check them on page images.
