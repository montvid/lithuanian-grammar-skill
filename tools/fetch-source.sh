#!/usr/bin/env bash
# Download the grammar PDF from the State Commission of the Lithuanian Language (VLKK) into source/.
# The book is not stored in this repository; fetch it, then run tools/extract.sh to rebuild build/book/.
set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
URL='https://www.vlkk.lt/media/public/file/Leidiniai/Praktin%C4%97_lietuvi%C5%B3_kalbos_gramatika_Epdf.pdf'
mkdir -p "$ROOT/source"
curl -fL --retry 3 -o "$ROOT/source/praktine_lietuviu_kalbos_gramatika.pdf" "$URL"
echo "saved: source/praktine_lietuviu_kalbos_gramatika.pdf"
