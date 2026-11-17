#!/usr/bin/env bash
# usage: render_page.sh <book page> [...]   Renders BOOK pages (PDF page = book page + 1) to PNG, prints the paths.
set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
PDF="$ROOT/source/praktine_lietuviu_kalbos_gramatika.pdf"; OUT="$ROOT/build/img"; mkdir -p "$OUT"
for bp in "$@"; do
  case "$bp" in (*[!0-9]*|'') echo "not a page number: $bp" >&2; exit 2;; esac
  f="$OUT/book-p$bp.png"
  [ -s "$f" ] || { pdftoppm -f $((bp + 1)) -l $((bp + 1)) -png -r 110 -singlefile "$PDF" "$OUT/.tmp-$bp"; mv "$OUT/.tmp-$bp.png" "$f"; }
  echo "$f"
done
