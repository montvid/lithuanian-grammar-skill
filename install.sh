#!/usr/bin/env bash
# Install the lithuanian-grammar skill for Claude Code, pi, and Codex.
# Usage: ./install.sh [--link|--copy|--uninstall] [--target {claude,pi,codex}]
set -euo pipefail

exec python3 -I - "${BASH_SOURCE[0]}" "$@" <<'PY'
import argparse
import fcntl
import hashlib
import json
import os
from pathlib import Path
import shutil
import stat
import sys
import tempfile

script, *arguments = sys.argv[1:]
skill_dirs = {
    'claude': '.claude/skills',
    'pi': '.pi/agent/skills',
    'codex': '.agents/skills',
}
parser = argparse.ArgumentParser(prog=Path(script).name, allow_abbrev=False)
actions = parser.add_mutually_exclusive_group()
actions.add_argument('--link', dest='mode', action='store_const', const='link',
                     help='link the skill to this checkout (default)')
actions.add_argument('--copy', dest='mode', action='store_const', const='copy',
                     help='install an independent copy')
actions.add_argument('--uninstall', dest='mode', action='store_const', const='uninstall',
                     help='remove a managed installation')
parser.set_defaults(mode='link')
parser.add_argument('--target', choices=skill_dirs, help='manage one agent (default: all three)')
args = parser.parse_args(arguments)
mode = args.mode
destinations = (skill_dirs[args.target],) if args.target else skill_dirs.values()
name = 'lithuanian-grammar'
source = Path(script).resolve().parent / name
home = Path(os.environ['HOME'])
if not home.is_absolute():
    sys.exit('install: HOME must be an absolute path')
home = home.resolve(strict=True)
receipt = '.lt-skill-install.json'


def digest(tree, *, installed=False):
    """Include names, entry types, permissions, link targets, and file contents."""
    result = hashlib.sha256()

    def visit(path):
        permissions = path.lstat().st_mode
        extra = ''
        if stat.S_ISLNK(permissions):
            extra = os.readlink(path)
        elif stat.S_ISREG(permissions):
            file_hash = hashlib.sha256()
            with path.open('rb') as stream:
                for block in iter(lambda: stream.read(65536), b''):
                    file_hash.update(block)
            extra = file_hash.hexdigest()
        elif not stat.S_ISDIR(permissions):
            raise ValueError(f'unsupported entry: {path}')
        entry = [str(path.relative_to(tree)), permissions, extra]
        result.update(json.dumps(entry).encode('ascii') + b'\n')
        if stat.S_ISDIR(permissions):
            for child in sorted(path.iterdir()):
                if not (installed and child == tree / receipt):
                    visit(child)

    visit(tree)
    return result.hexdigest()


def record(directory, target, checksum):
    info = directory.stat()
    return json.dumps({'version': 1, 'source': str(source), 'target': str(target),
                       'device': info.st_dev, 'inode': info.st_ino, 'sha256': checksum}) + '\n'


def inspect(path, target):
    """Only a direct link to this checkout or its unchanged recorded copy is ours."""
    try:
        entry = path.lstat()
    except FileNotFoundError:
        return 'absent', None
    if stat.S_ISLNK(entry.st_mode):
        link = Path(os.readlink(path))
        destination = target.parent / link
        ours = destination.name == source.name and destination.parent.resolve() == source.parent
        return ('link' if ours else 'protected'), None
    marker = path / receipt
    if stat.S_ISDIR(entry.st_mode):
        try:
            if stat.S_ISREG(marker.lstat().st_mode):
                checksum = digest(path, installed=True)
                if marker.read_bytes() == record(path, target, checksum).encode('ascii'):
                    return 'copy', checksum
        except (OSError, ValueError):
            pass
    return 'protected', None


def move(old, new):
    # Moving a directory between parents updates its “..” entry on some filesystems.
    permissions = old.lstat().st_mode
    if not stat.S_ISDIR(permissions) or permissions & stat.S_IWUSR:
        old.rename(new)
        return
    old.chmod(permissions | stat.S_IWUSR)
    try:
        old.rename(new)
    except BaseException:
        old.chmod(permissions)
        raise
    new.chmod(permissions)


