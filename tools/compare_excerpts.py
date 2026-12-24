"""Compare italic Lithuanian examples, including words and headings, with the book.

usage: compare_excerpts.py [--out DIR] <reference.md> [<reference.md> ...]

Writes DIR/<name>.txt for each file (default DIR: build/fidelity/known), with
one line for each excerpt that needs a look:

  altered  the closest passage has other words or word forms
  omitted  the passage has the same words with more words between them
  absent   the book has no similar passage
  badpage  two or more words are printed, but on none of the pages cited for them
  review   the raw words match, but the page layout does not confirm the phrase

Skip [+] additions and likely English glosses. Prefer the citation attached
to the example, then a line citation, then the nearest enclosing heading.
A shortened quotation shows up as omitted.
"""
import argparse
from collections import Counter, defaultdict
from difflib import SequenceMatcher
from pathlib import Path
import re
import sys
import unicodedata

sys.path.insert(0, str(Path(__file__).resolve().parent))
from book_source import ROOT, book_file
from book_text import REMOVE_JOIN, TOKEN, italic_spans, pages, phrase_pages, phrase_words, reference_text
from check_phrases import ENGLISH


KINDS = ('altered', 'omitted', 'absent', 'badpage', 'review')
CITATION = re.compile(r'\bpp?\.\s*(\d+(?:\s*[–-]\s*\d+)?(?:\s*,\s*\d+(?:\s*[–-]\s*\d+)?)*)')
PAGE_RANGE = re.compile(r'(\d+)(?:\s*[–-]\s*(\d+))?')
SEPARATOR = re.compile(r'/|;|…|\.\.\.|[()\[\]→=:≈<>⇨↔~]')
RUNNING_HEAD = re.compile(r'(?:\d+\s*)?(?:I|II|III|IV)\.\s+(?:FONETIKA|MORFOLOGIJA|ŽODŽIŲ DARYBA|SINTAKSĖ)\.')
# A dash with spaces can also separate two words, so each pattern is tried by itself.
HYPHENATED = (re.compile(r'[^\W\d_]+(?:-\n?[^\W\d_]+)+'), re.compile(r'[^\W\d_]+(?:\s?[-–]\s?[^\W\d_]+)+'))


