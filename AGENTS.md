# Repository Guidelines

## Project Structure

`lithuanian-grammar/SKILL.md` holds the six quick checks, core rules, and topic index shared by Claude Code, pi, and Codex. Put detailed rules and tables in `lithuanian-grammar/references/`. Update the index when adding or renaming a topic.

Follow `tools/distill-brief.md` when writing a reference and `tools/verify-brief.md` when checking it against the book. `tools/fidelity-brief.md` is for a read-only review of finished files. Keep the source PDF in `source/` and generated text and page images in `build/`. Git ignores both directories.

## Local Development

Run these commands from the repository root.

- `./install.sh` links the skill for all three agents. Use `./install.sh --target codex` for a Codex-only install, then invoke it with `$lithuanian-grammar` in your prompt. In pi, use `/skill:lithuanian-grammar <request>`.
- `tools/fetch-source.sh` downloads the grammar PDF using `curl`.
- `tools/extract.sh` rebuilds the text used by the checkers in `build/book/plain.txt` using Poppler’s `pdftotext` and Python 3.

## Writing and Coding Conventions

Use lowercase topic filenames with hyphens between words, as in `case-usage.md`. Write rules in English and italicize short Lithuanian examples. Preserve diacritics and labels such as “colloquial” or “rare.” Cite printed book pages in section headings, for example `(p. 180)`. Mark corrections as `✗ *old* → ✓ *replacement*`. Place `[+]` immediately after a standard form or rule added to fill a gap in the book.

Use four-space indentation and `snake_case` names in Python. Follow the Bash scripts’ two-space indentation and `set -euo pipefail` convention.

## Testing Reference Changes

After extracting the book, run both checkers on each edited reference. Substitute your file for `nouns.md` below.

```sh
python3 -I tools/check_forms.py lithuanian-grammar/references/nouns.md
python3 -I tools/check_phrases.py lithuanian-grammar/references/nouns.md
```

Review flagged words and phrases against the cited passage. Shortened quotations can trigger a flag. The stress-mark count must be zero. Locate a phrase with `python3 -I tools/find_in_book.py "sakė jis"`. Check reproduced tables against a page image because extraction can scramble columns. For book page 180, run `tools/render_page.sh 180` (requires Poppler’s `pdftoppm`).

## Commits and Pull Requests

Follow the initial commit’s short imperative subject style (`Add lithuanian-grammar agent skill`). In a pull request, describe the change, link any related issue, and summarize the checks you ran. For a grammar correction, include the printed page so reviewers can verify it.
