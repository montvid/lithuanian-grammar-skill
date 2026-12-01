# lithuanian-grammar skill

An agent skill for writing correct standard Lithuanian with Claude Code, pi, or Codex. It is distilled from
*Praktinė bendrinės lietuvių kalbos gramatika* (Balčiūnienė, Drukteinis, Kazlauskaitė, Vaskelienė;
Vilnius University Press, 2024; approved by the State Commission of the Lithuanian Language, VLKK),
which VLKK publishes as a free PDF. The reference files summarise its rules in English and quote short
examples from it; the book remains © its authors and VLKK.

## Layout

| Path | What it is |
|---|---|
| `lithuanian-grammar/SKILL.md` | The skill: six quick checks, core rules, index of reference files |
| `lithuanian-grammar/references/*.md` | 24 lookup files, one per topic, with book page numbers |
| `install.sh` | Links or copies the skill into `~/.claude/skills`, `~/.pi/agent/skills`, and `~/.agents/skills` (Codex) |
| `tools/` | Extraction and checking scripts, and the briefs used to distil and verify the references |
| `source/`, `build/` | Not in the repository: the grammar PDF and the text extracted from it (see below) |

## Install

```
./install.sh                     # link the skill for all three agents
./install.sh --target codex      # link the skill for Codex only
./install.sh --copy              # install independent copies
./install.sh --uninstall         # remove managed installations
```

Use `--target claude`, `--target pi`, or `--target codex` with any mode to select one agent.
The installer uses Bash and Python 3 on POSIX. It manages links to this checkout and records
the files it installs with `--copy`. An update or uninstall skips foreign links, unmarked copies
from older versions, and copies with local edits. To replace a skipped installation, move it
aside first so you can keep or compare its contents.

Claude Code loads the skill when a task involves Lithuanian. In Codex, invoke it with
`$lithuanian-grammar` in your prompt. In pi, use `/skill:lithuanian-grammar <request>`.

## Conventions in the reference files

- `✗` non-standard form, `✓` its replacement; "(p. 180)" is the book page.
- `[+]` marks a standard form or rule that is not printed in the book and was added to fill a gap.
- The book classifies some meanings as peripheral because they occur in fixed expressions, including
  *priėjome prie išvadų*. Follow the register or usage judgment for each construction (pp. 575, 589).

## Rebuilding and checking

VLKK publishes the source PDF free of charge. Rebuilding requires Bash, Python 3 and Poppler.
Fetching also uses `curl`, and the page-image cache uses `shasum`.

```
tools/fetch-source.sh                              # download the PDF from vlkk.lt into source/
tools/extract.sh                                   # PDF -> build/book/*.txt
python3 -I tools/check_forms.py   lithuanian-grammar/references/nouns.md   # unmatched forms and stress marks
python3 -I tools/check_phrases.py lithuanian-grammar/references/nouns.md   # unmatched sequences of whole words
python3 -I tools/find_in_book.py "sakė jis"        # locate a phrase, even if letter-spaced in the book
tools/render_page.sh 180                           # page image, for checking tables
```

The fetcher checks the PDF structure and end-of-file marker before replacing a stored PDF. Extraction decodes
the Palemonas font and numbers physical pages from the cover (book p. 0). The checkers use
`build/book/plain_raw.txt` for word boundaries. The finder reports line numbers in `plain.txt`
and labels uncertain letter spacing as approximate. A flagged excerpt can be shortened or cross a
page boundary. Check the page image for ambiguous examples, table columns, and specialist phonetic
symbols that retain the book’s private font encoding.

Run `python3 -I -m unittest discover -s tests` for the offline regression suite. It exercises the
installer in temporary home directories, source handling, page rendering and both reference checkers.
The [review fix log](docs/review-fixes.md) records each correction and its book pages.
