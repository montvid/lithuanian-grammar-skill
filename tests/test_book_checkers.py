"""Regression tests for the three source-checking CLIs (no source PDF needed)."""

from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest


TOOLS = Path(__file__).resolve().parents[1] / "tools"
P1 = "=====[ PDF p.2 | knygos p.1 ]====="
P2 = "=====[ PDF p.3 | knygos p.2 ]====="


class BookCheckerTests(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name)
        self.tools = self.root / "tools"
        self.tools.mkdir()
        for source in TOOLS.glob("*.py"):
            shutil.copyfile(source, self.tools / source.name)
        self.book = self.root / "build" / "book"
        self.book.mkdir(parents=True)
        self.plain = self.book / "plain.txt"
        self.raw = self.book / "plain_raw.txt"
        self.reference = self.root / "example.md"

    def cli(self, name, *arguments):
        return subprocess.run(
            [sys.executable, "-I", str(self.tools / f"{name}.py"), *map(str, arguments)],
            cwd=self.root, capture_output=True, text=True, check=True,
        ).stdout

    def test_scoped_word_and_phrase_boundaries(self):
        self.plain.write_text(
            f"{P1}\nD r a u g a s  r a š o\np e r š v e n t e s\n"
            f"a t s k a i t o m y b ę – s a k ė j i s.\nVakare\n{P2}\nsakė ji.\n",
            encoding="utf-8",
        )
        self.raw.write_text(
            f"{P1}\nDraugas rašo\nper šventes\natskaitomybę – sakė jis.\nVakare\n"
            f"{P2}\nsakė ji.\n", encoding="utf-8",
        )
        self.reference.write_text(
            "*Draugas rašo*\n*peršventes*\n*atskaitomybę sakė ji*\n*Vakare sakė*\n",
            encoding="utf-8",
        )
        forms = self.cli("check_forms", self.reference)
        self.assertIn("peršventes", forms)
        self.assertNotIn(": draugas", forms)
        phrases = self.cli("check_phrases", self.reference)
        self.assertIn("atskaitomybę sakė ji", phrases)
        self.assertIn("Vakare sakė", phrases)
        self.assertNotIn("Draugas rašo", phrases)
        self.assertIn("--- line 2\n", self.cli("find_in_book", "Draugas rašo", 2, 2))
        self.assertIn("--- line 4\n", self.cli("find_in_book", "atskaitomybę sakė jis", 3, 5))
        self.assertIn("NOT FOUND", self.cli("find_in_book", "atskaitomybę sakė ji", 3, 5))
        self.assertIn("NOT FOUND", self.cli("find_in_book", "Vakare sakė"))
        self.assertIn("NOT FOUND", self.cli("find_in_book", "sakė ji", 3, 5))
        self.assertIn("--- line 7\n", self.cli("find_in_book", "sakė ji", 7, 7))

    def test_legacy_letter_spacing_is_reported_as_uncertain(self):
        self.plain.write_text(f"{P1}\nD r a u g a s rašo.\nP e r š v e n t e s\n", encoding="utf-8")
        self.reference.write_text("*Draugas rašo* *peršventes*\n", encoding="utf-8")
        self.assertIn("peršventes", self.cli("check_forms", self.reference))
        self.assertIn("Draugas rašo", self.cli("check_phrases", self.reference))
        output = self.cli("find_in_book", "Draugas rašo")
        self.assertIn("approximate", output.lower())
        self.assertIn("line 2", output)
        self.assertIn("NOT FOUND", self.cli("find_in_book", "rašo", 3, 3))

    def test_letter_spaced_word_with_a_joined_initial_cluster(self):
        self.plain.write_text(f"{P1}\nVa r n a tupi.\n", encoding="utf-8")
        self.raw.write_text(f"{P1}\nVarna tupi.\n", encoding="utf-8")
        self.assertIn("--- line 2\n", self.cli("find_in_book", "varna tupi"))
        self.raw.unlink()
        self.assertIn("approximate", self.cli("find_in_book", "varna tupi").lower())

    def test_raw_segmentation_must_be_unambiguous_for_a_specific_plain_line(self):
        self.plain.write_text(
            f"{P1}\nK a s m e t\nSplitožodis.\n", encoding="utf-8",
        )
        self.raw.write_text(
            f"{P1}\nKasmet. Kas met. Splito žodis.\n", encoding="utf-8",
        )
        for phrase in ("kasmet", "kas met"):
            with self.subTest(phrase=phrase):
                hit = self.cli("find_in_book", phrase, 2, 2)
                self.assertIn("approximate", hit.lower())
                self.assertIn("line 2", hit)
        # A normal-looking legacy token can also disagree with the raw extract.
        hit = self.cli("find_in_book", "splitožodis", 3, 3)
        self.assertNotIn("--- line 3\n", hit)

    def test_split_words_and_six_distinct_line_limit(self):
        plain = f"{P1}\npraneši-\nmas bu\u00ad\nvo ryte.\n" + "Laukas žalias.\n" * 8
        self.plain.write_text(plain, encoding="utf-8")
        self.reference.write_text("*pranešimas buvo ryte*\n", encoding="utf-8")
        for has_raw in (False, True):
            with self.subTest(has_raw=has_raw):
                if has_raw:
                    self.raw.write_text(plain, encoding="utf-8")
                self.assertIn("0 word(s)", self.cli("check_forms", self.reference))
                self.assertIn("0 phrase(s)", self.cli("check_phrases", self.reference))
                self.assertIn("--- line 2\n", self.cli("find_in_book", "pranešimas buvo", 2, 4))
                self.assertIn("NOT FOUND", self.cli("find_in_book", "pranešimas buvo", 2, 3))
                out = self.cli("find_in_book", "laukas žalias")
                self.assertEqual(out.count("--- line "), 6)
                self.assertIn("--- line 10", out)

    def test_markdown_bold_italics_nested_emphasis_and_marked_addition(self):
        self.plain.write_text("vienas kitam.\n", encoding="utf-8")
        self.reference.write_text(
            "**Rule** then *namzzas*.\n"
            "*vienas **kitam***; **heading with *nammmas* inside**.\n"
            "*svetima pora*; *nauja forma*[+]; *blogai surašyta*.\n"
            "***neteisinga pora***\n",
            encoding="utf-8",
        )
        forms = self.cli("check_forms", self.reference)
        for word in ("namzzas", "nammmas"):
            self.assertIn(f": {word}", forms)
        self.assertNotIn(": then", forms)
        self.assertIn(": neteisinga", forms)

    def test_triple_opener_can_start_bold_or_italic_inside_the_other(self):
        self.plain.write_text("Jaunystėje turėjome daugiau pasiryžimo.\n", encoding="utf-8")
        self.reference.write_text(
            "***Jaunystėje** turėjome daugiau namzzas* / ***Jaunystėje* heading**.\n"
            "***Jaunystėje** turėjome **daugiau** pasiryžimo*.\n"
            "***Jaunystėje daugiau* heading** / *blogaszz žodis*.\n",
            encoding="utf-8",
        )
        forms = self.cli("check_forms", self.reference)
        self.assertIn(": namzzas", forms)
        self.assertIn(": blogaszz", forms)
        self.assertNotIn(": heading", forms)
        phrases = self.cli("check_phrases", self.reference)
        self.assertIn("Jaunystėje turėjome daugiau namzzas", phrases)
        self.assertIn("Jaunystėje daugiau", phrases)
        self.assertIn("blogaszz žodis", phrases)
        self.assertNotIn("pasiryžimo", phrases)
        self.assertNotIn("heading", phrases)

    def test_marker_after_nested_example_keeps_its_neighbours_checkable(self):
        self.plain.write_text("Kaimas tyli.\n", encoding="utf-8")
        self.reference.write_text(
            "***Žalias** medis* [+], ***pilka** siena*, ***tamsus namas***[+].\n"
            "*Balta siena* ir ***raudonas medis* šiandien**.\n",
            encoding="utf-8",
        )
        out = self.cli("check_phrases", self.reference)
        for missing in ("pilka siena", "Balta siena", "raudonas medis"):
            self.assertIn(missing, out)
        for marked in ("Žalias medis", "tamsus namas"):
            self.assertNotIn(marked, out)
        self.assertNotIn("šiandien", out)

    def test_phrase_exemption_is_local_to_a_marked_span(self):
        self.plain.write_text("vienas kitam.\n", encoding="utf-8")
        self.reference.write_text(
            "*vienas **kitam***; **heading with *blogai surašyta* inside**.\n"
            "*svetima pora*; *nauja forma*[+]; ***neteisinga pora***.\n",
            encoding="utf-8",
        )
        phrases = self.cli("check_phrases", self.reference)
        for phrase in ("svetima pora", "blogai surašyta", "neteisinga pora"):
            self.assertIn(phrase, phrases)
        self.assertNotIn("nauja forma", phrases)
        self.assertNotIn("vienas kitam", phrases)


if __name__ == "__main__":
    unittest.main()
