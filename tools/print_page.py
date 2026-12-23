"""Print the text of book pages.

usage: print_page.py [--layout] <page> [<last page>]

Page numbers are the printed ones. The default text keeps the word boundaries
of letter-spaced emphasis. --layout keeps columns in place, which can be
clearer for a table. Only the page image shows which cell a word belongs to.
"""
import argparse
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from book_source import book_file
from book_text import pages


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument('page', type=int)
    parser.add_argument('last_page', type=int, nargs='?')
    parser.add_argument('--layout', action='store_true', help='keep columns in place')
    args = parser.parse_args()
    last = args.page if args.last_page is None else args.last_page
    if last < args.page:
        parser.error('the last page comes before the first')
    found = False
    for number, _, text in pages(book_file('plain_layout.txt' if args.layout else 'plain_raw.txt')):
        if number is not None and args.page <= number <= last:
            print(f'===== book p. {number} =====')
            print(text.strip('\n'))
            found = True
    if not found:
        sys.exit(f'{Path(__file__).name}: the book has no page {args.page}')


if __name__ == '__main__':
    try:
        main()
    except (OSError, ValueError) as error:
        sys.exit(f'{Path(__file__).name}: {error}')
