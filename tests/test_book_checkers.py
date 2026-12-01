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

    def test_column_order_is_not_evidence_of_a_phrase(self):
        # Both ordinary and raw extraction serialize down columns. A whole-page
        # intersection would silently join the bottom of one to the top of the next.
        rows = "vieną\ndu\ndevynis\nvieną\ndvi\ndevynias\n"
        self.plain.write_text(f"{P1}\n{rows}", encoding="utf-8")
        self.raw.write_text(f"{P1}\n{rows}", encoding="utf-8")
        layout = self.book / "plain_layout.txt"
        layout.write_text(f"{P1}\nvieną      vieną\ndu         dvi\ndevynis    devynias\n", encoding="utf-8")
        self.reference.write_text("*devynis vieną dvi*\n", encoding="utf-8")
        self.assertIn("devynis vieną dvi [check extraction on printed p. 1]",
                      self.cli("check_phrases", self.reference))
        hit = self.cli("find_in_book", "devynis vieną dvi")
        self.assertIn("line 4 (check extraction on printed p. 1)", hit)
        self.assertNotIn("line 4\n", hit)

    def test_two_space_gutter_and_an_unrelated_solid_word_cannot_confirm_cells(self):
        for flat in ("vieną dvi", "devynis vieną dvi"):
            with self.subTest(flat=flat):
                self.plain.write_text(f"{P1}\n{flat}\n", encoding="utf-8")
                self.raw.write_text(f"{P1}\n{flat}\n", encoding="utf-8")
                (self.book / "plain_layout.txt").write_text(
                    f"{P1}\ndevynis  vieną  dvi\nkitadevynisvienądvipabaiga. Vienądvi.\n", encoding="utf-8")
                self.reference.write_text(f"*{flat}*\n", encoding="utf-8")
                self.assertIn("check extraction", self.cli("check_phrases", self.reference))
                self.assertIn("check extraction", self.cli("find_in_book", flat))

    def test_letter_spaced_cells_still_break_at_wide_gutters_or_tabs(self):
        for gap in ("    ", "\t"):
            with self.subTest(gap=gap):
                line = f"D r a u g a s{gap}r a š o"
                self.plain.write_text(f"{P1}\n{line}\n", encoding="utf-8")
                self.raw.write_text(f"{P1}\nDraugas rašo\n", encoding="utf-8")
                self.reference.write_text("*Draugas rašo*\n", encoding="utf-8")
                self.assertIn("check extraction", self.cli("check_phrases", self.reference))
                self.assertIn("check extraction", self.cli("find_in_book", "Draugas rašo"))

    def test_a_real_phrase_elsewhere_on_the_page_cannot_confirm_a_table_line(self):
        flat = f"{P1}\nŽalias medis.\nVienas.\nŽalias medis.\n"
        self.plain.write_text(flat, encoding="utf-8")
        self.raw.write_text(flat, encoding="utf-8")
        (self.book / "plain_layout.txt").write_text(
            f"{P1}\nŽalias medis.\nVienas.\nŽalias    medis.\n", encoding="utf-8")
        self.reference.write_text("*žalias medis*\n", encoding="utf-8")
        self.assertIn("0 need page-image review", self.cli("check_phrases", self.reference))
        self.assertIn("line 4 (check extraction", self.cli("find_in_book", "žalias medis", 4, 4))

    def test_raw_only_cell_matches_are_visible_without_inventing_plain_lines(self):
        # Genuine cells like these on printed pp. 180 and 249 are interleaved
        # with other columns in the default extract. The PDF settles their status.
        self.raw.write_text(f"{P1}\nPetrai,\nKazlaus­\nkai\n{P2}\nbuvau / būda­\nvau matytas\n",
                            encoding="utf-8")
        self.plain.write_text(f"{P1}\nPetrai, kitas\nKazlaus­ kita\nkai\n"
                              f"{P2}\nbuvau / būda­\nkiti žodžiai\nvau matytas\n", encoding="utf-8")
        (self.book / "plain_layout.txt").write_text(
            f"{P1}\nPetrai,    kitas\nKazlaus­   kita\nkai\n"
            f"{P2}\nkiti    buvau / būda­\nžodžiai    vau matytas\n", encoding="utf-8")
        self.reference.write_text("*Petrai, Kazlauskai*\n*būdavau matytas*\n", encoding="utf-8")
        checked = self.cli("check_phrases", self.reference)
        for phrase, page in (("Petrai, Kazlauskai", 1), ("būdavau matytas", 2)):
            with self.subTest(phrase=phrase):
                self.assertIn(f"{phrase} [check extraction on printed p. {page}]", checked)
                self.assertIn(f"printed p. {page} (check extraction", self.cli("find_in_book", phrase))
        self.assertIn("NOT FOUND", self.cli("find_in_book", "būdavau matytas", 6, 6))

    def test_lithuanian_homographs_do_not_mark_two_word_phrases_as_english(self):
        self.plain.write_text("be galo.\n", encoding="utf-8")
        self.reference.write_text("*be galo*; *be slieko*; *iki to*; *raidė a*; *be to*; *the book*; *to read*; *a noun*; *be careful*.\n",
                                  encoding="utf-8")
        result = self.cli("check_phrases", self.reference)
        for phrase in ("be slieko", "iki to", "raidė a", "be to"):
            self.assertIn(phrase, result)
        for phrase in ("be galo", "the book", "to read", "a noun", "be careful"):
            self.assertNotIn(phrase, "\n".join(result.splitlines()[1:]))

    def test_unmatched_backticks_are_literal(self):
        self.plain.write_text("vienas kitam\n", encoding="utf-8")
        self.reference.write_text(
            "A literal ` before *flarplessmorph quarbledabble*.\n"
            "Literal `` then `*hidden inside*` and *zarbledabble nesančiam*.\n",
            encoding="utf-8")
        for tool in ("check_forms", "check_phrases"):
            result = self.cli(tool, self.reference)
            self.assertIn("flarplessmorph", result)
            self.assertIn("zarbledabble", result)
            self.assertNotIn("hidden", result)

    def test_cli_errors_do_not_traceback(self):
        self.plain.write_text("vienas kitam\n", encoding="utf-8")
        self.reference.write_bytes(b"\xff")
        failed_calls = [("find_in_book", "word", "bad"), ("find_in_book", "word", "9", "2")]
        for checker in ("check_forms", "check_phrases"):
            failed_calls.extend(((checker, self.reference), (checker, self.root / "missing.md"), (checker,)))
        for tool, *args in failed_calls:
            with self.subTest(tool=tool, args=args):
                result = subprocess.run([sys.executable, "-I", str(self.tools / f"{tool}.py"), *map(str, args)],
                                        capture_output=True, text=True)
                self.assertNotEqual(result.returncode, 0)
                self.assertTrue(result.stderr)
                self.assertNotIn("Traceback", result.stderr)


if __name__ == "__main__":
    unittest.main()
