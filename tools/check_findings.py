"""Check that review findings quote the skill and the book correctly.

usage: check_findings.py <findings.md> [<findings.md> ...]

A findings file has the name of the file it reviews (nouns.md, SKILL.md) and
the format given in tools/fidelity-brief.md. For each finding the SKILL text
must stand on the stated line, and each quotation under BOOK on the page named
before it. Quotations shorter than 12 letters are not checked. A match shows
that the quotation is genuine, not that the finding is right.
"""
import argparse
from pathlib import Path
import re
import sys
import unicodedata

sys.path.insert(0, str(Path(__file__).resolve().parent))
from book_source import ROOT, book_file
from book_text import pages, reference_text


SKILL = ROOT / 'lithuanian-grammar'
FIELD = r'^{}(.*?)(?=^(?:SKILL|BOOK|WHY|FIX|CHECKED)\b|\Z)'
# An ellipsis or an editor's note in brackets, a table border, or a slash between two examples.
BREAK = re.compile(r'…|\.\.\.|\[[^\]]*\]|\s[|/]\s')
PAGE_OR_QUOTATION = re.compile(r'\bp\.\s*(\d+)|["„“]([^"“”]{8,}?)["“”](?!\w)')


def letters(text):
    text = re.sub(r'(?:-|\u00ad)\s*\n', '', unicodedata.normalize('NFC', text).lower())
    return ''.join(re.findall(r'[^\W_]+', text))


def field(name, finding):
    match = re.search(FIELD.format(name), finding, re.M | re.S)
    return match[1] if match else ''


def missing(quotation, matches):
    """Return the parts of a quotation that fail the location check."""
    for part in BREAK.split(quotation):
        needle = letters(part)
        if len(needle) >= 12 and not matches(needle):
            yield part.strip()[:60]


def on_page(needle, page, book):
    text = book.get(page, '')
    if not text:
        return False
    # Each side of a page break is shorter than the quotation, so a match
    # across a break must include characters from the cited page.
    edge = len(needle) - 1
    return (needle in text
            or needle in book.get(page - 1, '')[-edge:] + text[:edge]
            or needle in text[-edge:] + book.get(page + 1, '')[:edge])


def problems(finding, lines, book):
    header = finding.splitlines()[0].split('·')[0]
    ranges = []
    for first, last in re.findall(r'(\d+)(?:\s*[–-]\s*(\d+))?', header):
        start, stop = int(first), int(last or first)
        if 1 <= start <= stop <= len(lines):
            ranges.append(letters('\n'.join(lines[start-1:stop])))
    for part in missing(field('SKILL:', finding), lambda s: any(s in text for text in ranges)):
        yield f'not on that line: {part}'
    page = None
    for match in PAGE_OR_QUOTATION.finditer(field('BOOK', finding)):
        if match[1]:
            page = int(match[1])
        elif page is not None:
            for part in missing(match[2], lambda s: on_page(s, page, book)):
                yield f'not on p. {page}: {part}'


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument('findings', nargs='+', type=Path)
    args = parser.parse_args()
    book = {number: letters(text) for number, _, text in pages(book_file('plain_raw.txt'))}
    for path in args.findings:
        reviewed = SKILL / path.name if path.name == 'SKILL.md' else SKILL / 'references' / path.name
        lines = reference_text(reviewed).splitlines()
        findings = re.split(r'^### ', reference_text(path), flags=re.M)[1:]
        wrong = [(finding.splitlines()[0], found) for finding in findings
                 if (found := list(problems(finding, lines, book)))]
        print(f'{path.name}: {len(findings)} findings, {len(findings) - len(wrong)} with matching quotations')
        for header, found in wrong:
            print(f'  {header}')
            for problem in found:
                print(f'    {problem}')


if __name__ == '__main__':
    try:
        main()
    except (OSError, ValueError) as error:
        sys.exit(f'{Path(__file__).name}: {error}')
