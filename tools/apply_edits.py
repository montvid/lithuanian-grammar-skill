"""Apply a list of exact, line-by-line edits: all of them or none.

usage: apply_edits.py [--dry-run] <edits.txt>

An edit list looks like this:

  # a comment
  @@ lithuanian-grammar/references/nouns.md
  L57 | the old text => the new text
  L60 | DELETE =>

Line numbers refer to the file as it is before any edit. The old text must
stand exactly once on its line. \\n in the new text starts a new line. Several
edits of one line are applied in order.
"""
import argparse
from pathlib import Path
import re
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from book_source import ROOT
from book_text import reference_text


EDIT = re.compile(r'L(\d+) \| (.*?) => ?(.*)')


def read_edits(path):
    """Return {file: [(line in the list, line number, old text, new text), ...]}."""
    edits, current = {}, None
    for n, line in enumerate(reference_text(path).split('\n'), 1):
        if not line.strip() or line.startswith('#'):
            continue
        if line.startswith('@@ '):
            target = (ROOT / line[3:].strip()).resolve()
            if not target.is_relative_to(ROOT):
                raise ValueError(f'{path}:{n}: outside the repository: {line[3:].strip()}')
            current = edits.setdefault(target, [])
            continue
        match = EDIT.fullmatch(line)
        if match is None or current is None:
            raise ValueError(f'{path}:{n}: not an edit: {line[:80]}')
        current.append((n, int(match[1]), match[2], match[3]))
    return edits


def edited(text, edits):
    """Return the new text and a list of (line in the list, problem)."""
    lines, problems = text.split('\n'), []
    for n, number, old, new in edits:
        if not 1 <= number <= len(lines) or lines[number-1] is None:
            problems.append((n, f'there is no line {number}'))
        elif old == 'DELETE':
            lines[number-1] = None
        elif lines[number-1].count(old) != 1:
            problems.append((n, f'found {lines[number-1].count(old)} times on line {number}: {old[:80]}'))
        else:
            lines[number-1] = lines[number-1].replace(old, new.replace('\\n', '\n'))
    return '\n'.join(line for line in lines if line is not None), problems


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument('edits', type=Path)
    parser.add_argument('--dry-run', action='store_true', help='check the list without writing')
    args = parser.parse_args()
    results, failed = {}, False
    edits = read_edits(args.edits)
    for path, changes in edits.items():
        results[path], problems = edited(reference_text(path), changes)
        for n, problem in problems:
            print(f'{args.edits}:{n}: {problem}', file=sys.stderr)
            failed = True
    if failed:
        sys.exit('nothing was written')
    if not args.dry_run:
        for path, text in results.items():
            path.write_text(text, encoding='utf-8')
    print(f'{sum(map(len, edits.values()))} edits ' + ('checked' if args.dry_run else 'applied') + f'; files: {len(edits)}')


if __name__ == '__main__':
    try:
        main()
    except (OSError, ValueError) as error:
        sys.exit(f'{Path(__file__).name}: {error}')
