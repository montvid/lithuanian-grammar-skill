"""Regression examples for the shipped skill. Printed pages refer to the 2024 edition."""

from pathlib import Path
import re
import sys
import unicodedata
import unittest


ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / "lithuanian-grammar"
CORE = (SKILL / "SKILL.md").read_text(encoding="utf-8")
REFS = {p.stem: p.read_text(encoding="utf-8") for p in (SKILL / "references").glob("*.md")}

# Keep the punctuation in these examples. An extra comma can change the rule.
EXAMPLES = (
    (228, CORE, "rašau knygą"),
    (228, CORE, "nerašau knygos"),
    (228, CORE, "nestatau namo"),
    (683, CORE, "ieškoti pirštinių"),
    (683, CORE, "rūpintis tėvais"),
    (527, CORE, "Gal nepamiršiu pratęsti žurnalo prenumeratos"),
    (529, CORE, "Niekas nepriminė parašyti prašymo"),
    (536, CORE, "Jau antra savaitė neprisirengiu parašyti laišką"),
    (535, CORE, "Nėra sunku bandyti pakeisti sutartį"),
    (179, CORE, "Vytuk"),
    (676, CORE, "Aš pats moku"),
    (206, REFS["numerals"], "septyniasdešimt penkerių metų vyras"),
    (228, REFS["verbs"], "nerašau knygos"),
    (228, REFS["verbs"], "nekeliu rankos"),
    (229, REFS["verbs"], "kovosime už savo teises"),
    (230, REFS["verbs"], "Jis bėga maratoną"),
    (525, REFS["case-usage"], "laukia lietaus"),
    (526, REFS["case-usage"], "Jis neturi priešų"),
    (535, REFS["case-usage"], "vasarą"),
    (580, REFS["case-usage"], "su pieštuku"),
    (593, REFS["government-special"], "ieškoti grybų, laukti autobuso"),
    (655, REFS["address-parentheticals-lists"], "du mero deleguoti nariai, bei pasiūlymo autoriai"),
    (683, REFS["sentence-parts"], "ieškoti pirštinių, laukti vasaros"),
    (685, REFS["sentence-parts"], "Mano močiutė buvo lietuvė, ištremta į Sibirą."),
    (686, REFS["sentence-parts"], "Namas, suręstas iš įmirkytų rąstų, atrodė patikimai"),
    (688, REFS["sentence-parts"], "Ketinimus pailsėti vasarą Palangoje teko atidėti"),
)


