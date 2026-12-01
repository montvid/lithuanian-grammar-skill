#!/usr/bin/env bash
# Rebuild build/book/*.txt from the PDF: pdftotext, then decode the private-use accent glyphs.
set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
PDF="$ROOT/source/praktine_lietuviu_kalbos_gramatika.pdf"
B="$ROOT/build/book"
mkdir -p "$B"
work="$(mktemp -d "$B/.extract.XXXXXXXX")"
trap 'rm -rf "$work"' EXIT
trap 'exit 1' HUP INT TERM
cp "$PDF" "$work/source.pdf"
mkdir "$work/products"
pdftotext -enc UTF-8 "$work/source.pdf" "$work/default.txt"
pdftotext -enc UTF-8 -layout "$work/source.pdf" "$work/layout.txt"
pdftotext -enc UTF-8 -raw "$work/source.pdf" "$work/raw.txt"
python3 -I "$ROOT/tools/decode.py" "$work/default.txt" "$work/products/accented.txt" "$work/products/plain.txt"
python3 -I "$ROOT/tools/decode.py" "$work/layout.txt" "$work/products/accented_layout.txt" "$work/products/plain_layout.txt"
python3 -I "$ROOT/tools/decode.py" "$work/raw.txt" "$work/accented_raw.txt" "$work/products/plain_raw.txt"
python3 -I "$ROOT/tools/book_source.py" "$work"
