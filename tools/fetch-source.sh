#!/usr/bin/env bash
# Download the grammar PDF from the State Commission of the Lithuanian Language (VLKK) into source/.
# The book is not stored in this repository; fetch it, then run tools/extract.sh to rebuild build/book/.
set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
URL='https://www.vlkk.lt/media/public/file/Leidiniai/Praktin%C4%97_lietuvi%C5%B3_kalbos_gramatika_Epdf.pdf'
mkdir -p "$ROOT/source"
download="$(mktemp "$ROOT/source/.grammar.XXXXXXXX")"
trap 'rm -f "$download"' EXIT
trap 'exit 1' HUP INT TERM
curl -fL --retry 3 -o "$download" "$URL"
pdfinfo "$download" >/dev/null
# Poppler can recover and open a PDF whose final bytes never arrived.
if ! tail -c 1024 "$download" | LC_ALL=C awk '{gsub(/\r/, " "); if (NF) last=$NF} END {exit(last != "%%EOF")}'; then
  echo "incomplete PDF: missing end-of-file marker" >&2
  exit 1
fi
mv -f "$download" "$ROOT/source/praktine_lietuviu_kalbos_gramatika.pdf"
echo "saved: source/praktine_lietuviu_kalbos_gramatika.pdf"
