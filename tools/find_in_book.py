"""Find a phrase and show its original plain.txt line numbers and context.

usage: find_in_book.py "<phrase>" [first_line last_line]

Reports up to six hits, preferring confirmed whole-word matches. A hit can
give a printed page when extraction obscures its line. Check the page image
for approximate matches and possible table-cell joins.
"""
import argparse
from bisect import bisect_right
from pathlib import Path
import re
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from book_source import book_directory
from book_text import page_view, phrase_pages, phrase_words


def search_page(pattern, page, lo, hi):
    view, starts, source = page_view(page.text, page.raw)
    first, text = page.first, page.text
    newlines = [m.start() for m in re.finditer('\n', text)]
    for match in pattern.finditer(view):
        a, b = match.span(1)
        start = source[bisect_right(starts, a) - 1].start
        end = source[bisect_right(starts, b - 1) - 1].end
        line = first + bisect_right(newlines, start)
        if line < lo or first + bisect_right(newlines, end-1) > hi:
            continue
        uncertain = '~' in view[max(0, a-1):b+1]
        yield line, uncertain


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument('phrase')
    parser.add_argument('first_line', type=int, nargs='?', default=1)
    parser.add_argument('last_line', type=int, nargs='?', default=sys.maxsize)
    args = parser.parse_args()
    words = phrase_words(args.phrase)
    if not words:
        parser.error('the phrase must include a word')
    lo, hi = args.first_line, args.last_line
    if lo < 1 or hi < lo:
        parser.error('line numbers must be positive and ordered')
    # In a spaced run, a gap may separate letters or whole words. Known gaps
    # must match the query's boundaries, including its initial and final edge.
    query = '[ ~]'.join('~?'.join(re.escape(c) for c in word) for word in words)
    pattern = re.compile(r'(?<![^ ~])(?=(' + query + r')(?![^ ~]))')
    phrase = ' ' + ' '.join(words) + ' '
    joined = ''.join(words)
    directory = book_directory()
    confirmed, approximate, page_hits = [], [], []
    for page in phrase_pages(directory):
        if page.first > hi:
            break
        last = page.first + len(page.text.splitlines()) - 1
        if last < lo:
            continue
        if len(words) == 1:
            status = 'confirmed' if phrase in page.words else 'absent'
        else:
            status = page.status(phrase)
        # Raw-only column matches may have no corresponding line. Conversely,
        # a letter-spaced plain candidate can still warrant an approximate hit.
        located = False
        normal_letters = ''.join(phrase_words(page.text))
        if joined in normal_letters and len(words) > 1 and status == 'confirmed':
            # If one occurrence is genuine and another only crosses table cells,
            # the page establishes the phrase but cannot identify both lines.
            plain_hits = sum(1 for _ in re.finditer(r'(?=' + re.escape(phrase) + ')', page.plain))
            if plain_hits > 1 and plain_hits > sum(1 for _ in page.layout.occurrences(words)):
                status = 'review'
        matches = search_page(pattern, page, lo, hi) if joined in normal_letters else ()
        for line, uncertain in matches:
            if uncertain:
                target = approximate
                label = ' (approximate: uncertain word boundaries)'
            elif status == 'confirmed':
                target, label = confirmed, ''
            elif status == 'review':
                target = approximate
                label = f' (check extraction on printed p. {page.number})'
            else:
                continue
            located = True
            if len(target) < 6 and (line, label) not in target:
                target.append((line, label))
        # Column interleaving may leave no honest plain.txt line for a raw
        # hit. Only show the page-level result if the range contains it all.
        if (not located and len(words) > 1 and status != 'absent'
                and lo <= page.first and last <= hi):
            label = ('check extraction' if status == 'review' else 'confirmed in layout')
            page_hits.append(f'--- printed p. {page.number} ({label}; no corresponding plain.txt line)')
        if len(confirmed) == 6:
            break
    confirmed_lines = {line for line, _ in confirmed}
    hits = confirmed + [hit for hit in approximate if hit[0] not in confirmed_lines]
    if not hits and not page_hits:
        print('NOT FOUND:', args.phrase)
        return
    lines = (directory / 'plain.txt').read_text(encoding='utf-8').split('\n')
    for line, label in hits[:6]:
        print(f'--- line {line}{label}')
        for j in range(max(1, line - 1), min(len(lines), line + 2) + 1):
            print(f'{j}: {lines[j-1][:260]}')
    for hit in page_hits[:max(0, 6-len(hits))]:
        print(hit)


if __name__ == '__main__':
    try:
        main()
    except (OSError, UnicodeError) as error:
        sys.exit(f'{Path(__file__).name}: {error}')
