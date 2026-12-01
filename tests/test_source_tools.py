import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from unittest import skipUnless


ROOT = Path(__file__).resolve().parents[1]


def small_pdf(path, shade=0):
    """Write 12 distinguishable pages using a rectangle and a short text label."""
    pages = [5 + 2 * i for i in range(12)]
    objects = [
        b"<< /Type /Catalog /Pages 2 0 R >>",
        ("<< /Type /Pages /Count 12 /Kids [" +
         " ".join(f"{page} 0 R" for page in pages) + "] >>").encode(),
        b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>",
    ]
    for i, page in enumerate(pages):
        drawing = (f"{shade} g 3 3 {i+1} 12 re f\n"
                   f"BT /F1 8 Tf 2 19 Td (Book {i}) Tj ET\n").encode()
        objects.extend([
            f"<< /Length {len(drawing)} >>\nstream\n".encode() + drawing + b"endstream",
            (f"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 50 30] "
             f"/Resources << /Font << /F1 3 0 R >> >> /Contents {page-1} 0 R >>").encode(),
        ])
    data = bytearray(b"%PDF-1.4\n")
    offsets = []
    for i, obj in enumerate(objects, 1):
        offsets.append(len(data))
        data.extend(f"{i} 0 obj\n".encode() + obj + b"\nendobj\n")
    xref = len(data)
    data.extend(f"xref\n0 {len(objects)+1}\n0000000000 65535 f \n".encode())
    for offset in offsets:
        data.extend(f"{offset:010} 00000 n \n".encode())
    data.extend((f"trailer\n<< /Size {len(objects)+1} /Root 1 0 R >>\n"
                 f"startxref\n{xref}\n%%EOF\n").encode())
    path.write_bytes(data)


