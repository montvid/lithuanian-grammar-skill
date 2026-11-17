"""Flag italic Lithuanian phrases in a reference file that do not occur contiguously in the book.

usage: check_phrases.py <reference.md> [...]
Italic spans (*...*) are split at / ; … ... and brackets; each piece of two or more words is
looked up in the book text with all spacing and punctuation removed (so letter-spaced
emphasis in the book still matches). A flagged phrase may be a legitimately shortened
example, a marked [+] addition, or English text -- or a mis-copied form. Review each.
"""
import re, sys, unicodedata
import os
BOOK = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'build', 'book', 'plain.txt')
LT = 'ąčęėįšųūž'
def squeeze(t):
    t = unicodedata.normalize('NFC', t).lower()
    return re.sub(r'[^a-z' + LT + r']', '', t)
def book():
    t = open(BOOK, encoding='utf-8').read()
    t = re.sub(r'=====\[ PDF p\.\d+ \| knygos p\.-?\d+ \]=====', ' ', t)
    t = re.sub('­\\s*', '', t)
    return squeeze(t)
ENGLISH = set('the a an of to in on at for with and or not is are be as by from that this which it its only also but no yes if when than then both each other same after before between into over under about more most less'.split())
def main():
    b = book()
    for path in sys.argv[1:]:
        md = open(path, encoding='utf-8').read()
        flagged = []
        for n, line in enumerate(md.split('\n'), 1):
            if '[+]' in line:           # marked additions are reviewed separately
                continue
            l = line.replace('**', '')
            for span in re.findall(r'\*([^*]+)\*', l):
                for piece in re.split(r'/|;|…|\.\.\.|\(|\)|→|=|:', span):
                    words = re.findall(r'[A-Za-zĄČĘĖĮŠŲŪŽ' + LT + r']+', piece)
                    if len(words) < 2:
                        continue
                    if sum(w.lower() in ENGLISH for w in words) * 2 >= len(words):
                        continue
                    if squeeze(piece) not in b:
                        flagged.append((n, piece.strip()))
        print(f'== {path}: {len(flagged)} phrase(s) not found contiguously in the book')
        for n, p in flagged:
            print(f'  {n:>4}: {p}')
if __name__ == '__main__':
    main()