def install():
    if mode != 'uninstall' and not (source / 'SKILL.md').is_file():
        raise ValueError(f'skill not found at {source}')
    source_hash = None
    if mode == 'copy':
        if os.path.lexists(source / receipt):
            raise ValueError(f'source contains reserved installer receipt: {source / receipt}')
        source_hash = digest(source)

    stages = {}
    changed = []
    complete = False
    try:
        # Prepare all selected destinations before changing any active installation.
        for directory in destinations:
            target = (home / directory).resolve() / name
            if target == source or source in target.parents or target in source.parents:
                raise ValueError(f'install destination overlaps the source: {target}')
            if target in stages:
                continue
            before = inspect(target, target)
            kind, checksum = before
            if kind == 'protected':
                print(f'skipped: {target} is unowned or has local changes', file=sys.stderr)
                continue
            if (mode == 'uninstall' and kind == 'absent') or (mode == 'link' and kind == 'link'):
                continue
            if mode == 'copy' and kind == 'copy' and checksum == source_hash:
                continue
            target.parent.mkdir(parents=True, exist_ok=True)
            stage = Path(tempfile.mkdtemp(prefix='.lt-skill-', dir=target.parent))
            stages[target] = stage, before
            replacement = stage / 'new'
            if mode == 'link':
                replacement.symlink_to(source)
            elif mode == 'copy':
                shutil.copytree(source, replacement, symlinks=True)
                if digest(replacement) != source_hash:
                    raise ValueError(f'source changed during copy: {source}')
                # Bind the receipt to this directory even if somebody copies it elsewhere.
                original_mode = replacement.stat().st_mode
                replacement.chmod(original_mode | stat.S_IWUSR)
                (replacement / receipt).write_text(record(replacement, target, source_hash), encoding='ascii')
                replacement.chmod(original_mode)

        for target, (stage, before) in stages.items():
            if inspect(target, target) != before:
                raise ValueError(f'destination changed during install: {target}')
            if before[0] != 'absent':
                move(target, stage / 'old')
            changed.append((target, stage))
            if before[0] != 'absent' and inspect(stage / 'old', target) != before:
                raise ValueError(f'destination changed during install: {target}')
            if mode != 'uninstall':
                if os.path.lexists(target):
                    raise FileExistsError(f'destination appeared during install: {target}')
                move(stage / 'new', target)
        complete = True
    finally:
        if not complete:
            for target, stage in reversed(changed):
                if mode != 'uninstall' and not os.path.lexists(stage / 'new'):
                    if inspect(target, target) != (mode, source_hash):
                        raise OSError(f'cannot roll back modified {target}; staging directory: {stage}')
                    move(target, stage / 'new')
                if os.path.lexists(stage / 'old'):
                    if os.path.lexists(target):
                        raise OSError(f'cannot restore occupied {target}; previous installation is in {stage}')
                    move(stage / 'old', target)
        for stage, _ in stages.values():
            if not complete and os.path.lexists(stage / 'old'):
                print(f'previous installation retained in {stage}', file=sys.stderr)
                continue
            # Discarded copies may retain read-only source directory permissions.
            for directory, _, _ in os.walk(stage, followlinks=False):
                os.chmod(directory, os.stat(directory).st_mode | stat.S_IRWXU)
            shutil.rmtree(stage)
    for target in stages:
        verb = {'link': 'linked', 'copy': 'copied', 'uninstall': 'removed'}[mode]
        print(f'{verb}: {target}')


try:
    # Concurrent runs (including from other checkouts) share this per-user lock.
    lock = os.open(home, os.O_RDONLY)
    try:
        fcntl.flock(lock, fcntl.LOCK_EX)
        install()
    finally:
        os.close(lock)
except (OSError, ValueError) as error:
    sys.exit(f'install: {error}')
PY