class SourceToolTests(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name)
        self.tools = self.root / "tools"
        shutil.copytree(ROOT / "tools", self.tools)
        self.pdf = self.root / "source" / "praktine_lietuviu_kalbos_gramatika.pdf"
        self.pdf.parent.mkdir()
        small_pdf(self.pdf)
        self.bin = self.root / "bin"
        self.bin.mkdir()
        self.env = dict(os.environ, PATH=str(self.bin) + os.pathsep + os.environ["PATH"])

    def command(self, args):
        return subprocess.run(args, cwd=self.root, env=self.env, text=True, capture_output=True)

    def test_only_physical_pages_receive_markers(self):
        source = self.root / "input.txt"
        for raw, count in [("pirma\f\ftrečia\f", 3), ("pirma\f\f", 2),
                           ("pirma\f\ftrečia", 3), ("\f", 1)]:
            with self.subTest(raw=raw):
                source.write_text(raw)
                outputs = [self.root / name for name in ("accented", "plain")]
                result = self.command([sys.executable, "-I", self.tools / "decode.py", source, *outputs])
                self.assertEqual(result.returncode, 0, result.stderr)
                for output in outputs:
                    self.assertEqual(output.read_text().count("=====[ PDF p."), count)
                    if "trečia" in raw:
                        self.assertIn("knygos p.2 ]=====\ntrečia", output.read_text())

    @skipUnless(shutil.which("pdftotext"), "requires Poppler pdftotext")
    def test_extract_supplies_exact_word_source_alongside_existing_outputs(self):
        result = self.command([self.tools / "extract.sh"])
        self.assertEqual(result.returncode, 0, result.stderr)
        for name in ("plain", "accented", "plain_layout", "accented_layout", "plain_raw"):
            path = self.root / "build" / "book" / (name + ".txt")
            self.assertTrue(path.is_file(), name)
            content = path.read_text()
            self.assertEqual(content.count("=====[ PDF p."), 12, name)
            self.assertIn("Book 10", content)

    @skipUnless(shutil.which("pdfinfo"), "requires Poppler pdfinfo")
    def test_fetch_publishes_only_a_complete_readable_pdf(self):
        # Substitute the remote transport. The script still writes and validates real files.
        curl = self.bin / "curl"
        curl.write_text(
            "#!/usr/bin/env python3\nimport os, shutil, sys\n"
            "args = sys.argv[1:]\n"
            "dest = args[args.index('-o' if '-o' in args else '--output') + 1]\n"
            "shutil.copyfile(os.environ['DOWNLOAD_BODY'], dest)\n"
            "sys.exit(int(os.environ['DOWNLOAD_EXIT']))\n"
        )
        curl.chmod(0o755)
        old = self.pdf.read_bytes()
        body = self.root / "response"
        self.env["DOWNLOAD_BODY"] = str(body)
        for label, data, status in [
            ("interrupted", b"%PDF-1.7\ntruncated", "18"),
            ("HTML response", b"<html>missing</html>", "0"),
            ("unreadable PDF", b"%PDF-1.7\ncorrupt\n%%EOF", "0"),
            ("readable PDF with a truncated trailer", old[:-6], "0"),
        ]:
            with self.subTest(label=label):
                body.write_bytes(data)
                self.env["DOWNLOAD_EXIT"] = status
                result = self.command([self.tools / "fetch-source.sh"])
                self.assertNotEqual(result.returncode, 0)
                self.assertEqual(self.pdf.read_bytes(), old)
                self.assertEqual(list(self.pdf.parent.iterdir()), [self.pdf])
        small_pdf(body, shade=0.7)
        self.env["DOWNLOAD_EXIT"] = "0"
        result = self.command([self.tools / "fetch-source.sh"])
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(self.pdf.read_bytes(), body.read_bytes())

    def render(self, page):
        result = self.command([self.tools / "render_page.sh", page])
        self.assertEqual(result.returncode, 0, result.stderr)
        png = Path(result.stdout.strip())
        self.assertTrue(png.read_bytes().startswith(b"\x89PNG"))
        return png

    @skipUnless(shutil.which("pdftoppm"), "requires Poppler pdftoppm")
    def test_padded_decimal_pages_render_the_requested_page(self):
        self.assertEqual(self.render("010").read_bytes(), self.render("10").read_bytes())
        self.assertEqual(self.render("09").read_bytes(), self.render("9").read_bytes())
        self.assertNotEqual(self.render("8").read_bytes(), self.render("10").read_bytes())

    @skipUnless(shutil.which("pdftoppm"), "requires Poppler pdftoppm")
    def test_out_of_range_numbers_cannot_wrap_to_a_real_page(self):
        self.render("0")
        for value in ("12", "4294967296", "18446744073709551616"):
            with self.subTest(value=value):
                result = self.command([self.tools / "render_page.sh", value])
                self.assertNotEqual(result.returncode, 0)
                self.assertEqual(result.stdout, "")

    @skipUnless(shutil.which("pdftoppm"), "requires Poppler pdftoppm")
    def test_source_replacement_invalidates_render_even_with_same_timestamp(self):
        before = self.render("0").read_bytes()
        times = self.pdf.stat()
        small_pdf(self.pdf, shade=0.7)
        os.utime(self.pdf, ns=(times.st_atime_ns, times.st_mtime_ns))
        self.assertNotEqual(self.render("0").read_bytes(), before)

    @skipUnless(shutil.which("pdftoppm"), "requires Poppler pdftoppm")
    def test_parallel_requests_publish_complete_images(self):
        # Give overlapping processes time to finish writing before any one publishes its image.
        wrapper = self.bin / "pdftoppm"
        wrapper.write_text('#!/bin/sh\n"$REAL_RENDERER" "$@" || exit $?\nsleep 0.1\n')
        wrapper.chmod(0o755)
        self.env["REAL_RENDERER"] = shutil.which("pdftoppm")
        with ThreadPoolExecutor(max_workers=5) as pool:
            results = list(pool.map(self.render, ["2"] * 5))
        self.assertEqual(len(set(results)), 1)


if __name__ == "__main__":
    unittest.main()
