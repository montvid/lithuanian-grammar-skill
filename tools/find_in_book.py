"""Find a phrase in the book even when the book prints it letter-spaced or broken across lines.

usage: find_in_book.py "<phrase>" [first_line last_line]
Prints up to 6 places (line numbers of plain.txt with a little context). Matching ignores
spaces, punctuation and case, so "Draugas rašo" finds "D r a u g a s rašo".
"""
import re, sys, unicodedata
import os
BOOK = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'build', 'book', 'plain.txt')
LT = 'ąčęėįšųūž'
def sq(t): return re.sub(r'[^a-z' + LT + r']', '', unicodedata.normalize('NFC', t).lower())
def main():
    phrase = sq(sys.argv[1])
    lo = int(sys.argv[2]) if len(sys.argv) > 2 else 1
    hi = int(sys.argv[3]) if len(sys.argv) > 3 else 10**9
    lines = open(BOOK, encoding='utf-8').read().split('\n')
    buf, starts = [], []
    pos = 0
    for i, l in enumerate(lines, 1):
        if i < lo or i > hi or l.startswith('=====['):
            continue
        s = sq(l.replace('­', ''))
        starts.append((pos, i)); buf.append(s); pos += len(s)
    text = ''.join(buf)
    if not phrase:
        print('empty phrase'); return
    hits, at = [], text.find(phrase)
    while at != -1 and len(hits) < 6:
        ln = max(i for p, i in starts if p <= at)
        if ln not in hits: hits.append(ln)
        at = text.find(phrase, at + 1)
    if not hits:
        print('NOT FOUND:', sys.argv[1]); return
    for ln in hits:
        print(f'--- line {ln}')
        for j in range(max(1, ln - 1), min(len(lines), ln + 2) + 1):
            print(f'{j}: {lines[j-1][:260]}')
if __name__ == '__main__':
    main()
