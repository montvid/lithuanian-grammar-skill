"""Word boundaries in the book extracts and inline emphasis in the reference files."""
from functools import cached_property
import re
from typing import NamedTuple
import unicodedata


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


def reference_text(path):
    try:
        return path.read_text(encoding="utf-8")
    except UnicodeDecodeError as error:
        raise ValueError(f"{path}: invalid UTF-8 at byte {error.start}") from None


def optional_pages(path):
    if not path.is_file():
        return {}
    return {number: text for number, _, text in pages(path)}


def corpus_pages(directory):
    """Use raw word boundaries when available, with a per-page legacy fallback."""
    raw = optional_pages(directory / "plain_raw.txt")
    for number, _, text in pages(directory / "plain.txt"):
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
    code_end = 0
    for m in INLINE.finditer(line):
        marks, start, end = m[0], m.start(), m.end()
        if start < code_end:
            continue
        if marks.startswith('`'):
            # An unmatched backtick run is literal text. Only an equal-length
            # run closes a code span; backslashes inside code are literal.
            close = re.compile(r'(?<!`)' + marks + r'(?!`)').search(line, end)
            if close:
                code_end = close.end()
            continue
        if marks.startswith('\\'):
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


class RawBoundaries:
    """Recover a spaced run only when its complete raw words have one segmentation."""

    def __init__(self, text):
        self.words = exact_tokens(text)
        self.joined = ''.join(self.words)
        self.boundaries = {0: 0}
        offset = 0
        for i, word in enumerate(self.words, 1):
            offset += len(word)
            self.boundaries[offset] = i

    def segment(self, letters):
        result = None
        pos = self.joined.find(letters)
        while pos != -1:
            end = pos + len(letters)
            if pos in self.boundaries and end in self.boundaries:
                words = self.words[self.boundaries[pos]:self.boundaries[end]]
                if result is not None and words != result:
                    return None
                result = words
            pos = self.joined.find(letters, pos + 1)
        return result


def nearby_fragments(text):
    """Include neighbouring fragments: Poppler may print 'Va r n a tupi'."""
    pending = []
    previous_spaced = False
    for group in word_groups(text):
        spaced = len(group) > 1
        if pending:
            gap = text[pending[-1].end:group[0].start]
            if not ((previous_spaced or spaced) and gap.isspace() and '\n' not in gap):
                yield pending
                pending = []
        pending.extend(group)
        previous_spaced = spaced
    if pending:
        yield pending


def recover_words(group, raw):
    if raw is None or len(group) == 1:
        return None
    values = raw.segment(''.join(part.text for part in group))
    if values is None:
        return None
    # Raw segmentation can join printed fragments but must not cut through one.
    ends = {}
    offset = 0
    for i, part in enumerate(group):
        offset += len(part.text)
        ends[offset] = i
    result = []
    at = offset = 0
    for value in values:
        offset += len(value)
        if offset not in ends:
            return None
        last = ends[offset]
        result.append(Word(value, group[at].start, group[last].end))
        at = last + 1
    return result


def page_view(text, raw):
    """Use spaces for known word boundaries and tildes for uncertain ones."""
    pieces, starts, source = [], [], []
    offset = 0
    for group in nearby_fragments(text):
        recovered = recover_words(group, raw)
        words = recovered or group
        for i, word in enumerate(words):
            if pieces:
                pieces.append('~' if i and not recovered else ' ')
                offset += 1
            starts.append(offset)
            source.append(word)
            pieces.append(word.text)
            offset += len(word.text)
    return ''.join(pieces), starts, source


def layout_runs(layout, legacy):
    """Keep normal line wrapping, but never read across a visible column gutter.

    A line with columns ends a run of wrapped prose. Each field on that line
    is independent, even when both linear extracts serialize it the same way.
    """
    flowing = []
    for line in layout.splitlines():
        line = line.strip()
        fields = re.split(r" {2,}|\t+", line)
        # Letter-spaced emphasis can use a double space as a word boundary.
        # Only join this special case when every fragment is one letter.
        if (legacy and len(fields) > 1 and '\t' not in line and '   ' not in line
                and all(len(field.split()) >= 3 for field in fields)
                and all(len(w) == 1 and w.isalpha() for w in line.split())):
            fields = [line]
        if line and len(fields) == 1:
            flowing.append(line)
            continue
        if flowing:
            yield '\n'.join(flowing)
            flowing.clear()
        if line:
            yield from fields
    if flowing:
        yield '\n'.join(flowing)


class LayoutOrder:
    """Check that complete words can occupy one physically contiguous text run.

    The layout may insert spaces between letters. It can corroborate an order
    already attested by both linear extracts, but may never split a solid
    layout token, match a substring of one, or jump between runs.
    """

    def __init__(self, text, legacy=False):
        runs = list(layout_runs(text, legacy))
        self.exact = '\n'.join(' ' + ' '.join(exact_tokens(run)) + ' ' for run in runs)
        self.edges = bytearray([1])
        pieces = []
        for run in runs:
            for piece in phrase_words(run):
                pieces.append(piece)
                self.edges.extend(bytes(len(piece) - 1))
                self.edges.append(1)
            pieces.append('\n')
            self.edges.append(1)
        self.letters = ''.join(pieces)

    def occurrences(self, words):
        offsets = [0]
        for word in words:
            offsets.append(offsets[-1] + len(word))
        joined = ''.join(words)
        at = self.letters.find(joined)
        while at >= 0:
            if all(self.edges[at + offset] for offset in offsets):
                yield at
            at = self.letters.find(joined, at + 1)


class PhrasePage:
    """Check lexical boundaries in ordinary/raw text and order in the layout."""

    def __init__(self, number, first, text, raw_text, layout):
        self.number = number
        self.first = first
        self.text = text
        self.raw_text = raw_text
        self.layout_text = layout

    @cached_property
    def words(self):
        text = self.text if self.raw_text is None else self.raw_text
        return ' ' + ' '.join(exact_tokens(text)) + ' '

    @cached_property
    def raw(self):
        return RawBoundaries(self.raw_text) if self.raw_text is not None else None

    @cached_property
    def plain(self):
        return ' ' + page_view(self.text, self.raw)[0] + ' '

    @cached_property
    def layout(self):
        if self.layout_text is None:
            return LayoutOrder(self.text, legacy=True)
        return LayoutOrder(self.layout_text)

    def status(self, phrase):
        if phrase not in self.words:
            return 'absent'
        # Raw words and a contiguous, legible layout run are independent
        # witnesses even if plain.txt interleaves a neighbouring cell.
        if self.layout_text is not None and self.raw_text is not None and phrase in self.layout.exact:
            return 'confirmed'
        if phrase in self.plain and next(self.layout.occurrences(phrase.split()), None) is not None:
            return 'confirmed'
        return 'review'


def phrase_pages(directory):
    raw = optional_pages(directory / 'plain_raw.txt')
    layout = optional_pages(directory / 'plain_layout.txt')
    for number, first, text in pages(directory / 'plain.txt'):
        yield PhrasePage(number, first, text, raw.get(number), layout.get(number))
