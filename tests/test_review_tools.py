"""Regression tests for the tools of the fidelity review (no source PDF needed)."""

from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest


TOOLS = Path(__file__).resolve().parents[1] / "tools"
BOOK = """=====[ PDF p.11 | knygos p.10 ]=====
II. MORFOLOGIJA. DAIKTAVARDIS 10
Paukštis tupi ant aukšto medžio ir tyliai laukia ryto.
Vaikai skaito naują knygą. Aero-klubas veikia vasarą.
=====[ PDF p.12 | knygos p.11 ]=====
Senas žvejys lėtai irklavo per ežerą namų link.
Žodis persikelia į kitą eilutę, todėl skai-
tytojas verčia lapą ir randa sakinį, kuris baigiasi
=====[ PDF p.13 | knygos p.12 ]=====
kitame puslapyje. Šuo budi prie vartų.
"""


class ReviewToolTests(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name).resolve()
        self.tools = self.root / "tools"
        self.tools.mkdir()
        for source in TOOLS.glob("*.py"):
            shutil.copyfile(source, self.tools / source.name)
        book = self.root / "build" / "book"
        book.mkdir(parents=True)
        for name in ("plain.txt", "plain_raw.txt", "plain_layout.txt"):
            (book / name).write_text(BOOK, encoding="utf-8")
        self.references = self.root / "lithuanian-grammar" / "references"
        self.references.mkdir(parents=True)
        self.nouns = self.references / "nouns.md"

    def run_tool(self, name, *arguments):
        return subprocess.run([sys.executable, "-I", str(self.tools / f"{name}.py"), *map(str, arguments)],
                              cwd=self.root, capture_output=True, text=True)

    def cli(self, name, *arguments):
        result = self.run_tool(name, *arguments)
        self.assertEqual(result.returncode, 0, result.stderr)
        return result.stdout

    def compare(self, text):
        self.nouns.write_text(text, encoding="utf-8")
        summary = self.cli("compare_excerpts", self.nouns)
        return summary, (self.root / "build" / "fidelity" / "known" / "nouns.txt").read_text(encoding="utf-8")

    def test_print_page_uses_printed_numbers(self):
        page = self.cli("print_page", 11)
        self.assertIn("book p. 11", page)
        self.assertIn("Senas žvejys", page)
        self.assertNotIn("Paukštis", page)
        self.assertNotIn("budi", page)
        both = self.cli("print_page", "--layout", 10, 11)
        self.assertIn("Paukštis", both)
        self.assertIn("Senas žvejys", both)

    def test_compare_sorts_excerpts_by_kind(self):
        summary, listed = self.compare(
            "# Nouns\n\n## Section (p. 10)\n"
            "- *vaikai skaito naują knygą* and *vaikai, aeroklubas*\n"
            "- *paukštis tupi ant žemo medžio*\n"
            "- *paukštis tupi ant medžio*\n"
            "- *mėlynas dramblys plaukia*\n"
            "- *senas žvejys lėtai irklavo*\n"
            "- *senas žvejys lėtai irklavo* (p. 11)\n"
            "- *visai kitoks pavyzdys* [+]\n"
        )
        self.assertIn("line 5 [altered] paukštis tupi ant žemo medžio | p. 10 [žemo] → [aukšto]", listed)
        self.assertIn("line 6 [omitted] paukštis tupi ant medžio", listed)
        self.assertIn("line 7 [absent] mėlynas dramblys plaukia", listed)
        self.assertIn("line 8 [badpage] senas žvejys lėtai irklavo | cited 10 | printed on 11", listed)
        for silent in ("line 4 ", "line 9 ", "line 10 "):
            self.assertNotIn(silent, listed)
        self.assertIn("1 altered, 1 omitted, 1 absent, 1 badpage", summary)

    def test_compare_checks_list_items_and_joins_split_words(self):
        _, listed = self.compare("## Words (p. 10–12)\n*vaikai, dramblys, knygą*\n*todėl skaitytojas verčia lapą*\n"
                                 "*aero-klubas veikia*\n*sakinį, kuris baigiasi kitame puslapyje*\n")
        self.assertIn("[absent] dramblys | the word is not in the book", listed)
        self.assertEqual(listed.count("\n"), 1, listed)

    def test_compare_distinguishes_table_gutters_from_wrapped_prose(self):
        book = self.root / "build" / "book"
        for path in book.glob("*.txt"):
            separator = "     " if path.name == "plain_layout.txt" else " "
            with path.open("a", encoding="utf-8") as stream:
                stream.write(f"devynis{separator}vieną dvi\n")
        _, listed = self.compare("## Table (p. 12)\n*devynis vieną dvi*\n*vieną dvi*\n"
                                 "*sakinį, kuris baigiasi kitame puslapyje*\n")
        self.assertIn("line 2 [review] devynis vieną dvi", listed)
        self.assertIn("12", listed)
        self.assertEqual(listed.count("\n"), 1, listed)

    def test_compare_prefers_attached_citations_then_nearest_heading(self):
        _, listed = self.compare(
            "## Section (pp. 10–12)\n"
            "*Vaikai skaito* (p. 11) and *Senas žvejys* (p. 10)\n"
            "(*Vaikai skaito*, p. 10) and (*Senas žvejys*, p. 11)\n"
            "### Subsection (p. 12)\n#### No page\n*Vaikai skaito*\n"
            "### Another subsection\n*Vaikai skaito*\n")
        self.assertIn("Vaikai skaito | cited 11 | printed on 10", listed)
        self.assertIn("Senas žvejys | cited 10 | printed on 11", listed)
        self.assertIn("line 6 [badpage] Vaikai skaito | cited 12", listed)
        self.assertEqual(listed.count("\n"), 3, listed)

    def test_compare_checks_headings_and_single_words(self):
        _, listed = self.compare("## *Vaikai skaito* (p. 11)\n*dramblys*\n"
                                 "*aeroklubas*\n*dramblys* [+]\n*the*\n")
        self.assertIn("line 1 [badpage] Vaikai skaito", listed)
        self.assertIn("line 2 [absent] dramblys", listed)
        self.assertEqual(listed.count("\n"), 2, listed)

    def finding(self, line, skill, page, quotation):
        path = self.root / "build" / "fidelity" / "nouns.md"
        path.parent.mkdir(exist_ok=True)
        path.write_text(f'# nouns.md\n\n### {line} · wrong-rule · high\nSKILL: {skill}\nBOOK p. {page}: "{quotation}"\n'
                        "WHY: test\nFIX: test\n\nCHECKED: all\n", encoding="utf-8")
        return self.cli("check_findings", path)

    def test_findings_must_quote_the_line_and_the_page(self):
        self.nouns.write_text("# Nouns\n\n- The bird sits on a tall tree (*paukštis*).\n\n\n\n- Another rule entirely.\n",
                              encoding="utf-8")
        skill = "The bird sits on a tall tree"
        self.assertIn("1 with matching quotations", self.finding(3, skill, 10, "Paukštis tupi ant aukšto … tyliai laukia ryto"))
        self.assertIn("1 with matching quotations", self.finding("3–7", "Another rule entirely", 11, "kuris baigiasi kitame puslapyje"))
        self.assertIn("not on that line: The bird sits", self.finding(7, skill, 10, "Paukštis tupi ant aukšto medžio"))
        self.assertIn("not on p. 12: Paukštis tupi", self.finding(3, skill, 12, "Paukštis tupi ant aukšto medžio"))

    def test_findings_require_actual_overlap_with_the_cited_page(self):
        skill = "A sentence on just this line"
        self.nouns.write_text(f"# Nouns\n{skill}\nSome other content\n", encoding="utf-8")
        for adjacent in (1, 3):
            self.assertIn("not on that line", self.finding(adjacent, skill, 11, "Senas žvejys lėtai"))
        for adjacent in (10, 12):
            self.assertIn("not on p.", self.finding(2, skill, adjacent, "Senas žvejys lėtai"))
        for page in (11, 12):
            self.assertIn("1 with matching quotations",
                          self.finding(2, skill, page, "kuris baigiasi kitame puslapyje"))

    def test_findings_keep_separate_line_ranges_separate(self):
        self.nouns.write_text("A sparrow flies\nover the rooftop.\nThe wind blows.\n", encoding="utf-8")
        quote = "Paukštis tupi ant aukšto medžio"
        self.assertIn("1 with matching quotations", self.finding("1–2", "A sparrow flies over", 10, quote))
        self.assertIn("not on that line", self.finding("1, 3", "A sparrow flies The wind", 10, quote))
        self.assertIn("1 with matching quotations", self.finding("1, 3", "A sparrow flies … The wind blows", 10, quote))

    def edits(self, text, *options):
        path = self.root / "edits.txt"
        path.write_text(text, encoding="utf-8")
        return self.run_tool("apply_edits", *options, path)

    def test_edits_are_exact_and_all_or_nothing(self):
        before = "one one\ntwo\nthree\nfour\n"
        self.nouns.write_text(before, encoding="utf-8")
        name = "@@ lithuanian-grammar/references/nouns.md\n"
        for bad in ("L2 | two => 2\nL1 | one => 1\n", "L2 | two => 2\nL3 | five => 5\n", "L2 | two => 2\nL9 | x => y\n"):
            with self.subTest(bad=bad):
                result = self.edits(name + bad)
                self.assertNotEqual(result.returncode, 0)
                self.assertIn("nothing was written", result.stderr)
                self.assertEqual(self.nouns.read_text(encoding="utf-8"), before)
        good = "# comment\n" + name + "L2 | two => 2\nL2 | 2 => 2a\\n2b\nL3 | DELETE | three\nL4 | four => 4\n"
        self.assertEqual(self.edits(good, "--dry-run").returncode, 0)
        self.assertEqual(self.nouns.read_text(encoding="utf-8"), before)
        self.assertIn("4 edits applied; files: 1", self.edits(good).stdout)
        self.assertEqual(self.nouns.read_text(encoding="utf-8"), "one one\n2a\n2b\n4\n")

    def test_delete_requires_the_current_whole_line(self):
        name = "@@ lithuanian-grammar/references/nouns.md\n"
        request = name + "L2 | DELETE | remove\n"
        self.nouns.write_text("first\nremove\nlast\n", encoding="utf-8")
        self.assertEqual(self.edits(request, "--dry-run").returncode, 0)
        changed = "added\nfirst\nremove\nlast\n"
        self.nouns.write_text(changed, encoding="utf-8")
        for edit in (request, name + "L2 | DELETE =>\n", name + "L2 | DELETE => replacement\n",
                     name + "L2 | DELETE | fir\n"):
            with self.subTest(edit=edit):
                self.assertNotEqual(self.edits(edit).returncode, 0)
                self.assertEqual(self.nouns.read_text(encoding="utf-8"), changed)

    def test_batch_preserves_permissions_and_original_line_endings(self):
        self.nouns.write_bytes(b"first\r\nsecond\r\n")
        self.nouns.chmod(0o640)
        result = self.edits("@@ lithuanian-grammar/references/nouns.md\nL2 | second => new\n")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(self.nouns.read_bytes(), b"first\r\nnew\r\n")
        self.assertEqual(self.nouns.stat().st_mode & 0o777, 0o640)

    def test_batch_recovers_from_write_and_replace_failures(self):
        first = self.root / "first.md"
        second = self.root / "second.md"
        edits = self.root / "edits.txt"
        edits.write_text("@@ first.md\nL1 | before => after\n@@ second.md\nL1 | before => "
                         + "new " * 5000 + "\n", encoding="utf-8")
        # Limit only the child. Also simulate concurrent edits during replacement.
        setup = """
import os, resource, signal, sys
from pathlib import Path
sys.path.insert(0, str(Path("tools").resolve()))
import apply_edits
fault = sys.argv.pop(1)
if fault == "write":
    signal.signal(signal.SIGXFSZ, signal.SIG_IGN)
    resource.setrlimit(resource.RLIMIT_FSIZE, (4096, 4096))
else:
    replace = os.replace
    def fail_second(src, dst):
        if fault == "stale" and Path(dst).name == "first.md":
            Path("second.md").write_text("newer")
        if Path(dst).name == "second.md":
            assert Path("first.md").read_text() == "after"
            if fault == "conflict":
                Path("first.md").write_text("newer")
            raise OSError("second rename failed")
        return replace(src, dst)
    os.replace = fail_second
try:
    apply_edits.main()
except (OSError, ValueError) as error:
    sys.exit(str(error))
"""
        for fault, message in (("write", "Errno 27"), ("rename", "second rename failed"),
                               ("stale", "changed while preparing"), ("conflict", "second rename failed")):
            with self.subTest(fault=fault):
                for path in (first, second):
                    path.write_text("before", encoding="utf-8")
                before = set(self.root.iterdir())
                result = subprocess.run([sys.executable, "-IB", "-c", setup, fault, str(edits)],
                                        cwd=self.root, capture_output=True, text=True)
                self.assertNotEqual(result.returncode, 0)
                self.assertNotIn("Traceback", result.stderr)
                self.assertIn(message, result.stderr)
                self.assertEqual(first.read_bytes(), b"newer" if fault == "conflict" else b"before")
                self.assertEqual(second.read_bytes(), b"newer" if fault == "stale" else b"before")
                if fault == "conflict":
                    backup, = self.root.glob(".apply-edits-*/original")
                    self.assertIn(str(backup), result.stderr)
                    self.assertEqual(backup.read_bytes(), b"before")
                else:
                    self.assertEqual(set(self.root.iterdir()), before)

    def test_edits_stay_inside_the_repository(self):
        with tempfile.TemporaryDirectory() as other:
            outside = Path(other) / "file.md"
            outside.write_text("text\n", encoding="utf-8")
            result = self.edits(f"@@ {outside}\nL1 | text => changed\n")
            self.assertNotEqual(result.returncode, 0)
            self.assertIn("outside the repository", result.stderr)
            self.assertEqual(outside.read_text(encoding="utf-8"), "text\n")

    def test_errors_do_not_traceback(self):
        missing = self.root / "missing.md"
        (self.root / "bad.txt").write_text("L1 | no file named => x\n", encoding="utf-8")
        calls = [("print_page", 99), ("print_page", 12, 10), ("compare_excerpts", missing), ("compare_excerpts",),
                 ("check_findings", missing), ("apply_edits", missing), ("apply_edits", self.root / "bad.txt")]
        for tool, *arguments in calls:
            with self.subTest(tool=tool, arguments=arguments):
                result = self.run_tool(tool, *arguments)
                self.assertNotEqual(result.returncode, 0)
                self.assertTrue(result.stderr)
                self.assertNotIn("Traceback", result.stderr)

    def test_missing_extract_asks_for_a_rebuild(self):
        (self.root / "build" / "book" / "plain_raw.txt").unlink()
        result = self.run_tool("print_page", 10)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("tools/extract.sh", result.stderr)


if __name__ == "__main__":
    unittest.main()
