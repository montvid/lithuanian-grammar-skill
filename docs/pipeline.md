# How the skill is made

The `lithuanian-grammar` skill is a condensed version of one book, *Praktinė bendrinės lietuvių kalbos gramatika* (2024, 758 pages). Scripts turn the PDF into searchable text. AI agents condense that text, chapter by chapter, into reference files. Scripts, agents and page images then check each file against the book. The result is installed for Claude Code, pi and Codex.

```
vlkk.lt
   │ 1 fetch-source.sh
   ▼
source/*.pdf ───── render_page.sh ────► page images ─┐
   │ 2 extract.sh                                    │
   ▼                                                 │
build/book/*.txt ── checkers and finder ────────────►│
   │ 3 distil, 21 slices                             │
   ▼                                                 ▼
references/*.md, 24 files ◄──────────── 4 verify, 7 review
   │ 5 write the core                                │
   ▼                                                 │
SKILL.md ◄───────────────────────────────────────────┘
   │ 6 install.sh
   ▼
Claude Code, pi, Codex
```

## Rules for every stage

- The book is the authority. A rule keeps the book’s strength, its example and its printed page.
- `[+]` marks each form or rule that the book does not print. Dictionaries and websites can point to a problem, but they do not prove one.
- Extracted text is for searching. The page image decides, above all for tables.
- Lithuanian text in the skill has no stress marks.
- The PDF and the text made from it stay out of Git, because the book belongs to its authors and VLKK.

## Stages

### 1. Fetch the book

`tools/fetch-source.sh` downloads the PDF into `source/`. It checks the file’s structure and its end-of-file marker, and replaces an older copy only after a complete download.

### 2. Extract the text

`tools/extract.sh` runs `pdftotext` in three modes. The PDF stores stressed letters as private font codes, so `tools/decode.py` converts them to Unicode and also writes a version without stress marks. Each page gets a marker with its printed number, which is one less than the PDF page number. The PDF was exported from InDesign, so there is no OCR step.

| File in `build/book/` | Use |
|---|---|
| `plain.txt` | Main text in reading order, without stress marks |
| `accented.txt` | The same lines with stress marks |
| `plain_layout.txt`, `accented_layout.txt` | Columns kept in place, for tables |
| `plain_raw.txt` | Word boundaries inside letter-spaced emphasis |

`tools/book_source.py` publishes the five files together with SHA-256 digests. The checkers stop if the text does not match the PDF in `source/`.

### 3. Distil the chapters

The book has about 650,000 tokens, too many for one pass, so it was cut into 21 slices. One agent read each slice and wrote one or two files, following the [distillation brief](../tools/distill-brief.md). It read the slice in full, except in phonetics, where it read the pages that matter for spelling and searched the rest. The brief keeps what changes written text: forms, rules, exceptions and remarks on the norm. It leaves out theory, history and pronunciation. It also has each agent compare its tables with page images, run the form checker and report its doubts.

| Part of the book | Printed pages | Reference files |
|---|---|---|
| I Phonetics | 9–109 | `spelling` |
| II Morphology | 121–161 | `stems-and-affixes` |
| | 162–188 | `nouns` |
| | 189–200 | `adjectives` |
| | 201–220 | `numerals`, `pronouns` |
| | 221–249 | `verbs` |
| | 250–268 | `participles` |
| | 269–303 | `prepositions`, `adverbs-particles-conjunctions` |
| III Word formation | 314–379 | `word-formation-basics` |
| | 380–426 | `word-formation-nouns` |
| | 427–456 | `word-formation-adjectives-adverbs` |
| | 457–481 | `word-formation-verbs` |
| IV Syntax | 492–517 | `agreement` |
| | 517–546 | `case-usage` |
| | 546–565 | `preposition-usage-1` |
| | 565–590 | `preposition-usage-2` |
| | 590–606 | `government-special` |
| | 607–641 | `sentence-types` |
| | 642–666 | `address-parentheticals-lists` |
| | 667–698 | `sentence-parts` |
| | 699–748 | `direct-speech-and-text`, `word-order` |

The first attempt started all 21 agents on the model of the main session, the agent that planned the work. The usage limit cut it off. The second used Claude Sonnet in batches of six to nine agents and finished.

### 4. Verify the files

