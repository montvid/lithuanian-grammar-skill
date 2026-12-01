"""List forms absent from the source word index, including marked additions.

usage: check_forms.py <reference.md> [<reference.md> ...]

Scan italic examples, table cells and words containing Lithuanian diacritics.
Only complete source words confirm a form. Review missing forms against the PDF.
"""
from pathlib import Path
import re
import sys
import unicodedata

# -I omits the script directory; import the helper alongside this script.
sys.path.insert(0, str(Path(__file__).resolve().parent))
from book_text import corpus_pages, italic_spans


LT = 'ąčęėįšųūžĄČĘĖĮŠŲŪŽ'
WORD = re.compile(r"[A-Za-z" + LT + r"]+")


def candidates(md):
    for n, line in enumerate(md.splitlines(), 1):
        in_table = line.lstrip().startswith('|')
        spans = [(start, end) for start, end, _ in italic_spans(line)]
        seen = set()
        for match in WORD.finditer(line):
            word = match[0].lower()
            a, b = match.span()
            if len(word) < 4 or word in seen:
                continue
            if (a and line[a-1] == '-') or line[b:b+1] == '-':
                continue
            if in_table or any(c in LT for c in word) or any(start <= a < end for start, end in spans):
                seen.add(word)
                yield n, word


def main():
    words = {word for page in corpus_pages() for word in page}
    for path in sys.argv[1:]:
        md = unicodedata.normalize('NFC', Path(path).read_text(encoding='utf-8'))
        marks = [c for c in unicodedata.normalize('NFD', md) if c in '̀́̃']
        missing = {}
        for n, word in candidates(md):
            if word not in words:
                missing.setdefault(word, []).append(n)
        print(f'== {path}: {len(missing)} word(s) not found in the book; stress marks in file: {len(marks)}')
        for w, ns in missing.items():
            print(f'  line {ns[0]:>4}: {w}' + (f'  (+{len(ns)-1} more)' if len(ns) > 1 else ''))


if __name__ == '__main__':
    main()
