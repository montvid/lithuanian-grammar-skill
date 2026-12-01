import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest


NAME = 'lithuanian-grammar'
INSTALLER = Path(__file__).resolve().parents[1] / 'install.sh'


class InstallerTests(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name)
        self.checkout = self.root / 'checkout'
        self.home = self.root / 'home'
        self.home.mkdir()
        self.source = self.checkout / NAME
        self.source.mkdir(parents=True)
        self.skill = self.source / 'SKILL.md'
        self.skill.write_text(f'---\nname: {NAME}\n---\nOriginal text\n')
        shutil.copy2(INSTALLER, self.checkout / 'install.sh')
        self.targets = [
            self.home / '.claude/skills' / NAME,
            self.home / '.pi/agent/skills' / NAME,
            self.home / '.agents/skills' / NAME,
        ]

    def run_installer(self, *args, checkout=None, check=True):
        return subprocess.run(
            [str((checkout or self.checkout) / 'install.sh'), *args],
            env={**os.environ, 'HOME': str(self.home)},
            capture_output=True, text=True, check=check,
        )

    def test_foreign_directory_and_symlink_survive_all_modes(self):
        directory, link = self.targets[:2]
        directory.mkdir(parents=True)
        shutil.copy2(self.skill, directory / 'SKILL.md')
        (directory / 'notes').write_text('private')
        link.parent.mkdir(parents=True)
        link.symlink_to(self.root / 'other-checkout' / NAME)
        for mode in ('--copy', '--link', '--uninstall'):
            self.run_installer(mode)
            self.assertFalse(directory.is_symlink())
            self.assertEqual((directory / 'notes').read_text(), 'private')
            self.assertEqual(link.readlink(), self.root / 'other-checkout' / NAME)

    def test_unmarked_legacy_copy_and_unrelated_regular_file_survive(self):
        directory, file = self.targets[:2]
        directory.parent.mkdir(parents=True)
        shutil.copytree(self.source, directory)
        file.parent.mkdir(parents=True)
        file.write_text('keep')
        self.run_installer('--uninstall')
        self.assertEqual((directory / 'SKILL.md').read_bytes(), self.skill.read_bytes())
        self.assertEqual(file.read_text(), 'keep')

    def test_modified_owned_copies_survive_every_mode(self):
        self.run_installer('--copy')
        edited, extended = self.targets[:2]
        (edited / 'SKILL.md').write_text('my changes')
        (extended / 'new file').write_text('private')
        self.skill.write_text('upstream change')
        for mode in ('--copy', '--link', '--uninstall'):
            self.run_installer(mode)
            self.assertFalse(edited.is_symlink())
            self.assertFalse(extended.is_symlink())
            self.assertEqual((edited / 'SKILL.md').read_text(), 'my changes')
            self.assertEqual((extended / 'new file').read_text(), 'private')

    def test_deletion_and_symlink_substitution_are_edits(self):
        (self.source / 'notes').write_text('before')
        self.run_installer('--copy')
        for target in self.targets:
            (target / 'notes').unlink()
        outside = self.root / 'unrelated'
        outside.write_text('before')
        (self.targets[1] / 'notes').symlink_to(outside)
        self.run_installer('--uninstall')
        self.assertTrue(self.targets[0].is_dir())
        self.assertFalse((self.targets[0] / 'notes').exists())
        self.assertEqual((self.targets[1] / 'notes').readlink(), outside)
        self.assertEqual(outside.read_text(), 'before')

    def test_modes_upgrades_and_repeats(self):
        self.run_installer()
        self.run_installer('--link')
        for target in self.targets:
            self.assertEqual(target.resolve(strict=True), self.source)
        self.run_installer('--copy')
        self.skill.write_text('version 2')
        self.run_installer('--copy')
        self.run_installer('--copy')
        for target in self.targets:
            self.assertFalse(target.is_symlink())
            self.assertEqual((target / 'SKILL.md').read_text(), 'version 2')
        self.run_installer('--link')
        for target in self.targets:
            self.assertEqual(target.resolve(strict=True), self.source)
        self.run_installer('--uninstall')
        self.run_installer('--uninstall')
        self.assertTrue(all(not os.path.lexists(target) for target in self.targets))

    def test_target_codex_only_manages_its_user_skill(self):
        claude, pi, codex = self.targets
        self.run_installer('--target', 'codex')
        self.assertTrue(codex.is_symlink())
        self.assertEqual(codex.resolve(strict=True), self.source)
        self.assertFalse(claude.parent.exists())
        self.assertFalse(pi.parent.exists())

        self.run_installer()  # All three now have managed links.
        self.run_installer('--copy', '--target', 'codex')
        self.assertFalse(codex.is_symlink())
        self.assertEqual((codex / 'SKILL.md').read_bytes(), self.skill.read_bytes())
        for target in (claude, pi):
            self.assertTrue(target.is_symlink())
        self.run_installer('--target', 'codex', '--uninstall')
        self.assertFalse(os.path.lexists(codex))
        for target in (claude, pi):
            self.assertEqual(target.readlink(), self.source)

    def test_target_codex_preserves_an_unrelated_user_skill(self):
        codex = self.targets[2]
        codex.mkdir(parents=True)
        marker = codex / 'SKILL.md'
        marker.write_text('an independently installed skill')
        for mode in ('--link', '--copy', '--uninstall'):
            self.run_installer('--target', 'codex', mode)
            self.assertEqual(marker.read_text(), 'an independently installed skill')
            self.assertTrue(all(not target.parent.exists() for target in self.targets[:2]))

    def test_other_checkout_cannot_claim_owned_copy_or_link(self):
        self.run_installer('--copy')
        self.targets[1].rename(self.root / 'unused-copy')
        self.targets[1].symlink_to(self.source)
        other = self.root / 'another checkout'
        shutil.copytree(self.checkout, other)
        self.run_installer('--uninstall', checkout=other)
        self.assertTrue(self.targets[0].is_dir())
        self.assertEqual(self.targets[1].readlink(), self.source)

    def test_failed_conversion_keeps_existing_installs(self):
        self.run_installer('--link')
        # A skill source containing a FIFO cannot be safely copied.
        os.mkfifo(self.source / 'pipe')
        result = self.run_installer('--copy', check=False)
        self.assertNotEqual(result.returncode, 0)
        for target in self.targets:
            self.assertTrue(target.is_symlink())
            self.assertEqual(target.resolve(strict=True), self.source)

    def test_preflight_invalid_second_target_before_first_install(self):
        (self.home / '.pi').write_text('keep')
        result = self.run_installer('--copy', check=False)
        self.assertNotEqual(result.returncode, 0)
        self.assertFalse(os.path.lexists(self.targets[0]))
        self.assertEqual((self.home / '.pi').read_text(), 'keep')

    def test_foreign_link_with_parent_traversal_is_preserved(self):
        target = self.targets[0]
        target.parent.mkdir(parents=True)
        remote = self.root / 'foreign' / 'nested'
        remote.mkdir(parents=True)
        (self.checkout / 'alias').symlink_to(remote, target_is_directory=True)
        spelling = str(self.checkout / 'alias') + '/../' + NAME
        target.symlink_to(spelling)
        self.run_installer('--uninstall')
        self.assertTrue(target.is_symlink())
        self.assertEqual(os.readlink(target), spelling)

    def test_direct_relative_link_and_partial_conflict(self):
        owned, foreign = self.targets[:2]
        for target in self.targets:
            target.parent.mkdir(parents=True)
        owned.symlink_to(os.path.relpath(self.source, owned.parent))
        foreign.write_text('leave me alone')
        self.run_installer('--copy')
        self.assertFalse(owned.is_symlink())
        self.assertEqual((owned / 'SKILL.md').read_bytes(), self.skill.read_bytes())
        self.assertEqual(foreign.read_text(), 'leave me alone')

    def test_clean_read_only_directories_can_be_managed(self):
        nested = self.source / 'references'
        nested.mkdir()
        (nested / 'chapter').write_text('text')
        nested.chmod(0o555)
        self.source.chmod(0o555)
        try:
            self.run_installer('--copy')
            for target in self.targets:
                self.assertEqual(target.stat().st_mode & 0o777, 0o555)
                self.assertEqual((target / 'references').stat().st_mode & 0o777, 0o555)
            self.run_installer('--uninstall')
            self.assertTrue(all(not os.path.lexists(target) for target in self.targets))
        finally:
            self.source.chmod(0o755)
            nested.chmod(0o755)

    def test_receipt_is_bound_to_original_directory(self):
        self.run_installer('--copy')
        target = self.targets[0]
        moved = self.root / 'moved'
        target.rename(moved)
        shutil.copytree(moved, target)
        self.run_installer('--uninstall')
        self.assertTrue(target.is_dir())
        self.assertFalse(os.path.lexists(self.targets[1]))

    def test_concurrent_runs_preserve_complete_installs(self):
        from concurrent.futures import ThreadPoolExecutor
        self.run_installer('--copy')
        with ThreadPoolExecutor(max_workers=4) as workers:
            list(workers.map(self.run_installer, ('--copy', '--link', '--uninstall', '--copy')))
        self.run_installer('--copy')
        for target in self.targets:
            self.assertFalse(target.is_symlink())
            self.assertEqual((target / 'SKILL.md').read_bytes(), self.skill.read_bytes())
            self.assertEqual(list(target.parent.glob('.lt-skill-*')), [])
