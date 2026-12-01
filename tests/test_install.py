import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import textwrap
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
            self.home / '.codex/skills' / NAME,
        ]

    def run_installer(self, *args, checkout=None, check=True, env=None):
        return subprocess.run(
            [str((checkout or self.checkout) / 'install.sh'), *args],
            env={'PATH': os.environ['PATH'], 'HOME': str(self.home)} if env is None else env,
            cwd=self.root, capture_output=True, text=True, check=check,
        )

    def seed_shared_install(self, mode):
        """Create the link or version-1 receipt left by the former installer."""
        shared = self.home / '.agents/skills' / NAME
        shared.parent.mkdir(parents=True, exist_ok=True)
        if mode == '--link':
            shared.symlink_to(self.source)
            return
        shutil.copytree(self.source, shared)
        skill = shared / 'SKILL.md'
        entries = [
            ['.', shared.stat().st_mode, ''],
            ['SKILL.md', skill.stat().st_mode, hashlib.sha256(skill.read_bytes()).hexdigest()],
        ]
        checksum = hashlib.sha256()
        for entry in entries:
            checksum.update(json.dumps(entry).encode('ascii') + b'\n')
        info = shared.stat()
        marker = {'version': 1, 'source': str(self.source), 'target': str(shared),
                  'device': info.st_dev, 'inode': info.st_ino, 'sha256': checksum.hexdigest()}
        (shared / '.lt-skill-install.json').write_text(json.dumps(marker) + '\n')

    def assert_skipped(self, *args, checkout=None):
        result = self.run_installer(*args, checkout=checkout, check=False)
        self.assertEqual(result.returncode, 1)
        self.assertIn('skipped:', result.stderr)

    def test_unset_and_invalid_home_report_a_cli_error(self):
        for value in (None, '', 'relative', str(self.root / 'absent')):
            with self.subTest(value=value):
                env = {'PATH': os.environ['PATH']}
                if value is not None:
                    env['HOME'] = value
                result = self.run_installer('--target', 'pi', env=env, check=False)
                self.assertNotEqual(result.returncode, 0)
                self.assertIn('HOME', result.stderr)
                self.assertNotIn('Traceback', result.stderr)

    def test_symlink_loop_in_install_path_reports_a_cli_error(self):
        (self.home / '.pi').symlink_to('.pi')
        result = self.run_installer(check=False)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn(str(self.home / '.pi'), result.stderr)
        self.assertNotIn('Traceback', result.stderr)
        self.assertFalse(os.path.lexists(self.targets[0]))

    def test_foreign_directory_and_symlink_survive_all_modes(self):
        directory, link = self.targets[:2]
        directory.mkdir(parents=True)
        shutil.copy2(self.skill, directory / 'SKILL.md')
        (directory / 'notes').write_text('private')
        link.parent.mkdir(parents=True)
        link.symlink_to(self.root / 'other-checkout' / NAME)
        for mode in ('--copy', '--link', '--uninstall'):
            self.assert_skipped(mode)
            self.assertFalse(directory.is_symlink())
            self.assertEqual((directory / 'notes').read_text(), 'private')
            self.assertEqual(link.readlink(), self.root / 'other-checkout' / NAME)

    def test_unmarked_legacy_copy_and_unrelated_regular_file_survive(self):
        directory, file = self.targets[:2]
        directory.parent.mkdir(parents=True)
        shutil.copytree(self.source, directory)
        file.parent.mkdir(parents=True)
        file.write_text('keep')
        self.assert_skipped('--uninstall')
        self.assertEqual((directory / 'SKILL.md').read_bytes(), self.skill.read_bytes())
        self.assertEqual(file.read_text(), 'keep')

    def test_modified_owned_copies_survive_every_mode(self):
        self.run_installer('--copy')
        edited, extended = self.targets[:2]
        (edited / 'SKILL.md').write_text('my changes')
        (extended / 'new file').write_text('private')
        self.skill.write_text('upstream change')
        for mode in ('--copy', '--link', '--uninstall'):
            self.assert_skipped(mode)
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
        self.assert_skipped('--uninstall')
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

    def test_custom_codex_home_is_private_to_codex(self):
        custom = self.root / 'codex-config'
        self.run_installer('--target', 'codex', env={
            'PATH': os.environ['PATH'], 'HOME': str(self.home), 'CODEX_HOME': str(custom),
        })
        self.assertEqual((custom / 'skills' / NAME).readlink(), self.source)
        self.assertFalse((self.home / '.agents/skills' / NAME).exists())
        self.assertFalse(self.targets[2].exists())

    def test_relative_codex_home_uses_the_working_directory(self):
        self.run_installer('--target', 'codex', env={
            'PATH': os.environ['PATH'], 'HOME': str(self.home), 'CODEX_HOME': 'custom-codex',
        })
        self.assertEqual((self.root / 'custom-codex/skills' / NAME).readlink(), self.source)
        self.assertFalse((self.home / 'custom-codex').exists())

    def test_migrates_existing_shared_link_or_receipted_copy_when_managing_codex(self):
        shared = self.home / '.agents/skills' / NAME
        private = self.targets[2]
        for mode in ('--link', '--copy'):
            with self.subTest(mode=mode):
                self.seed_shared_install(mode)
                self.assertTrue(shared.exists())
                self.run_installer('--target', 'codex', mode)
                self.assertFalse(os.path.lexists(shared))
                self.assertEqual((private / 'SKILL.md').read_bytes(), self.skill.read_bytes())
                self.run_installer('--target', 'codex', '--uninstall')
                self.assertFalse(os.path.lexists(private))

    def test_pi_first_upgrade_migrates_codex_and_preserves_its_copy_snapshot(self):
        shared = self.home / '.agents/skills' / NAME
        for mode, pi_action in (('--copy', '--uninstall'), ('--link', '--copy')):
            with self.subTest(mode=mode):
                self.skill.write_text('installed snapshot')
                self.seed_shared_install(mode)
                self.skill.write_text('new upstream content')
                self.run_installer('--target', 'pi', pi_action)
                self.assertFalse(os.path.lexists(shared))
                private = self.targets[2]
                if mode == '--copy':
                    self.assertFalse(private.is_symlink())
                    self.assertEqual((private / 'SKILL.md').read_text(), 'installed snapshot')
                    self.assertFalse(os.path.lexists(self.targets[1]))
                else:
                    self.assertEqual(private.readlink(), self.source)
                    self.assertEqual((self.targets[1] / 'SKILL.md').read_text(), 'new upstream content')
                self.run_installer('--uninstall')

    def test_pi_first_upgrade_preserves_existing_private_install_and_conflicts(self):
        private = self.targets[2]
        shared = self.home / '.agents/skills' / NAME
        self.run_installer('--target', 'codex')
        shared.parent.mkdir(parents=True)
        shared.symlink_to(self.source)
        original_inode = private.lstat().st_ino
        self.run_installer('--target', 'pi', '--uninstall')
        self.assertFalse(os.path.lexists(shared))
        self.assertEqual(private.lstat().st_ino, original_inode)
        shared.symlink_to(self.source)
        private.unlink()
        private.write_text('independent')
        result = self.run_installer('--target', 'pi', '--copy', check=False)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn(str(private), result.stderr)
        self.assertIn(str(shared), result.stderr)
        self.assertEqual(private.read_text(), 'independent')
        self.assertEqual(shared.readlink(), self.source)
        self.assertFalse(os.path.lexists(self.targets[1]))

    def test_pi_upgrade_rejects_codex_home_that_points_into_pi_or_the_legacy_copy(self):
        shared = self.home / '.agents/skills' / NAME
        shared.parent.mkdir(parents=True)
        shared.symlink_to(self.source)
        for config in (self.home / '.pi/agent', shared):
            with self.subTest(config=config):
                result = self.run_installer('--target', 'pi', '--uninstall', check=False, env={
                    'PATH': os.environ['PATH'], 'HOME': str(self.home), 'CODEX_HOME': str(config),
                })
                self.assertNotEqual(result.returncode, 0)
                self.assertIn('CODEX_HOME', result.stderr)
                self.assertEqual(shared.readlink(), self.source)
                self.assertFalse(os.path.lexists(self.targets[1]))

    def test_pi_upgrade_recognizes_matching_private_and_shared_copies_after_checkout_move(self):
        self.run_installer('--target', 'codex', '--copy')
        self.seed_shared_install('--copy')
        moved = self.root / 'moved'
        self.checkout.rename(moved)
        result = self.run_installer('--target', 'pi', '--uninstall', '--previous-checkout',
                                    str(self.checkout), checkout=moved, check=False)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertFalse(os.path.lexists(self.home / '.agents/skills' / NAME))
        self.run_installer('--target', 'codex', '--uninstall', checkout=moved)
        self.assertFalse(os.path.lexists(self.targets[2]))

    def test_codex_and_all_agents_reject_shared_or_aliased_private_roots_before_install(self):
        for config in (self.home / '.agents', self.home / '.pi/agent', self.home / '.claude'):
            alias = self.root / 'config-alias'
            alias.symlink_to(config, target_is_directory=True)
            env = {'PATH': os.environ['PATH'], 'HOME': str(self.home), 'CODEX_HOME': str(alias)}
            for target_args in (['--target', 'codex'], []):
                with self.subTest(config=config, target_args=target_args):
                    result = self.run_installer('--copy', *target_args, env=env, check=False)
                    self.assertNotEqual(result.returncode, 0)
                    self.assertIn('CODEX_HOME', result.stderr)
                    self.assertIn(str(config / 'skills'), result.stderr)
                    self.assertEqual(list(self.home.iterdir()), [])
            alias.unlink()

    def test_targeted_uninstall_preserves_skill_when_codex_shares_its_private_root(self):
        for agent, target in zip(('claude', 'pi'), self.targets[:2]):
            self.run_installer('--target', agent)
            config = self.root / ('custom-' + agent)
            config.mkdir()
            (config / 'skills').symlink_to(target.parent, target_is_directory=True)
            env = {'PATH': os.environ['PATH'], 'HOME': str(self.home), 'CODEX_HOME': str(config)}
            for selected in (agent, 'codex'):
                with self.subTest(agent=agent, selected=selected):
                    result = self.run_installer('--target', selected, '--uninstall', env=env, check=False)
                    self.assertNotEqual(result.returncode, 0)
                    self.assertIn('CODEX_HOME', result.stderr)
                    self.assertEqual(target.readlink(), self.source)

    def test_codex_migration_preserves_pi_when_user_aliased_the_shared_root(self):
        self.run_installer('--target', 'pi')
        (self.home / '.agents').mkdir()
        (self.home / '.agents/skills').symlink_to(self.targets[1].parent, target_is_directory=True)
        for action in ('--copy', '--uninstall'):
            self.run_installer('--target', 'codex', action)
            self.assertEqual(self.targets[1].readlink(), self.source)

    def test_preserves_shared_install_if_private_destination_is_occupied(self):
        shared = self.home / '.agents/skills' / NAME
        shared.parent.mkdir(parents=True)
        shared.symlink_to(self.source)
        private = self.targets[2]
        private.parent.mkdir(parents=True)
        private.write_text('private')
        result = self.run_installer('--target', 'codex', check=False)
        self.assertNotEqual(result.returncode, 0)
        self.assertEqual(shared.readlink(), self.source)
        self.assertEqual(private.read_text(), 'private')
        self.assertIn(str(private), result.stderr)

    def test_protects_locally_edited_shared_copy_during_upgrade(self):
        shared = self.home / '.agents/skills' / NAME
        self.seed_shared_install('--copy')
        (shared / 'SKILL.md').write_text('my local edit')
        result = self.run_installer('--target', 'codex', check=False)
        self.assertNotEqual(result.returncode, 0)
        self.assertEqual((shared / 'SKILL.md').read_text(), 'my local edit')
        self.assertEqual(self.targets[2].readlink(), self.source)
        self.assertIn(str(shared), result.stderr)

    def test_target_codex_preserves_an_unrelated_user_skill(self):
        codex = self.targets[2]
        codex.mkdir(parents=True)
        marker = codex / 'SKILL.md'
        marker.write_text('an independently installed skill')
        for mode in ('--link', '--copy', '--uninstall'):
            self.assert_skipped('--target', 'codex', mode)
            self.assertEqual(marker.read_text(), 'an independently installed skill')
            self.assertTrue(all(not target.parent.exists() for target in self.targets[:2]))

    def test_moved_checkout_recovers_its_links_and_copies_only_when_identified(self):
        self.run_installer('--target', 'claude')
        self.run_installer('--target', 'pi', '--copy')
        moved = self.root / 'moved'
        self.checkout.rename(moved)
        result = self.run_installer('--target', 'claude', checkout=moved, check=False)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn('--previous-checkout', result.stderr)
        self.assertEqual(self.targets[0].readlink(), self.source)
        self.run_installer('--target', 'claude', '--previous-checkout', str(self.checkout), checkout=moved)
        self.assertEqual(self.targets[0].readlink(), moved / NAME)
        self.run_installer('--target', 'pi', '--copy', '--previous-checkout', str(self.checkout), checkout=moved)
        self.run_installer('--target', 'pi', '--uninstall', checkout=moved)
        self.assertFalse(os.path.lexists(self.targets[1]))

    def test_relocation_keeps_edited_copy_and_different_dangling_link(self):
        self.run_installer('--target', 'claude', '--copy')
        (self.targets[0] / 'SKILL.md').write_text('my edit')
        self.targets[1].parent.mkdir(parents=True)
        other = self.root / 'unrelated' / NAME
        self.targets[1].symlink_to(other)
        moved = self.root / 'moved'
        self.checkout.rename(moved)
        result = self.run_installer('--previous-checkout', str(self.checkout), checkout=moved, check=False)
        self.assertNotEqual(result.returncode, 0)
        self.assertEqual((self.targets[0] / 'SKILL.md').read_text(), 'my edit')
        self.assertEqual(self.targets[1].readlink(), other)
        self.assertEqual(self.targets[2].readlink(), moved / NAME)

    def test_other_checkout_cannot_claim_owned_copy_or_link(self):
        self.run_installer('--copy')
        self.targets[1].rename(self.root / 'unused-copy')
        self.targets[1].symlink_to(self.source)
        other = self.root / 'another checkout'
        shutil.copytree(self.checkout, other)
        self.assert_skipped('--uninstall', checkout=other)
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

    def test_contested_restore_rolls_back_other_agents_and_keeps_both_errors(self):
        self.run_installer('--link')
        # Inject a failure into one filesystem rename after preflight. An independent
        # entry appears at the same target before the installer tries to restore it.
        binary = self.root / 'bin' / 'python3'
        binary.parent.mkdir()
        binary.write_text(f'#!{sys.executable}\n' + textwrap.dedent("""\
            from pathlib import Path
            import sys
            def inject(event, args):
                if event == 'os.rename':
                    old, new = map(Path, args[:2])
                    if old.name == 'new' and '.pi' in new.parts:
                        new.mkdir()
                        (new / 'notes').write_text('independent')
                        raise PermissionError('fixture rename failure')
            sys.addaudithook(inject)
            sys.argv = sys.argv[2:]  # The installer invokes python3 -I - SCRIPT ...
            exec(compile(sys.stdin.read(), '<stdin>', 'exec'))
        """))
        binary.chmod(0o755)
        result = self.run_installer('--copy', check=False, env={
            'PATH': str(binary.parent) + os.pathsep + os.environ['PATH'],
            'HOME': str(self.home),
        })
        self.assertNotEqual(result.returncode, 0)
        self.assertIn('fixture rename failure', result.stderr)
        self.assertIn(str(self.targets[1]), result.stderr)
        self.assertEqual((self.targets[1] / 'notes').read_text(), 'independent')
        backups = list(self.targets[1].parent.glob('.lt-skill-*/old'))
        self.assertEqual(len(backups), 1)
        self.assertEqual(backups[0].readlink(), self.source)
        self.assertIn(str(backups[0].parent), result.stderr)
        for target in (self.targets[0], self.targets[2]):
            self.assertEqual(target.readlink(), self.source)
            self.assertEqual(list(target.parent.glob('.lt-skill-*')), [])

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
        self.assert_skipped('--uninstall')
        self.assertTrue(target.is_symlink())
        self.assertEqual(os.readlink(target), spelling)

    def test_direct_relative_link_and_partial_conflict(self):
        owned, foreign = self.targets[:2]
        for target in self.targets:
            target.parent.mkdir(parents=True)
        owned.symlink_to(os.path.relpath(self.source, owned.parent))
        foreign.write_text('leave me alone')
        self.assert_skipped('--copy')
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
        self.assert_skipped('--uninstall')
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
