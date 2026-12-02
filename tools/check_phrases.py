"""Flag italic phrases missing or needing a page-image check.

usage: check_phrases.py <reference.md> [...]

Punctuation and line breaks may separate words. A [+] immediately following an
example exempts that span. Shortened quotations may still warrant a manual check.
"""
import argparse
from pathlib import Path
import re
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from book_source import book_directory
from book_text import italic_spans, phrase_pages, phrase_words, reference_text


# These common English words count towards recognizing an English gloss.
# Forms such as "be", "to", "it" and the letter "a" also occur independently in
# Lithuanian, so they cannot by themselves identify the language of a span.
ENGLISH = set('the an of in on at for with and or not is are as by from that this which its only also but no yes if when than then both each other same after before between into over under about more most less noun verb word form case ending stem adjective pronoun singular plural infinitive person book read write careful'.split())


def examples(text):
    for n, line in enumerate(text.splitlines(), 1):
        for _, end, span in italic_spans(line):
            if re.match(r'[*_]{0,2}\s*\[\+\]', line[end:]):
                continue
            for piece in re.split(r'/|;|…|\.\.\.|\(|\)|→|=|:', span):
                words = phrase_words(piece)
                if '[+]' in piece or len(words) < 2:
                    continue
                if sum(word in ENGLISH for word in words) * 2 >= len(words):
                    continue
                yield n, piece.strip(), ' ' + ' '.join(words) + ' '


def review_pages(pages, phrase):
    """None means confirmed; an empty page list means no lexical match."""
    candidates = []
    for page in pages:
        status = page.status(phrase)
        if status == 'confirmed':
            return None
        if status == 'review':
            candidates.append(page.number)
    return candidates


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument('references', nargs='+', type=Path)
    args = parser.parse_args()
    pages = list(phrase_pages(book_directory()))
    results = {}
    for path in args.references:
        flagged = []
        review = []
        for n, piece, phrase in examples(reference_text(path)):
            if phrase not in results:
                results[phrase] = review_pages(pages, phrase)
            candidates = results[phrase]
            if candidates is not None:
                if candidates:
                    review.append((n, piece, candidates))
                else:
                    flagged.append((n, piece))
        print(f'== {path}: {len(flagged)} phrase(s) not found contiguously in the book; '
              f'{len(review)} need page-image review')
        for n, p in flagged:
            print(f'  {n:>4}: {p}')
        for n, p, candidates in review:
            labels = ', '.join(str(number) if number is not None else 'unnumbered' for number in candidates)
            print(f'  {n:>4}: {p} [check extraction on printed p. {labels}]')


if __name__ == '__main__':
    try:
        main()
    except (OSError, ValueError) as error:
        sys.exit(f'{Path(__file__).name}: {error}')
