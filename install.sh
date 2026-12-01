#!/usr/bin/env bash
# Install the lithuanian-grammar skill for Claude Code, pi, and Codex.
# Usage: ./install.sh [--link|--copy|--uninstall] [--target {claude,pi,codex}] [--previous-checkout DIR]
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
    'codex': '.codex/skills',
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
parser.add_argument('--previous-checkout', type=Path, metavar='DIR',
                    help='also manage this skill from the former location of a moved checkout')
args = parser.parse_args(arguments)
mode = args.mode
agents = (args.target,) if args.target else skill_dirs
name = 'lithuanian-grammar'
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


def record(directory, target, checksum, owning_source):
    info = directory.stat()
    return json.dumps({'version': 1, 'source': str(owning_source), 'target': str(target),
                       'device': info.st_dev, 'inode': info.st_ino, 'sha256': checksum}) + '\n'


def inspect(path, target):
    """Only a direct link to this checkout or its unchanged recorded copy is ours."""
    try:
        entry = path.lstat()
    except FileNotFoundError:
        return 'absent', None, None
    if stat.S_ISLNK(entry.st_mode):
        link = Path(os.readlink(path))
        destination = target.parent / link
        if destination.name == name:
            linked_source = destination.parent.resolve() / name
            if linked_source in owning_sources:
                return 'link', None, linked_source
        return 'protected', None, None
    marker = path / receipt
    if stat.S_ISDIR(entry.st_mode):
        try:
            if stat.S_ISREG(marker.lstat().st_mode):
                checksum = digest(path, installed=True)
                stored = marker.read_bytes()
                for owner in owning_sources:
                    if stored == record(path, target, checksum, owner).encode('ascii'):
                        return 'copy', checksum, owner
        except (OSError, ValueError):
            pass
    return 'protected', None, None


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


def prepare_copy(data, replacement, target, checksum):
    # A legacy copy already has a receipt bound to its old location.
    def omit_root_receipt(directory, names):
        return (receipt,) if Path(directory) == data else ()

    shutil.copytree(data, replacement, symlinks=True, ignore=omit_root_receipt)
    if digest(replacement) != checksum:
        raise ValueError(f'source changed during copy: {data}')
    original_mode = replacement.stat().st_mode
    replacement.chmod(original_mode | stat.S_IWUSR)
    marker = record(replacement, target, checksum, source)
    (replacement / receipt).write_text(marker, encoding='ascii')
    replacement.chmod(original_mode)


def codex_state_for_pi_upgrade(shared, shared_state, private):
    # A pi-only operation preserves the installed Codex version and mode.
    kind, checksum, _ = shared_state
    if kind == 'protected':
        raise ValueError(f'cannot migrate modified or unowned {shared}. Move it outside the skills directory '
                         'and rerun, or use --previous-checkout DIR if the checkout moved.')
    existing_kind, existing_checksum, _ = inspect(private, private)
    if existing_kind != 'absent' and (existing_kind, existing_checksum) != (kind, checksum):
        raise ValueError(f'cannot migrate {shared} into conflicting {private}. '
                         f'Move either {shared} or {private} outside the skills directories, then rerun.')
    return kind, checksum, source


