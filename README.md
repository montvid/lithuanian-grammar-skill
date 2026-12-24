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
| `install.sh` | Links or copies the skill into `~/.claude/skills`, `~/.pi/agent/skills`, and `$CODEX_HOME/skills` (default `~/.codex/skills`) |
| `tools/` | Extraction, checking and review scripts, and the briefs used to distil, verify and review the references |
| `docs/` | [How the skill is made](docs/pipeline.md), the [review fix log](docs/review-fixes.md) and the [list of errors in the book](docs/pastabos-del-gramatikos-2024.docx) for its authors |
| `source/`, `build/` | Not in the repository: the grammar PDF and the text extracted from it (see below) |

## Install

```
./install.sh                     # link the skill for all three agents
./install.sh --target codex      # link the skill for Codex only
./install.sh --copy              # install independent copies
./install.sh --uninstall         # remove managed installations
```

Use `--target claude`, `--target pi`, or `--target codex` with any mode. Earlier releases used
`~/.agents/skills`, which pi also reads. The installer migrates managed installs from that shared
location to the Codex directory so each agent can be installed and removed independently.
If you set `CODEX_HOME`, choose a location whose `skills` directory is private to Codex.

After moving the checkout, run `./install.sh --previous-checkout /old/path/to/lt-skill` from its
new location. Combine this option with `--copy`, `--uninstall`, or `--target` as needed.
The installer checks link destinations and copy receipts. It reports skipped foreign or edited
installs and exits with a nonzero status. Move a skipped install outside the agents’ skills
directories to keep its contents before retrying. Installation requires Bash and Python 3 on POSIX.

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
python3 -I tools/check_phrases.py lithuanian-grammar/references/nouns.md   # missing phrases and pages to inspect
python3 -I tools/find_in_book.py "sakė jis"        # locate a phrase, even if letter-spaced in the book
python3 -I tools/print_page.py 180                 # text of a book page
tools/render_page.sh 180                           # page image, for checking tables
```

The fetcher checks the PDF structure and end-of-file marker. Extraction decodes the Palemonas font,
numbers physical pages from the cover (book p. 0), and publishes all five text files together.
Each checker reads a single extraction. If the stored PDF differs from the recorded SHA-256,
run `tools/extract.sh` again. The same command upgrades older extracts that lack a source digest.

The phrase checker and finder compare word boundaries with the printed layout. A match that
could cross table columns is reported with its printed page for inspection. The finder also
reports line numbers in `plain.txt` for matches it can locate there. Use the page image to
check cell boundaries, letter spacing, shortened quotations, and phonetic symbols that retain
the book’s private font encoding.

Run `python3 -I -m unittest discover -s tests` for the regression suite. It exercises the installer
in temporary home directories, source handling, page rendering, the review tools and examples in the
shipped skill. After `tools/extract.sh`, the same command also checks selected examples against their
exact printed pages. This one test skips when the book text is absent. No test downloads the book.
[How the skill is made](docs/pipeline.md) explains how to repeat a review.
The [review fix log](docs/review-fixes.md) records each correction and its book pages.
