"""Validate a list of line edits, stage every file, then replace with rollback.

usage: apply_edits.py [--dry-run] <edits.txt>

An edit list looks like this:

  # a comment
  @@ lithuanian-grammar/references/nouns.md
  L57 | the old text => the new text
  L60 | DELETE | the entire original line

Line numbers refer to the file as it is before any edit. The old text must
stand exactly once on its line. \\n in the new text starts a new line. Several
edits of one line are applied in order. A deletion must match the full line,
including indentation. Each file replacement is atomic. If one fails, earlier
replacements are rolled back. This cannot protect against a process being killed.
"""
import argparse
import os
from pathlib import Path
import re
import shutil
import stat
import sys
import tempfile

sys.path.insert(0, str(Path(__file__).resolve().parent))
from book_source import ROOT
from book_text import reference_text


EDIT = re.compile(r'L(\d+) \| (.*?) => ?(.*)')
DELETE = re.compile(r'L(\d+) \| DELETE \| (.*)')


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
        deletion = DELETE.fullmatch(line)
        match = deletion or EDIT.fullmatch(line)
        if match is None or current is None:
            raise ValueError(f'{path}:{n}: not an edit: {line[:80]}')
        if not deletion and match[2] == 'DELETE':
            raise ValueError(f'{path}:{n}: use L{match[1]} | DELETE | the entire original line')
        current.append((n, int(match[1]), match[2], None if deletion else match[3]))
    return edits


def edited(text, edits):
    """Return the new text and a list of (line in the list, problem)."""
    lines, problems = text.splitlines(keepends=True), []
    for n, number, old, new in edits:
        if not 1 <= number <= len(lines) or lines[number-1] is None:
            problems.append((n, f'there is no line {number}'))
            continue
        line = lines[number-1]
        body = line.rstrip('\r\n')
        if new is None:
            if body != old:
                problems.append((n, f'line {number} does not match the requested deletion'))
            else:
                lines[number-1] = None
        elif body.count(old) != 1:
            problems.append((n, f'found {body.count(old)} times on line {number}: {old[:80]}'))
        else:
            ending = line[len(body):]
            lines[number-1] = body.replace(old, new.replace('\\n', ending or '\n')) + ending
    return ''.join(line for line in lines if line is not None), problems


def publish(changes):
    """Keep the original inode beside each target until the whole batch succeeds."""
    stages, installed = {}, []
    try:
        for path, (before, after) in changes.items():
            if before == after:
                continue
            if not os.access(path, os.W_OK):
                raise PermissionError(f'cannot write {path}')
            folder = Path(tempfile.mkdtemp(prefix='.apply-edits-', dir=path.parent))
            stages[path] = folder
            os.link(path, folder / 'original')
            with (folder / 'new').open('wb') as output:
                output.write(after)
                output.flush()
                os.fchmod(output.fileno(), stat.S_IMODE(path.stat().st_mode))
                os.fsync(output.fileno())

        for path, folder in stages.items():
            if not path.samefile(folder / 'original') or path.read_bytes() != changes[path][0]:
                raise ValueError(f'{path} changed while preparing edits')
            os.replace(folder / 'new', path)
            installed.append(path)
    except BaseException:
        for path in reversed(installed):
            backup = stages[path] / 'original'
            try:
                if path.read_bytes() != changes[path][1]:
                    raise OSError('file changed after replacement')
                os.replace(backup, path)
            except OSError as error:
                del stages[path]  # Leave the backup for manual recovery.
                print(f'Could not restore {path}: {error}. Original saved at {backup}', file=sys.stderr)
        raise
    finally:
        for folder in stages.values():
            try:
                shutil.rmtree(folder)
            except OSError as error:
                print(f'Could not remove {folder}: {error}', file=sys.stderr)


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument('edits', type=Path)
    parser.add_argument('--dry-run', action='store_true', help='check the list without writing')
    args = parser.parse_args()
    results, failed = {}, False
    edits = read_edits(args.edits)
    for path, changes in edits.items():
        before = path.read_bytes()
        try:
            text = before.decode('utf-8')
        except UnicodeDecodeError as error:
            raise ValueError(f'{path}: invalid UTF-8 at byte {error.start}') from None
        after, problems = edited(text, changes)
        results[path] = before, after.encode('utf-8')
        for n, problem in problems:
            print(f'{args.edits}:{n}: {problem}', file=sys.stderr)
            failed = True
    if failed:
        sys.exit('nothing was written')
    if not args.dry_run:
        publish(results)
    print(f'{sum(map(len, edits.values()))} edits ' + ('checked' if args.dry_run else 'applied') + f'; files: {len(edits)}')


if __name__ == '__main__':
    try:
        main()
    except (OSError, ValueError) as error:
        sys.exit(f'{Path(__file__).name}: {error}')