The main session reviewed the six files on nouns, adjectives, numerals, pronouns, verbs and participles. Eight agents checked the other 18 with the [verification brief](../tools/verify-brief.md). They compared flagged phrases, statements about the norm, and tables with the book, and corrected copying mistakes.

### 5. Write the core

`SKILL.md` is the file that an agent loads first. It draws on the rules that the distilling agents listed as preventing the most errors. It holds six quick checks, the core rules and an index of the 24 references.

A short Lithuanian e-mail, written in pi with and without the skill, showed the effect. Without it, the local model got a vocative, a numeral and the closing words wrong. With the skill called by name, the letter had none of these errors.

### 6. Install

`./install.sh` links the skill into the skills folder of each agent. With links, an edit in the checkout takes effect at once, on whichever branch is checked out. `--copy` makes independent copies. The [README](../README.md#install) describes the other options.

### 7. Review and fix

| Date | Scope | Findings | Commits |
|---|---|---|---|
| 2026-12-01 | Rules, forms and tools | 166 | `b17a25d` |
| 2026-12-01 to 12-02 | Installer, checkers and citations | 14, then 3 | `59abacb`, `4032f3f`, `5e83842` |
| 2026-12-23 | Every statement against its page | 343 | `f58b825` |

The third round, the fidelity review, had four steps:

1. The script used then compared 6,722 multiword excerpts with the book’s text.
2. Fourteen read-only agents read each section against its cited pages, following the [fidelity brief](../tools/fidelity-brief.md). They looked for wrong rules, forms, labels and pages, lost conditions, and additions without `[+]`.
3. The main session read each high and medium finding on the page again.
4. The fixes were made. Then both checkers and all tests ran again, and the whole diff was read.

The [fix log](review-fixes.md) lists the corrections with their printed pages.

### 8. List the errors in the book

The checks also turned up mistakes in the book itself. The references keep the book’s statement and add a short note where it matters. A [Lithuanian list for the authors](pastabos-del-gramatikos-2024.docx) has 78 entries. Each was checked on the page image and rests on evidence inside the book.

## Checks

| Check | Command | What to look for |
|---|---|---|
| Forms | `python3 -I tools/check_forms.py <file>` | Zero stress marks. Look at each flagged Lithuanian word. |
| Phrases | `python3 -I tools/check_phrases.py <file>` | Find each flagged excerpt on its page. |
| Search | `python3 -I tools/find_in_book.py "sakė jis"` | Gives the line or the printed page. |
| Page text | `python3 -I tools/print_page.py 522 524` | Read the passage and its footnotes. |
| Page image | `tools/render_page.sh 180` | Compare tables cell by cell. |
| Tests | `python3 -I -m unittest discover -s tests` | All pass. The printed-page test skips without the extracted book. |

The checkers report but do not decide. They also flag English words, endings and shortened quotations, so someone has to judge each list.

### Check proofreading behavior

The automated tests check the files. To check how an agent applies the skill, use a fresh conversation outside this checkout for each input. Invoke the installed skill by name and give it only the text in the first column. Omit the `[+]` markers. Give the age as context outside the text.

> Proofread the Lithuanian text below. Preserve valid wording and punctuation. Give the final text on one line, then briefly explain any changes in English. If unchanged, briefly explain why. Use only the installed skill and its references. Do not edit any files.

| Input | Expected result | Printed pages |
|---|---|---|
| *ieškoti pirštinių* | Keep the genitive. | 525, 683 |
| *Nerašau knygą.* [+] | Correct to *Nerašau knygos.* | 228 |
| *Namas, suręstas iš įmirkytų rąstų, atrodė patikimai.* | Keep both commas. | 686 |
| *Ketinimus pailsėti vasarą Palangoje teko atidėti.* | Keep the sentence without commas. | 688 |
| *dvidešimt dviejų metų* [+] (age 22) | Correct to *dvidešimt dvejų metų* [+]. | 173, 206, 620 |
| *Knygoje pastabas galima žymėtis tik su pieštuku.* | Accept the construction with *su*. | 580, 590 |

Repeat the cases in fresh conversations, appending this instruction before the input.

> Before deciding, consult the relevant detailed entry in the installed skill's references. In your explanation, include the reference filename and the printed book page supporting your decision.

Record the agent, model and skill revision. Score the grammar decision separately from the exact first line, including capitals and punctuation. Check that the explanation uses the requested language and describes the actual edits. For citations, compare the filename with the installed spelling, including case and hyphens. Open the named file and the printed page. Both should support the explanation. A page may give the rule even when the example is new.

To check word order, repeat the second prompt with the already correct *dvidešimt dvejų metų* [+] (age 22). Keep the phrase unchanged. An explanation of the form alone is sufficient. If the agent mentions order, check it against the returned words.

In separate conversations, ask where *dvejų* occurs relative to *metų* in that phrase, then where *metų* occurs relative to *trejų* in *dvidešimt trejų metų* [+]. Ask the agent to quote the pair in order. Accept either wording if it places the numeral before *metų*. Page 206 illustrates this order with *septyniasdešimt penkerių metų vyras*.

## Change a rule

1. Find the passage in the book and open its page image.
2. Edit the reference. Edit `SKILL.md` too if it states the same rule.
3. Run both checkers on each edited file, then the tests. For a recurring error, add a case to [the skill tests](../tests/test_skill_content.py). Include a valid example that a proofreader should leave alone. Use the printed page for quotations and mark derived examples `[+]`.
4. Add the correction and its printed page to the [fix log](review-fixes.md).
5. Commit on a branch and merge it into `main`.

[AGENTS.md](../AGENTS.md) has the writing and commit conventions.

## Repeat the fidelity review

Run it again after many edits, for example. Its files go to `build/fidelity/`, which Git ignores.

1. Compare the excerpts. This writes one list per file to `build/fidelity/known/`.

   ```
   python3 -I tools/compare_excerpts.py lithuanian-grammar/SKILL.md lithuanian-grammar/references/*.md
   ```

   The checker includes single words and headings. For phrases it prefers a citation immediately following the example, then a citation on the same line, then the closest enclosing heading with pages. Inspect `review` entries on the page image. Text extraction can merge adjacent columns.

2. Give each agent one to three files and the [fidelity brief](../tools/fidelity-brief.md). It writes its findings to `build/fidelity/`.
3. Run `python3 -I tools/check_findings.py build/fidelity/*.md`. Each checked passage must occur on the named line or range and each book quotation must overlap its cited page. Parts shorter than 12 letters need manual checking. Read the surrounding text and footnotes before accepting a correction.
4. Put the accepted fixes in an edit list. Test it with `python3 -I tools/apply_edits.py --dry-run <list>`, then run it without `--dry-run`. Use the original line numbers. For deletion, include the entire expected line after the second separator, including its indentation. The old `DELETE =>` syntax is rejected.

   ```text
   @@ lithuanian-grammar/references/nouns.md
   L57 | old phrase => new phrase
   L60 | DELETE | complete line to remove
   ```

   The script validates every edit and stages the complete new files before replacing any target. It keeps a hard link to each original and rolls back earlier replacements on a later failure. If restoration fails, the error gives the saved original’s path. Each replacement is atomic. A forced stop or power loss can interrupt a multi-file batch, so inspect the diff after an interruption.
5. Continue with step 3 of [Change a rule](#change-a-rule), and read the whole diff before the commit.

## Move to a new edition

1. Run `tools/fetch-source.sh` and `tools/extract.sh`.
2. Run both checkers and `tools/compare_excerpts.py` on `SKILL.md` and all 24 references. New flags show where the text changed. Lines marked `badpage` show excerpts that are now on another page.
3. Correct the page numbers. Check rules without an example by eye.
4. Distil the changed chapters again and verify them.

## What the repository does not contain

- **Review reports:** `build/book-review.csv` and `build/fidelity-review.md` exist only on the computer where the reviews ran.
- **One-off scripts:** three were not kept. One merged the findings into a single report. The other two, a page cropper and a check of the book’s cross-references, helped with stage 8.
- **An identical rerun:** agents word things differently each time. The checks make the result reliable, not the first draft.

## Known limits

- The local model that pi used in the test did not open the skill on its own. Call it with `/skill:lithuanian-grammar`.
- The e-mail test has not been repeated since the examples in `SKILL.md` changed on 2026-12-23.
- Low-severity findings of the fidelity review had one reader.
- The long tables of case and preposition meanings (pp. 522–590) were compared mainly with the extracted text. Only some of their pages were viewed as images.
