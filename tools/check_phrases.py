"""Flag italic phrases missing as consecutive complete words on one book page.

usage: check_phrases.py <reference.md> [...]

Punctuation and line breaks may separate words. A [+] immediately following an
example exempts that span. Shortened quotations may still warrant a manual check.
"""
from pathlib import Path
import re
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from book_text import corpus_pages, italic_spans, phrase_words


ENGLISH = set('the a an of to in on at for with and or not is are be as by from that this which it its only also but no yes if when than then both each other same after before between into over under about more most less'.split())


def main():
    corpus = '\n'.join(' ' + ' '.join(words) + ' ' for words in corpus_pages())
    for path in sys.argv[1:]:
        flagged = []
        for n, line in enumerate(Path(path).read_text(encoding='utf-8').splitlines(), 1):
            for _, end, span in italic_spans(line):
                if re.match(r'[*_]{0,2}\s*\[\+\]', line[end:]):
                    continue
                for piece in re.split(r'/|;|…|\.\.\.|\(|\)|→|=|:', span):
                    if '[+]' in piece:
                        continue
                    words = phrase_words(piece)
                    if len(words) < 2 or sum(w in ENGLISH for w in words) * 2 >= len(words):
                        continue
                    if ' ' + ' '.join(words) + ' ' not in corpus:
                        flagged.append((n, piece.strip()))
        print(f'== {path}: {len(flagged)} phrase(s) not found contiguously in the book')
        for n, p in flagged:
            print(f'  {n:>4}: {p}')


if __name__ == '__main__':
    main()