class Book:
    """The whole book as one sequence of words, with the printed page of each."""

    def __init__(self, path):
        self.words, self.page_of = [], []
        self.layout = {p.number: p for p in phrase_pages(path.parent)}
        self.places = defaultdict(list)
        self.hyphenated = defaultdict(set)      # 'aeroklubas' printed as 'aero-klubas'
        for number, _, text in pages(path):
            lines = text.splitlines()
            body = '\n'.join(line for i, line in enumerate(lines)
                             if i > 2 or not RUNNING_HEAD.match(line.strip()))
            for match in TOKEN.finditer(body):
                word = REMOVE_JOIN.sub('', match[0]).lower()
                self.places[word].append(len(self.words))
                self.words.append(word)
                self.page_of.append(number)
            for pattern in HYPHENATED:
                for match in pattern.finditer(text):
                    self.hyphenated[re.sub(r'[-–\s]', '', match[0]).lower()].add(number)

    def confirmed(self, start, words):
        """Check each page of a match without losing prose across a page break."""
        first = self.page_of[start]
        last = self.page_of[start + len(words) - 1]
        if first == last:
            parts = [(first, words)]
        elif first is not None and last == first + 1:
            split = self.page_of.index(last, start) - start
            parts = [(first, words[:split]), (last, words[split:])]
        else:
            return False
        return all(page in self.layout and self.layout[page].status(' ' + ' '.join(part) + ' ') == 'confirmed'
                   for page, part in parts)

    def pages_with(self, words):
        """Return confirmed pages and pages needing visual inspection."""
        if len(words) == 1:
            found = {self.page_of[i] for i in self.places.get(words[0], ())}
            return found | self.hyphenated.get(words[0], set()), set()
        rare = min(words, key=lambda word: len(self.places.get(word, ())))
        offset, found, review = words.index(rare), set(), set()
        for i in self.places.get(rare, ()):
            start, end = i - offset, i - offset + len(words)
            if start >= 0 and self.words[start:end] == words:
                matches = found if self.confirmed(start, words) else review
                matches.update((self.page_of[start], self.page_of[end-1]))
        return found, review - found

    def closest(self, words):
        """Return (number of shared words, start, end) of the most similar passage."""
        counts = {word: len(self.places.get(word, ())) for word in words}
        anchors = [word for word in sorted(counts, key=lambda word: (counts[word], word))
                   if 0 < counts[word] <= 400][:4]
        best, seen = None, set()
        for anchor in anchors:
            for i in self.places[anchor]:
                low = max(0, i - 2*len(words) - 6)
                if (anchor, low // 4) in seen:
                    continue
                seen.add((anchor, low // 4))
                window = self.words[low:i + 2*len(words) + 8]
                blocks = [block for block in SequenceMatcher(None, words, window, autojunk=False).get_matching_blocks()
                          if block.size]
                if not blocks:
                    continue
                first, last = blocks[0], blocks[-1]
                rank = sum(block.size for block in blocks), first.b - last.b - last.size
                if best is None or rank > best[0]:
                    # Widen the passage to show what the book has at either edge.
                    start = max(0, first.b - first.a)
                    end = min(len(window), last.b + len(words) - last.a)
                    best = rank, low + start, low + end
        return best and (best[0][0], best[1], best[2])


def cited_pages(text):
    found = set()
    for citation in CITATION.finditer(text):
        for first, last in PAGE_RANGE.findall(citation[1]):
            last = last or first
            if int(last) < int(first):          # 575–8 means 575–578
                last = first[:-len(last)] + last
            found.update(range(int(first), min(int(last), int(first) + 80) + 1))
    return found


def page_list(numbers):
    numbers = sorted(numbers)
    return ', '.join(map(str, numbers[:12])) + (' …' if len(numbers) > 12 else '')


def difference(book, words):
    """Classify an excerpt that the book does not print word for word."""
    if len(words) == 1:
        return 'absent', 'the word is not in the book', ''
    match = book.closest(words)
    if match is None or match[0] < max(2, len(words) / 2):
        return 'absent', 'no similar passage', ''
    _, start, end = match
    passage = book.words[start:end]
    changes = [(kind, ' '.join(words[a:b]), ' '.join(passage[c:d]))
               for kind, a, b, c, d in SequenceMatcher(None, words, passage, autojunk=False).get_opcodes()
               if kind != 'equal']
    page, shown = f'p. {book.page_of[start]}', ' '.join(passage)[:220]
    if all(kind == 'insert' for kind, _, _ in changes):
        return 'omitted', page, shown
    changed = '; '.join(f'[{old}] → [{new}]' for kind, old, new in changes if kind != 'insert')
    return 'altered', f'{page} {changed}', shown


def excerpts(line):
    """Keep the position of each span so its citation stays with the example."""
    for _, end, span in italic_spans(line):
        if re.match(r'[*_]{0,2}\s*\[\+\]', line[end:]):
            continue
        for piece in SEPARATOR.split(span):
            words = phrase_words(piece)
            if words and sum(word in ENGLISH for word in words) * 2 < len(words):
                yield end, piece.strip(), words


def compare_part(book, part, words, cited):
    printed, uncertain = book.pages_with(words)
    if not printed and not uncertain and ',' in part:
        for item in part.split(','):
            item_words = phrase_words(item)
            if item_words:
                yield from compare_part(book, item.strip(), item_words, cited)
        return
    if not printed and not uncertain and '-' in part:
        printed = book.hyphenated.get(''.join(words), set())
    if uncertain and (not printed or (uncertain & cited and not printed & cited)):
        yield part, 'review', f'check layout on {page_list(uncertain)}', ''
    elif not printed:
        yield part, *difference(book, words)
    elif len(words) > 1 and cited and not printed & cited:
        yield part, 'badpage', f'cited {page_list(cited)}', f'printed on {page_list(printed)}'


def review(text, book):
    """Return the number of excerpts and a row for each one that needs a look."""
    count, rows = 0, []
    headings = []
    for n, line in enumerate(unicodedata.normalize('NFC', text).splitlines(), 1):
        mark = re.match(r'(#+)\s', line)
        here = cited_pages(line)
        if mark:
            depth = len(mark[1])
            while headings and headings[-1][0] >= depth:
                headings.pop()
            if here:
                headings.append((depth, here))
        fallback = here or (headings[-1][1] if headings else set())
        for end, piece, words in excerpts(line):
            count += 1
            attached = CITATION.match(line[end:].lstrip(' \t*_,.()'))
            cited = cited_pages(attached[0]) if attached else fallback
            for result in compare_part(book, piece, words, cited):
                rows.append((n, *result))
    return count, rows


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument('references', nargs='+', type=Path)
    parser.add_argument('--out', type=Path, default=ROOT / 'build' / 'fidelity' / 'known', metavar='DIR',
                        help='folder for the lists (default: build/fidelity/known)')
    args = parser.parse_args()
    texts = [(path, reference_text(path)) for path in args.references]
    book = Book(book_file('plain_raw.txt'))
    args.out.mkdir(parents=True, exist_ok=True)
    for path, text in texts:
        total, rows = review(text, book)
        counts = Counter(row[2] for row in rows)
        (args.out / f'{path.stem}.txt').write_text(
            ''.join(f'line {n} [{kind}] {part} | {detail} | {passage}\n' for n, part, kind, detail, passage in rows),
            encoding='utf-8')
        print(f'{path.name}: {total} excerpts, ' + ', '.join(f'{counts[kind]} {kind}' for kind in KINDS))


if __name__ == '__main__':
    try:
        main()
    except (OSError, ValueError) as error:
        sys.exit(f'{Path(__file__).name}: {error}')