class SkillContentTests(unittest.TestCase):
    def test_examples_keep_their_forms_and_punctuation(self):
        for page, text, phrase in EXAMPLES:
            with self.subTest(page=page, phrase=phrase):
                self.assertIn(phrase, text, f"Missing or altered example from p. {page}: {phrase}")

    def test_citations_are_attached_to_the_right_examples(self):
        for page, text, phrase in EXAMPLES:
            with self.subTest(page=page, phrase=phrase):
                # Read only up to the next page citation, even on a line with several.
                rest = text.partition(phrase)[2].split("\n", 1)[0]
                citation = re.search(r"\bpp?\. (\d+)(?:–(\d+))?", rest)
                self.assertIsNotNone(citation)
                self.assertIn(page, range(int(citation[1]), int(citation[2] or citation[1]) + 1))

    def test_negation_distinguishes_the_two_infinitives(self):
        self.assertNotIn("An affirmative verb takes the accusative", CORE)
        self.assertRegex(CORE, r"(?i)subject infinitive.*?accusative.*?peripheral.*?parašyti laišką")
        self.assertRegex(CORE, r"(?i)object infinitive.*?genitive.*?peripheral.*?parašyti prašymo")

    def test_age_uses_plural_numerals_and_marks_the_derived_form(self):
        numbers = REFS["numerals"]
        self.assertNotIn("dvidešimt dviejų metų", numbers)
        self.assertIn("*dvidešimt dvejų metų* [+]", numbers.split("## 3. Plural numerals")[1])

    def test_cardinal_and_plural_numerals_keep_distinct_genitives(self):
        # Compare the genitive cells in Tables 28 and 29 (pp. 203, 206).
        forms = []
        for line in REFS["numerals"].splitlines():
            if line.startswith(("| 2 |", "| 3 |")):
                number, nominative, genitive = line.split("|")[1:4]
                forms.append((int(number), nominative.strip(), genitive.strip()))
        self.assertCountEqual(forms, [
            (2, "du", "dviejų"), (2, "dvi", "dviejų"), (2, "dveji / dvejos", "dvejų"),
            (3, "trys", "trijų"), (3, "trys", "trijų"), (3, "treji / trejos", "trejų"),
        ])

    def test_summary_keeps_punctuation_qualifiers(self):
        notes = REFS["sentence-parts"].split("## Norm notes")[-1]
        self.assertIn("expanded agreeing attributes", notes)
        self.assertRegex(REFS["direct-speech-and-text"], r"often.*semicolons.*longer numbered items")
        self.assertRegex(REFS["address-parentheticals-lists"], r"colon.*when the sentence continues")

    def test_forms_and_processes_keep_their_qualifiers(self):
        self.assertRegex(CORE, r"(?i)a\*?-stem proper name.*?Petrai")
        self.assertRegex(REFS["nouns"], r"\*ligonis\*.*declension I in both numbers")
        self.assertIn("ligoniai / *ligonys", REFS["nouns"])
        self.assertIn("ligoniams / *ligonims", REFS["nouns"])
        self.assertRegex(REFS["spelling"], r"(?i)contraction.*?nėra.*?elision.*?nesu")

    def test_cross_references_stay_with_their_paragraphs(self):
        self.assertIn("*pasikeista nuomonėmis dėl mokyklos statybos* (plg. apie, 2)",
                      REFS["preposition-usage-1"])
        near = REFS["preposition-usage-2"]
        self.assertIn("*prie jos namo* (žr. dar prep ties 1.1)", near)
        self.assertIn("*prie miškelio* (žr. dar prep ties 1.1)", near)
        self.assertRegex(near, r"(?m)^ +- \*prie staliuko\*$")

    def test_index_and_stress_marks(self):
        indexed = re.findall(r"references/([\w-]+)\.md", CORE.split("## Reference files")[-1])
        self.assertCountEqual(indexed, REFS.keys())
        for name, text in REFS.items():
            with self.subTest(reference=name):
                self.assertNotRegex(unicodedata.normalize("NFD", text), r"[\u0300\u0301\u0303]")

    def test_inline_filenames_match_installed_files_exactly(self):
        # Compare strings so the check also catches wrong case on macOS.
        names = {f"{stem}.md" for stem in REFS}
        allowed = {"SKILL.md"} | names | {f"references/{name}" for name in names}
        for source, text in [("SKILL.md", CORE), *REFS.items()]:
            for name in re.findall(r"`([^\s`]+\.md)`", text, re.IGNORECASE):
                with self.subTest(source=source, filename=name):
                    self.assertIn(name, allowed)

    @unittest.skipUnless((ROOT / "build/book/plain_raw.txt").is_file(), "requires tools/extract.sh")
    def test_examples_on_the_exact_printed_pages(self):
        sys.path.insert(0, str(ROOT / "tools"))
        self.addCleanup(sys.path.pop, 0)
        from book_source import book_file
        from book_text import pages

        wanted = {page for page, _, _ in EXAMPLES}
        book = {page: " ".join(re.sub(r"[-\u00ad]\n", "", text).split())
                for page, _, text in pages(book_file("plain_raw.txt")) if page in wanted}
        for page, _, phrase in EXAMPLES:
            with self.subTest(page=page, phrase=phrase):
                self.assertIn(phrase, book[page], f"Check printed p. {page} for {phrase!r}")
