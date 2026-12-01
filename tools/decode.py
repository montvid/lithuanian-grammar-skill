"""Decode Palemonas private-use accented letters from pdftotext output.

usage: decode.py <in.txt> <out_accented.txt> <out_plain.txt>
 - accented: PUA code points replaced with real Unicode (base letter + combining accent)
 - plain:    stress marks (grave/acute/tilde) removed, ordinary Lithuanian letters kept
Both outputs get a marker line at every page break.
"""
import sys, re, unicodedata

G, A, T, DOT = '̀', '́', '̃', '̇'
PUA = {
    0xE000: 'Ą'+A, 0xE001: 'ą'+A, 0xE002: 'Ą'+T, 0xE003: 'ą'+T,
    0xE004: 'Ę'+A, 0xE005: 'ę'+A, 0xE006: 'Ę'+T, 0xE007: 'ę'+T,
    0xE008: 'Ė'+A, 0xE009: 'ė'+A, 0xE00A: 'Ė'+T, 0xE00B: 'ė'+T,
    0xE00C: 'i'+G, 0xE00D: 'i'+A, 0xE00E: 'i'+T,
    0xE00F: 'Į'+A, 0xE010: 'į'+A, 0xE011: 'Į'+T, 0xE012: 'į'+T,
    0xE013: 'J'+T, 0xE014: 'j'+T, 0xE015: 'L'+T, 0xE016: 'l'+T,
    0xE017: 'M'+T, 0xE018: 'm'+T, 0xE019: 'R'+T, 0xE01A: 'r'+T,
    0xE01B: 'Ų'+A, 0xE01C: 'ų'+A, 0xE01D: 'Ų'+T, 0xE01E: 'ų'+T,
    0xE01F: 'Ū'+A, 0xE020: 'ū'+A, 0xE021: 'Ū'+T, 0xE022: 'ū'+T,
    # second private-use block used by the WinAnsi Palemonas subsets
    0xF100: 'A'+G, 0xF101: 'a'+G, 0xF102: 'A'+A, 0xF103: 'a'+A, 0xF106: 'A'+T, 0xF107: 'a'+T,
    0xF124: 'E'+T, 0xF125: 'e'+T,
    0xF12C: 'Ė'+A, 0xF12D: 'ė'+A, 0xF12E: 'Ė'+T, 0xF12F: 'ė'+T,
    0xF146: 'I'+G,
    0xF180: 'O'+G, 0xF181: 'o'+G, 0xF182: 'O'+A, 0xF183: 'o'+A, 0xF186: 'O'+T, 0xF187: 'o'+T,
    0xF1B2: 'Y'+A, 0xF1B3: 'y'+A, 0xF1B6: 'Y'+T, 0xF1B7: 'y'+T,
}

def decode(text):
    out = []
    for ch in text:
        o = ord(ch)
        if o in PUA:
            out.append(PUA[o])
        else:
            out.append(ch)
    return unicodedata.normalize('NFC', ''.join(out))

STRESS = {G, A, T}
BASES = set('aeiouyAEIOUYlmnrLMNRjJ')
KEEP_MARKS = {'̨', '̇', '̄', '̌'}  # ogonek, dot, macron, caron

def strip_stress(text):
    d = unicodedata.normalize('NFD', text)
    out = []
    base = ''
    for ch in d:
        if ch in STRESS:
            if base in BASES:
                continue            # drop the stress mark
            out.append(ch); continue
        if unicodedata.combining(ch):
            out.append(ch); continue
        base = ch
        out.append(ch)
    d = ''.join(out)
    # typographic dot kept on accented i / į / j -> not a real letter difference
    d = re.sub('([iIjJ]̨?)̇', r'\1', d)
    return unicodedata.normalize('NFC', d)

def with_markers(text):
    pages = text.split('\f')
    if pages[-1] == '':
        pages.pop()  # A final form feed ends the last physical page.
    out = []
    for n, p in enumerate(pages, 1):
        out.append('\n=====[ PDF p.%d | knygos p.%d ]=====\n' % (n, n-1))
        out.append(p)
    return ''.join(out)

if __name__ == '__main__':
    src, acc, plain = sys.argv[1:4]
    t = open(src, encoding='utf-8').read()
    a = decode(t)
    open(acc, 'w', encoding='utf-8').write(with_markers(a))
    open(plain, 'w', encoding='utf-8').write(with_markers(strip_stress(a)))
    left = sorted({c for c in a if 0xE000 <= ord(c) <= 0xF8FF})
    print('remaining PUA code points:', len(left), ' '.join('%04X' % ord(c) for c in left))
