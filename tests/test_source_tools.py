import hashlib
import io
import json
import os
import runpy
import shutil
import subprocess
import sys
import tempfile
import time
import unittest
from concurrent.futures import ThreadPoolExecutor
from contextlib import redirect_stderr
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
        # This character spacing separates letters only in Poppler's default extract.
        spacing = "0.8 Tc " if i == 0 else ""
        drawing = (f"{shade} g 3 3 {i+1} 12 re f\n"
                   f"BT /F1 8 Tf 2 19 Td {spacing}(Book {i}) Tj ET\n").encode()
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

    def wait_for_file(self, path):
        deadline = time.monotonic() + 10
        while not path.exists():
            if time.monotonic() >= deadline:
                self.fail(f"Timed out waiting for {path.name}")
            time.sleep(0.01)

    def extract(self):
        result = self.command([self.tools / "extract.sh"])
        self.assertEqual(result.returncode, 0, result.stderr)

    def replace_pdf_labels(self):
        replacement = self.pdf.with_suffix(".new")
        replacement.write_bytes(self.pdf.read_bytes().replace(b"Book ", b"Next "))
        replacement.replace(self.pdf)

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
        self.extract()
        book = self.root / "build" / "book"
        for name in ("plain", "accented", "plain_layout", "accented_layout", "plain_raw"):
            path = book / (name + ".txt")
            self.assertTrue(path.is_file(), name)
            content = path.read_text()
            self.assertEqual(content.count("=====[ PDF p."), 12, name)
            self.assertIn("Book 10", content)
        self.assertIn("Book 0", (book / "plain_raw.txt").read_text())
        self.assertNotIn("Book 0", (book / "plain.txt").read_text())

    @skipUnless(shutil.which("pdftotext"), "requires Poppler pdftotext")
    def test_pinned_extraction_survives_rebuild_and_detects_replaced_pdf(self):
        self.extract()
        book = self.root / "build" / "book"
        manifest_path = book / "current" / "manifest.json"
        self.assertTrue(manifest_path.is_file())
        manifest = json.loads(manifest_path.read_text())
        self.assertEqual(manifest["source_sha256"], hashlib.sha256(self.pdf.read_bytes()).hexdigest())
        for name, digest in manifest["files"].items():
            self.assertEqual(hashlib.sha256((book / name).read_bytes()).hexdigest(), digest)
        directory = runpy.run_path(str(self.tools / "book_source.py"))["book_directory"]
        pinned = directory()
        self.extract()
        self.assertEqual(pinned, directory())
        self.replace_pdf_labels()
        with self.assertRaisesRegex(SystemExit, "extract.sh"):
            directory()
        self.extract()
        updated = directory()
        self.assertNotEqual(pinned, updated)
        for path in book.glob("*.txt"):
            self.assertIn("Next 10", path.read_text())
            self.assertEqual(path.read_bytes(), (updated / path.name).read_bytes())
            self.assertIn("Book 10", (pinned / path.name).read_text())
        self.pdf.unlink()
        self.assertEqual(directory(), updated)

    def test_legacy_readers_pin_flat_files_and_warn_when_a_source_is_available(self):
        book = self.root / "build" / "book"
        book.mkdir(parents=True)
        plain = book / "plain.txt"
        plain.write_text("original")
        directory = runpy.run_path(str(self.tools / "book_source.py"))["book_directory"]
        with redirect_stderr(io.StringIO()) as warning:
            pinned = directory()
        self.assertIn("provenance", warning.getvalue())
        self.pdf.unlink()
        plain.write_text("manual fixture")
        with redirect_stderr(io.StringIO()) as quiet:
            manual = directory()
        self.assertEqual(quiet.getvalue(), "")
        self.assertEqual((manual / "plain.txt").read_text(), "manual fixture")
        self.assertEqual((pinned / "plain.txt").read_text(), "original")

    @skipUnless(shutil.which("pdftotext"), "requires Poppler pdftotext")
    def test_rebuild_repairs_missing_and_truncated_managed_products(self):
        self.extract()
        directory = runpy.run_path(str(self.tools / "book_source.py"))["book_directory"]
        expected = (directory() / "plain_raw.txt").read_bytes()
        for damage in ("truncate", "remove"):
            with self.subTest(damage=damage):
                old = directory()
                raw = old / "plain_raw.txt"
                if damage == "remove":
                    raw.unlink()
                else:
                    raw.chmod(0o644)
                    raw.write_bytes(expected[:12])
                with self.assertRaisesRegex(SystemExit, "plain_raw.txt.*extract.sh"):
                    directory()
                self.extract()
                repaired = directory()
                self.assertNotEqual(repaired, old)
                self.assertEqual((repaired / "plain_raw.txt").read_bytes(), expected)
                self.extract()
                self.assertEqual(directory(), repaired)

    @skipUnless(shutil.which("pdftotext"), "requires Poppler pdftotext")
    def test_interrupted_legacy_migration_keeps_all_old_products_readable(self):
        book = self.root / "build" / "book"
        book.mkdir(parents=True)
        names = ["plain", "accented", "plain_layout", "accented_layout", "plain_raw"]
        for name in names:
            (book / (name + ".txt")).write_text(f"legacy {name}")
        probe = self.root / "interrupt_publish.py"
        probe.write_text(
            "import os, runpy, signal, sys\n"
            "from pathlib import Path\n"
            "replace = os.replace\n"
            "def interrupt(src, dst, *args, **kwargs):\n"
            "    replace(src, dst, *args, **kwargs)\n"
            "    if Path(dst).name == 'plain.txt':\n"
            "        os.kill(os.getpid(), signal.SIGTERM)\n"
            "os.replace = interrupt\n"
            "sys.argv = sys.argv[1:]\n"
            "runpy.run_path(sys.argv[0], run_name='__main__')\n"
        )
        wrapper = self.bin / "python3"
        wrapper.write_text(
            '#!/bin/sh\ncase "$2" in */book_source.py) shift; '
            'exec "$PYTHON" -I "$PROBE" "$@";; esac\nexec "$PYTHON" "$@"\n'
        )
        wrapper.chmod(0o755)
        self.env.update(PYTHON=sys.executable, PROBE=str(probe))
        interrupted = self.command([self.tools / "extract.sh"])
        self.assertNotEqual(interrupted.returncode, 0)
        for name in names:
            self.assertEqual((book / (name + ".txt")).read_text(), f"legacy {name}")
        directory = runpy.run_path(str(self.tools / "book_source.py"))["book_directory"]
        with redirect_stderr(io.StringIO()) as warning:
            pinned = directory()
        self.assertIn("provenance", warning.getvalue())
        wrapper.unlink()
        self.extract()
        for name in names:
            self.assertIn("Book 10", (book / (name + ".txt")).read_text())
            self.assertEqual((pinned / (name + ".txt")).read_text(), f"legacy {name}")

    @skipUnless(shutil.which("pdftotext"), "requires Poppler pdftotext")
    def test_delayed_old_extraction_cannot_replace_newer_source(self):
        started = self.root / "started"
        release = self.root / "release"
        wrapper = self.bin / "pdftotext"
        wrapper.write_text(
            '#!/bin/sh\nif [ -n "${DELAY_FIRST:-}" ] && [ ! -f "$STARTED" ]; then\n'
            '  touch "$STARTED"; while [ ! -e "$RELEASE" ]; do sleep 0.02; done\n'
            'fi\nexec "$REAL_EXTRACTOR" "$@"\n'
        )
        wrapper.chmod(0o755)
        self.env.update(REAL_EXTRACTOR=shutil.which("pdftotext"), STARTED=str(started),
                        RELEASE=str(release))
        with ThreadPoolExecutor(max_workers=1) as pool:
            delayed = pool.submit(subprocess.run, [self.tools / "extract.sh"],
                                  env=dict(self.env, DELAY_FIRST="1"), capture_output=True)
            try:
                self.wait_for_file(started)
                self.replace_pdf_labels()
                self.extract()
            finally:
                release.touch()
        self.assertNotEqual(delayed.result().returncode, 0)
        for path in (self.root / "build" / "book").glob("*.txt"):
            self.assertIn("Next 10", path.read_text())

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
        target = self.render("1").with_name("book-p2.png")
        reference = self.root / "reference"
        renderer = shutil.which("pdftoppm")
        subprocess.run([renderer, "-f", "3", "-l", "3", "-png", "-r", "110",
                        "-singlefile", self.pdf, reference], check=True)
        expected = reference.with_suffix(".png").read_bytes()
        started = self.root / "started"
        release = self.root / "release"
        wrapper = self.bin / "pdftoppm"
        wrapper.write_text(
            '#!/bin/sh\nfor prefix in "$@"; do :; done\n'
            'printf "\\211PNG" > "$prefix.png"\ntouch "$STARTED"\n'
            'while [ ! -f "$RELEASE" ]; do sleep 0.02; done\nexec "$REAL_RENDERER" "$@"\n'
        )
        wrapper.chmod(0o755)
        self.env.update(REAL_RENDERER=renderer, STARTED=str(started), RELEASE=str(release))

        def render_and_read():
            path = self.render("2")
            return path, path.read_bytes()

        with ThreadPoolExecutor(max_workers=5) as pool:
            requests = [pool.submit(render_and_read) for _ in range(5)]
            try:
                self.wait_for_file(started)
                self.assertFalse(target.exists(), "partial image visible at the public path")
            finally:
                release.touch()
        for request in requests:
            self.assertEqual(request.result(), (target, expected))


if __name__ == "__main__":
    unittest.main()
