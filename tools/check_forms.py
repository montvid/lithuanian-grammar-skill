"""List Lithuanian word forms in a reference file that never occur in the book.

usage: check_forms.py <reference.md> [<reference.md> ...]

Looks at words inside *italics*, inside table cells, and any word with a Lithuanian
diacritic. Prints those that do not occur anywhere in the book text. A listed word is
not necessarily wrong (it may be English, a trimmed example, or a marked [+] addition),
but each one deserves a look: typos and invented forms show up here.
"""
import re, sys, unicodedata

import os
BOOK = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'build', 'book', 'plain.txt')
LT = 'ąčęėįšųūžĄČĘĖĮŠŲŪŽ'
WORD = re.compile(r"[A-Za-z" + LT + r"]+")

def book_words():
    t = open(BOOK, encoding='utf-8').read()
    t = re.sub('­\\s*', '', t)                 # soft hyphen + line break
    t = re.sub(r'(?<=\w)-\n(?=\w)', '', t)          # hard hyphen at line end
    # letter-spaced emphasis: "D r a u g a s" -> also index the joined run
    words = set(w.lower() for w in WORD.findall(t))
    runs = []
    for run in re.findall(r'(?:\b[A-Za-z' + LT + r'] ){2,}[A-Za-z' + LT + r']\b', t):
        runs.append(run.replace(' ', '').lower())
    words.update(runs)
    # adjacent emphasised words run together, so also allow a match inside a spaced run
    return words, '|'.join(runs)

def candidates(md):
    out = []
    for n, line in enumerate(md.split('\n'), 1):
        spans = re.findall(r'\*([^*]+)\*', line)
        if line.lstrip().startswith('|'):
            spans.append(line)
        for w in WORD.findall(line):
            if any(c in LT for c in w):
                spans.append(w)
        seen = set()
        for sp in spans:
            for m in WORD.finditer(sp):
                w = m.group(0)
                if len(w) < 4 or w.lower() in seen:
                    continue
                # skip bare endings / affixes written as -as, -imas, ne-
                a, b = m.start(), m.end()
                if (a > 0 and sp[a-1] == '-') or (b < len(sp) and sp[b:b+1] == '-'):
                    continue
                seen.add(w.lower())
                out.append((n, w))
    return out

def main():
    words, spaced = book_words()
    for path in sys.argv[1:]:
        md = unicodedata.normalize('NFC', open(path, encoding='utf-8').read())
        marks = [c for c in unicodedata.normalize('NFD', md) if c in '̀́̃']
        missing = {}
        for n, w in candidates(md):
            lw = w.lower()
            if lw in words or (len(lw) > 4 and lw in spaced):
                continue
            missing.setdefault(lw, []).append(n)
        print(f'== {path}: {len(missing)} word(s) not found in the book; stress marks in file: {len(marks)}')
        for w, ns in sorted(missing.items(), key=lambda x: x[1][0]):
            print(f'  line {ns[0]:>4}: {w}' + (f'  (+{len(ns)-1} more)' if len(ns) > 1 else ''))

if __name__ == '__main__':
    main()
