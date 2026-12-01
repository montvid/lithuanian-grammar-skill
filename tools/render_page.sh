#!/usr/bin/env bash
# usage: render_page.sh <book page> [...]   Renders BOOK pages (PDF page = book page + 1) to PNG, prints the paths.
set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
PDF="$ROOT/source/praktine_lietuviu_kalbos_gramatika.pdf"
OUT="$ROOT/build/img"
[ "$#" -gt 0 ] || exit 0
mkdir -p "$OUT"
work="$(mktemp -d "$OUT/.render.XXXXXXXX")"
trap 'rm -rf "$work"' EXIT
trap 'exit 1' HUP INT TERM
# Pin the same source for hashing and rendering even if a refetch replaces it.
ln -L "$PDF" "$work/source.pdf" 2>/dev/null || cp "$PDF" "$work/source.pdf"
digest="$(shasum -a 256 < "$work/source.pdf")"
cache="$OUT/${digest%% *}"
mkdir -p "$cache"
page_count="$(LC_ALL=C pdfinfo "$work/source.pdf" | awk '/^Pages:/ {print $2}')"
for bp in "$@"; do
  if [[ ! $bp =~ ^0*([1-9][0-9]*|0)$ ]]; then
    echo "not a page number: $bp" >&2
    exit 2
  fi
  bp="${BASH_REMATCH[1]}"
  if (( ${#bp} > ${#page_count} || bp >= page_count )); then
    echo "book page $bp is outside 0–$((page_count - 1))" >&2
    exit 2
  fi
  f="$cache/book-p$bp.png"
  if [ ! -s "$f" ]; then
    page=$((bp + 1))
    pdftoppm -f "$page" -l "$page" -png -r 110 -singlefile "$work/source.pdf" "$work/page"
    mv -f "$work/page.png" "$f"
  fi
  echo "$f"
done
