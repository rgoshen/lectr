"""Plain text and Markdown readers."""

import re
from pathlib import Path

from lectr.book import Book, Chapter

_NUMBER = (
    r"(?:\d+|[ivxlcdm]+|one|two|three|four|five|six|seven|eight|nine|ten|eleven|twelve"
    r"|thirteen|fourteen|fifteen|sixteen|seventeen|eighteen|nineteen|twenty|thirty|forty"
    r"|fifty|sixty|seventy|eighty|ninety|hundred)"
    r"(?:[-\s](?:one|two|three|four|five|six|seven|eight|nine))?"
)
# A heading is a whole short line: "Chapter 12", "CHAPTER XII. Title", "Part One: Title".
# Prose such as "Chapter 3 was the best" is rejected because any text after the number
# must follow punctuation.
_DASHES = chr(0x2013) + chr(0x2014)  # en/em dash, spelled out for ruff RUF001 [G2]
_TXT_HEADING = re.compile(
    rf"^[ \t]*(?:chapter|part)[ \t]+{_NUMBER}\b[ \t]*(?:[.:{_DASHES}-][^\n]{{0,70}})?[ \t]*$",
    re.IGNORECASE | re.MULTILINE,
)
_GUTENBERG_START = re.compile(r"^\*\*\* ?START OF (?:THE|THIS) PROJECT GUTENBERG.*$", re.I | re.M)
_GUTENBERG_END = re.compile(r"^\*\*\* ?END OF (?:THE|THIS) PROJECT GUTENBERG", re.I | re.M)
_MD_FRONT_MATTER = re.compile(r"\A---[ \t]*\n.*?^(?:---|\.\.\.)[ \t]*$\n?", re.S | re.M)
_MD_SETEXT = re.compile(r"^([^\n#>\-*][^\n]*)\n(=+|-+)[ \t]*$", re.M)
_MD_TABLE_RULE = re.compile(
    r"^[ \t]*\|?[ \t]*:?-{3,}:?[ \t]*(?:\|[ \t]*:?-{3,}:?[ \t]*)*\|?[ \t]*\n", re.M
)
_MD_HEADING = re.compile(r"^(#{1,2})[ \t]+(.+?)[ \t]*#*[ \t]*$", re.MULTILINE)
_MD_FENCE = re.compile(r"^(```|~~~)[^\n]*\n.*?^\1[ \t]*$", re.MULTILINE | re.DOTALL)
_MD_RULES: tuple[tuple[re.Pattern[str], str], ...] = (
    (re.compile(r"!\[[^\]]*\]\([^)]*\)"), ""),  # images
    (re.compile(r"^[ \t]*(?:[-*_][ \t]*){3,}$", re.MULTILINE), ""),  # horizontal rules
    (re.compile(r"\[([^\]]+)\]\([^)]*\)"), r"\1"),  # links keep their text
    (re.compile(r"^#{1,6}[ \t]+", re.MULTILINE), ""),  # deeper headings
    (re.compile(r"^[ \t]*>[ \t]?", re.MULTILINE), ""),  # blockquotes
    (re.compile(r"^[ \t]*(?:[-*+]|\d+\.)[ \t]+", re.MULTILINE), ""),  # list markers
    (re.compile(r"<[^>]+>"), ""),  # inline HTML
    (re.compile(r"[ \t]*\|[ \t]*"), " "),  # table cell separators
    (re.compile(r"`([^`]*)`"), r"\1"),  # inline code
    (re.compile(r"(\*\*|__|\*|_)(\S(?:.*?\S)?)\1"), r"\2"),  # emphasis
)


def decode_text(data: bytes) -> str:
    """Decode UTF-8 or Windows-1252 and normalize newlines for heading detection."""
    try:
        text = data.decode("utf-8-sig")
    except UnicodeDecodeError:
        text = data.decode("cp1252", errors="replace")
    return text.replace("\r\n", "\n").replace("\r", "\n")


def read_text(path: Path) -> Book:
    text = _strip_gutenberg(decode_text(path.read_bytes()))
    headings = [
        (m.start(), m.end(), " ".join(m.group(0).split())) for m in _TXT_HEADING.finditer(text)
    ]
    return Book(path.stem, "", None, tuple(_split(text, headings, path.stem)))


def read_markdown(path: Path) -> Book:
    text = _MD_FRONT_MATTER.sub("", decode_text(path.read_bytes()))
    text = _MD_FENCE.sub("", text)
    # Setext headings ("Title" over ==== or ----) become ATX so one pattern finds them all.
    # This runs before table-rule removal, which would otherwise eat the ---- underline.
    text = _MD_SETEXT.sub(lambda m: ("# " if m.group(2)[0] == "=" else "## ") + m.group(1), text)
    text = _MD_TABLE_RULE.sub("", text)
    matches = list(_MD_HEADING.finditer(text))
    title = next((_strip_markdown(m.group(2)) for m in matches if m.group(1) == "#"), path.stem)
    headings = [(m.start(), m.end(), _strip_markdown(m.group(2))) for m in matches]
    chapters = [
        Chapter(chapter.title, _strip_markdown(chapter.text))
        for chapter in _split(text, headings, title)
    ]
    return Book(title, "", None, tuple(chapters))


def _strip_gutenberg(text: str) -> str:
    """Drop Project Gutenberg's header and licence, which are not part of the book."""
    start = _GUTENBERG_START.search(text)
    if start:
        text = text[start.end() :]
    end = _GUTENBERG_END.search(text)
    return text[: end.start()] if end else text


def _split(text: str, headings: list[tuple[int, int, str]], fallback_title: str) -> list[Chapter]:
    if not headings:
        return [Chapter(fallback_title, text)]
    chapters = [Chapter("Front Matter", text[: headings[0][0]])]
    for index, (_, end, title) in enumerate(headings):
        body_end = headings[index + 1][0] if index + 1 < len(headings) else len(text)
        chapters.append(Chapter(title, text[end:body_end]))
    return chapters


def _strip_markdown(text: str) -> str:
    for pattern, replacement in _MD_RULES:
        text = pattern.sub(replacement, text)
    return text
