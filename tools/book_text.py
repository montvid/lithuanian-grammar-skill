"""Word boundaries in the book extracts and inline emphasis in the reference files."""
from pathlib import Path
import re
from typing import NamedTuple
import unicodedata


BOOK = Path(__file__).resolve().parents[1] / "build" / "book" / "plain.txt"
PAGE = re.compile(r"=====\[ PDF p\.\d+ \| knygos p\.(-?\d+) \]=====")
# A hyphen at a printed line break joins the two pieces. An ordinary hyphen
# inside a line remains a boundary, as do the page markers.
JOIN = r"(?:\u00ad[ \t]*(?:\n[ \t]*)?|-[ \t]*\n[ \t]*)"
TOKEN = re.compile(rf"[^\W_]+(?:{JOIN}[^\W_]+)*")
REMOVE_JOIN = re.compile(JOIN)


class Word(NamedTuple):
    text: str
    start: int
    end: int


def pages(path):
    """Yield (printed page, first plain-text line number, page contents)."""
    number, first, lines = None, 1, []
    with path.open(encoding="utf-8") as source:
        for i, line in enumerate(source, 1):
            marker = PAGE.fullmatch(line.rstrip("\r\n"))
            if marker:
                if lines:
                    yield number, first, "".join(lines)
                number, first, lines = int(marker[1]), i + 1, []
            else:
                lines.append(unicodedata.normalize("NFC", line))
    if lines:
        yield number, first, "".join(lines)


def word_groups(text):
    """Group adjacent spaced single letters, whose lexical boundaries are unknown."""
    words = [Word(REMOVE_JOIN.sub("", m[0]).lower(), *m.span()) for m in TOKEN.finditer(text)]
    i = 0
    while i < len(words):
        j = i + 1
        if len(words[i].text) == 1 and words[i].text.isalpha():
            while (j < len(words) and len(words[j].text) == 1 and words[j].text.isalpha()
                   and text[words[j-1].end:words[j].start].isspace()):
                j += 1
        yield words[i:j]
        i = j


def exact_tokens(text):
    # An unreadable run is a barrier: its neighbours cannot form a phrase.
    return [group[0].text if len(group) == 1 else "\0" for group in word_groups(text)]


def corpus_pages():
    """Use raw word boundaries when available, with a per-page legacy fallback."""
    raw_path = BOOK.with_name("plain_raw.txt")
    raw = {n: t for n, _, t in pages(raw_path)} if raw_path.is_file() else {}
    for number, _, text in pages(BOOK):
        yield exact_tokens(raw.get(number, text))


def phrase_words(phrase):
    return [word.lower() for word in re.findall(r"[^\W_]+", unicodedata.normalize("NFC", phrase))]


INLINE = re.compile(r"\\.|`+|\*+|_+")


class Opener(NamedTuple):
    mark: str
    start: int
    count: int
    length: int
    can_close: bool


def italic_spans(line):
    """Yield visible text and original positions for the outermost italic spans."""
    stack, spans, markup = [], [], set()
    code = None
    for m in INLINE.finditer(line):
        marks, start, end = m[0], m.start(), m.end()
        if marks.startswith('`'):
            if code is None or code == len(marks):
                code = len(marks) if code is None else None
            continue
        if code is not None or marks.startswith('\\'):
            continue

        mark = marks[0]
        left, right = line[start-1] if start else " ", line[end:end+1] or " "
        left_punct = unicodedata.category(left)[0] in "PS"
        right_punct = unicodedata.category(right)[0] in "PS"
        left_flanking = not right.isspace() and (not right_punct or left.isspace() or left_punct)
        right_flanking = not left.isspace() and (not left_punct or right.isspace() or right_punct)
        can_open = left_flanking and (mark == "*" or not right_flanking or left_punct)
        can_close = right_flanking and (mark == "*" or not left_flanking or right_punct)

        # A triple opener can start either an italic span containing bold text
        # or a bold span containing italics. Its closer determines which.
        remaining = len(marks)
        while can_close and remaining:
            for index in range(len(stack)-1, -1, -1):
                op = stack[index]
                if op.mark != mark:
                    continue
                # CommonMark's rule of three for delimiter runs that can both
                # open and close (notably asterisks inside a word).
                if ((can_open or op.can_close) and (op.length + len(marks)) % 3 == 0
                        and (op.length % 3 or len(marks) % 3)):
                    continue
                break
            else:
                break
            width = min(2, op.count, remaining)
            left_end, right_start = op.start + op.count, end - remaining
            markup.update(range(left_end-width, left_end))
            markup.update(range(right_start, right_start+width))
            if width == 1:
                spans.append((left_end, right_start))
            del stack[index:]
            if width < op.count:
                stack.append(op._replace(count=op.count-width))
            remaining -= width
        if can_open and remaining:
            stack.append(Opener(mark, end-remaining, remaining, len(marks), can_close))

    covered = -1
    for start, stop in sorted(spans):
        if start >= covered:
            text = "".join(line[i] for i in range(start, stop) if i not in markup)
            yield start, stop+1, text
            covered = stop+1