def install():
    if mode != 'uninstall' and not (source / 'SKILL.md').is_file():
        raise ValueError(f'skill not found at {source}')
    source_hash = None
    if mode == 'copy':
        if os.path.lexists(source / receipt):
            raise ValueError(f'source contains reserved installer receipt: {source / receipt}')
        source_hash = digest(source)

    absent = ('absent', None, None)
    requested = absent if mode == 'uninstall' else (mode, source_hash, source)
    plans = {(home / skill_dirs[agent]).resolve() / name: (requested, source) for agent in agents}
    private = Path(os.path.realpath(home / skill_dirs['codex'])) / name
    shared_root = home / '.agents/skills'
    manages_pi_or_codex = 'codex' in agents or 'pi' in agents
    shared = (shared_root.resolve() if manages_pi_or_codex else Path(os.path.realpath(shared_root))) / name
    other_roots = {Path(os.path.realpath(home / skill_dirs[agent])) for agent in ('claude', 'pi')}
    if private in plans and (private == shared or private.parent in other_roots):
        raise ValueError(f'Codex shares {private.parent} with another agent. '
                         'Set CODEX_HOME to a distinct directory and rerun.')

    retiring = None
    successor = None
    shared_before = None
    if manages_pi_or_codex and shared.parent not in other_roots and os.path.lexists(shared):
        if (shared in private.parents or private in shared.parents or private == shared
                or source in private.parents or private == source or private.parent in other_roots):
            raise ValueError(f'cannot migrate {shared} into overlapping {private}. '
                             'Set CODEX_HOME to a private directory and rerun.')
        retiring = shared
        shared_before = inspect(shared, shared)
        if 'codex' in agents:
            successor = None if mode == 'uninstall' else requested
        else:
            successor = codex_state_for_pi_upgrade(shared, shared_before, private)
            plans[private] = successor, shared
        plans[shared] = absent, None

    stages = {}
    changed = []
    skipped = set()
    complete = False
    try:
        # Prepare all selected destinations before changing any active installation.
        for target, (desired, data) in plans.items():
            if target == retiring and successor is not None and private in skipped:
                print(f'kept: {target} because {private} was skipped', file=sys.stderr)
                continue
            if target == source or source in target.parents or target in source.parents:
                raise ValueError(f'install destination overlaps the source: {target}')
            before = inspect(target, target)
            if target == retiring and before != shared_before:
                raise ValueError(f'shared installation changed during migration: {target}')
            if before[0] == 'protected':
                print(f'skipped: {target} is unowned or has local changes. Move it outside the skills directory and rerun, '
                      'or use --previous-checkout DIR if this checkout moved.', file=sys.stderr)
                skipped.add(target)
                continue
            if before == desired:
                continue
            target.parent.mkdir(parents=True, exist_ok=True)
            stage = Path(tempfile.mkdtemp(prefix='.lt-skill-', dir=target.parent))
            stages[target] = stage, before, desired
            replacement = stage / 'new'
            if desired[0] == 'link':
                replacement.symlink_to(source)
            elif desired[0] == 'copy':
                prepare_copy(data, replacement, target, desired[1])

        for target, (stage, before, desired) in stages.items():
            if target == retiring and successor is not None and inspect(private, private) != successor:
                raise ValueError(f'Codex destination changed before migration: {private}')
            if inspect(target, target) != before:
                raise ValueError(f'destination changed during install: {target}')
            changed.append((target, stage, desired))
            if before[0] != 'absent':
                move(target, stage / 'old')
                if inspect(stage / 'old', target) != before:
                    raise ValueError(f'destination changed during install: {target}')
            if desired != absent:
                if os.path.lexists(target):
                    raise FileExistsError(f'destination appeared during install: {target}')
                move(stage / 'new', target)
        complete = True
    finally:
        errors = []
        if not complete:
            for target, stage, desired in reversed(changed):
                try:
                    if desired != absent and not os.path.lexists(stage / 'new'):
                        if inspect(target, target) != desired:
                            raise OSError(f'cannot roll back modified {target}')
                        move(target, stage / 'new')
                    if os.path.lexists(stage / 'old'):
                        if os.path.lexists(target):
                            raise OSError(f'cannot restore occupied {target}')
                        move(stage / 'old', target)
                except (OSError, RuntimeError, ValueError) as error:
                    errors.append(f'rollback: {error}')
        for stage, _, _ in stages.values():
            if not complete and os.path.lexists(stage / 'old'):
                errors.append(f'previous installation retained in {stage}')
                continue
            try:
                # Discarded copies may retain read-only source directory permissions.
                for directory, _, _ in os.walk(stage, followlinks=False):
                    os.chmod(directory, os.stat(directory).st_mode | stat.S_IRWXU)
                shutil.rmtree(stage)
            except OSError as error:
                errors.append(f'cannot clean up {stage}: {error}')
        if errors:
            details = '\n'.join(errors)
            if complete:
                raise OSError(details)
            # The initiating exception still propagates after this finally block.
            print(details, file=sys.stderr)
    for target, (_, _, desired) in stages.items():
        verb = {'link': 'linked', 'copy': 'copied', 'absent': 'removed'}[desired[0]]
        print(f'{verb}: {target}')
    return 1 if skipped else 0


try:
    home = Path(os.environ.get('HOME', ''))
    if not home.is_absolute() or not home.is_dir():
        raise ValueError(f'HOME must identify an existing absolute directory: {home}')
    home = home.resolve(strict=True)
    if os.environ.get('CODEX_HOME'):
        skill_dirs['codex'] = Path(os.environ['CODEX_HOME']).absolute() / 'skills'
    source = Path(script).resolve().parent / name
    owning_sources = [source]
    if args.previous_checkout is not None:
        previous_source = args.previous_checkout.resolve() / name
        if previous_source != source:
            if os.path.lexists(previous_source):
                raise ValueError(f'previous checkout still contains the skill: {previous_source}')
            owning_sources.append(previous_source)
    # Concurrent runs (including from other checkouts) share this per-user lock.
    lock = os.open(home, os.O_RDONLY)
    try:
        fcntl.flock(lock, fcntl.LOCK_EX)
        sys.exit(install())
    finally:
        os.close(lock)
except (OSError, RuntimeError, ValueError) as error:
    sys.exit(f'install: {error}')
PY
