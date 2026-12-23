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
        good = "# comment\n" + name + "L2 | two => 2\nL2 | 2 => 2a\\n2b\nL3 | DELETE => \nL4 | four => 4\n"
        self.assertEqual(self.edits(good, "--dry-run").returncode, 0)
        self.assertEqual(self.nouns.read_text(encoding="utf-8"), before)
        self.assertIn("4 edits applied; files: 1", self.edits(good).stdout)
        self.assertEqual(self.nouns.read_text(encoding="utf-8"), "one one\n2a\n2b\n4\n")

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
