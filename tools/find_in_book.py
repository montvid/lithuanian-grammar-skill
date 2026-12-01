"""Find a phrase and show its original plain.txt line numbers and context.

usage: find_in_book.py "<phrase>" [first_line last_line]

Reports at most six distinct lines, preferring confirmed whole-word matches.
If letter spacing obscures word boundaries, a hit is labelled approximate.
"""
from bisect import bisect_right
from pathlib import Path
import re
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from book_text import BOOK, Word, exact_tokens, pages, phrase_words, word_groups


class RawBoundaries:
    """Recover a spaced run only when its complete raw words have one segmentation."""

    def __init__(self, text):
        self.words = exact_tokens(text)
        self.joined = ''.join(self.words)
        self.separated = ' ' + ' '.join(self.words) + ' '
        self.boundaries = {0: 0}
        offset = 0
        for i, word in enumerate(self.words, 1):
            offset += len(word)
            self.boundaries[offset] = i

    def segment(self, letters):
        result = None
        pos = self.joined.find(letters)
        while pos != -1:
            end = pos + len(letters)
            if pos in self.boundaries and end in self.boundaries:
                words = self.words[self.boundaries[pos]:self.boundaries[end]]
                if result is not None and words != result:
                    return None
                result = words
            pos = self.joined.find(letters, pos + 1)
        return result


def nearby_fragments(text):
    """Include neighbouring fragments: Poppler may print 'Va r n a tupi'."""
    pending = []
    previous_spaced = False
    for group in word_groups(text):
        spaced = len(group) > 1
        if pending:
            gap = text[pending[-1].end:group[0].start]
            if not ((previous_spaced or spaced) and gap.isspace() and '\n' not in gap):
                yield pending
                pending = []
        pending.extend(group)
        previous_spaced = spaced
    if pending:
        yield pending


def recover_words(group, raw):
    if raw is None or len(group) == 1:
        return None
    values = raw.segment(''.join(part.text for part in group))
    if values is None:
        return None
    # Raw segmentation can join printed fragments but must not cut through one.
    ends = {}
    offset = 0
    for i, part in enumerate(group):
        offset += len(part.text)
        ends[offset] = i
    result = []
    at = offset = 0
    for value in values:
        offset += len(value)
        if offset not in ends:
            return None
        last = ends[offset]
        result.append(Word(value, group[at].start, group[last].end))
        at = last + 1
    return result


def page_view(text, raw):
    """Use spaces for known word boundaries and tildes for uncertain ones."""
    pieces, starts, source = [], [], []
    offset = 0
    for group in nearby_fragments(text):
        recovered = recover_words(group, raw)
        words = recovered or group
        for i, word in enumerate(words):
            if pieces:
                pieces.append('~' if i and not recovered else ' ')
                offset += 1
            starts.append(offset)
            source.append(word)
            pieces.append(word.text)
            offset += len(word.text)
    return ''.join(pieces), starts, source


def search_page(pattern, phrase, text, raw_text, first, lo, hi):
    raw = RawBoundaries(raw_text) if raw_text is not None else None
    raw_has_phrase = raw is None or phrase in raw.separated
    view, starts, source = page_view(text, raw)
    newlines = [m.start() for m in re.finditer('\n', text)]
    for match in pattern.finditer(view):
        a, b = match.span(1)
        start = source[bisect_right(starts, a) - 1].start
        end = source[bisect_right(starts, b - 1) - 1].end
        line = first + bisect_right(newlines, start)
        if line < lo or first + bisect_right(newlines, end-1) > hi:
            continue
        uncertain = '~' in view[max(0, a-1):b+1]
        if uncertain or raw_has_phrase:
            yield line, uncertain


def main():
    words = phrase_words(sys.argv[1])
    if not words:
        print('empty phrase')
        return
    lo = int(sys.argv[2]) if len(sys.argv) > 2 else 1
    hi = int(sys.argv[3]) if len(sys.argv) > 3 else sys.maxsize
    # In a spaced run, a gap may separate letters or whole words. Known gaps
    # must match the query's boundaries, including its initial and final edge.
    query = '[ ~]'.join('~?'.join(re.escape(c) for c in word) for word in words)
    pattern = re.compile(r'(?<![^ ~])(?=(' + query + r')(?![^ ~]))')
    phrase = ' ' + ' '.join(words) + ' '
    raw_path = BOOK.with_name('plain_raw.txt')
    raw = {n: t for n, _, t in pages(raw_path)} if raw_path.is_file() else {}
    confirmed, approximate = [], []
    for number, first, text in pages(BOOK):
        if first > hi:
            break
        if first + text.count('\n') < lo:
            continue
        for line, uncertain in search_page(pattern, phrase, text, raw.get(number), first, lo, hi):
            hits = approximate if uncertain else confirmed
            if len(hits) < 6 and line not in hits:
                hits.append(line)
        if len(confirmed) == 6:
            break
    hits = [(line, '') for line in confirmed]
    hits.extend((line, ' (approximate: uncertain word boundaries)') for line in approximate if line not in confirmed)
    if not hits:
        print('NOT FOUND:', sys.argv[1])
        return
    lines = BOOK.read_text(encoding='utf-8').split('\n')
    for line, label in hits[:6]:
        print(f'--- line {line}{label}')
        for j in range(max(1, line - 1), min(len(lines), line + 2) + 1):
            print(f'{j}: {lines[j-1][:260]}')


if __name__ == '__main__':
    main()
