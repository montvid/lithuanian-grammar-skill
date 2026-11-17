#!/usr/bin/env bash
# Rebuild build/book/*.txt from the PDF: pdftotext, then decode the private-use accent glyphs.
set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
PDF="$ROOT/source/praktine_lietuviu_kalbos_gramatika.pdf"; B="$ROOT/build/book"; mkdir -p "$B"
pdftotext -enc UTF-8 "$PDF" "$B/raw.txt"
pdftotext -enc UTF-8 -layout "$PDF" "$B/raw_layout.txt"
python3 -I "$ROOT/tools/decode.py" "$B/raw.txt" "$B/accented.txt" "$B/plain.txt"
python3 -I "$ROOT/tools/decode.py" "$B/raw_layout.txt" "$B/accented_layout.txt" "$B/plain_layout.txt"
rm -f "$B/raw.txt" "$B/raw_layout.txt"
