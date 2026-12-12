"""Plain text and Markdown readers."""

import html
import re
from pathlib import Path

from lectr.book import Book, Chapter

_UNIT = r"(?:one|two|three|four|five|six|seven|eight|nine)"
_WORD_NUMBER = (
    r"(?:one|two|three|four|five|six|seven|eight|nine|ten|eleven|twelve"
    r"|thirteen|fourteen|fifteen|sixteen|seventeen|eighteen|nineteen|twenty|thirty|forty"
    r"|fifty|sixty|seventy|eighty|ninety|hundred)"
    rf"(?:[- \t]{_UNIT})?"
)
_NUMBER = (
    rf"(?:\d+|[ivxlcdm]+|{_WORD_NUMBER}"
    rf"(?:[ \t]+hundred(?:[ \t]+(?:and[ \t]+)?{_WORD_NUMBER})?)?)"
)
# Text after the number must follow punctuation, and the preceding line must be blank,
# another heading, a page break, or the start of the file.
_DASHES = chr(0x2013) + chr(0x2014)  # en/em dash, spelled out for ruff RUF001 [G2]
_TXT_HEADING = re.compile(
    rf"^[ \t\f]*(?:chapter|part)[ \t]+(?P<number>{_NUMBER})\b[ \t]*"
    rf"(?:[.:{_DASHES}-][^\n]{{0,200}})?[ \t]*$",
    re.IGNORECASE | re.MULTILINE,
)
_TXT_SCENE_BREAK = re.compile(
    r"^[ \t]*(?:(?:\*[ \t]*){3,}|(?:-[ \t]*){3,}|(?:_[ \t]*){3,}|(?:=[ \t]*){3,})$",
    re.MULTILINE,
)
_VALID_UTF8_MULTIBYTE = re.compile(
    rb"[\xC2-\xDF][\x80-\xBF]|[\xE0-\xEF][\x80-\xBF]{2}|[\xF0-\xF4][\x80-\xBF]{3}"
)
_GUTENBERG_START = re.compile(r"^\*\*\* ?START OF (?:THE|THIS) PROJECT GUTENBERG.*$", re.I | re.M)
_GUTENBERG_END = re.compile(r"^\*\*\* ?END OF (?:THE|THIS) PROJECT GUTENBERG", re.I | re.M)
_MD_FRONT_MATTER = re.compile(
    r"\A---[ \t]*\n(?=[ \t]*[A-Za-z_][\w-]*[ \t]*:).*?^(?:---|\.\.\.)[ \t]*$\n?",
    re.S | re.M,
)
_MD_COMMENT = re.compile(r"<!--.*?-->", re.DOTALL)
_MD_SETEXT = re.compile(
    r"^(?=[ \t]*\S)(?![ \t]*(?:[-+*][ \t]+|(?:[-*_][ \t]*){3,}$))"
    r"([^\n#>][^\n]*)\n(=+|-+)[ \t]*$",
    re.M,
)
_MD_TABLE_RULE = re.compile(
    r"^[ \t]*\|?[ \t]*:?-{3,}:?[ \t]*(?:\|[ \t]*:?-{3,}:?[ \t]*)*\|?[ \t]*\n", re.M
)
_MD_HEADING = re.compile(r"^ {0,3}(#{1,2})[ \t]+(.+?)[ \t]*#*[ \t]*$", re.MULTILINE)
_MD_FENCE = re.compile(
    r"^[ \t]*(?P<backticks>`{3,})[^`\n]*\n.*?^[ \t]*(?P=backticks)`*[ \t]*$"
    r"|^[ \t]*(?P<tildes>~{3,})[^\n]*\n.*?^[ \t]*(?P=tildes)~*[ \t]*$",
    re.MULTILINE | re.DOTALL,
)
_MD_CODE_SPAN = re.compile(r"`([^`]*)`")
_MD_BACKSLASH_ESCAPE = re.compile(r"\\([^\w\s])")
_MD_LIST_MARKER = re.compile(r"^([ \t]*)([-*+]|\d+\.)[ \t]+")
_MD_EMPHASIS = re.compile(r"(?<!\w)(\*\*|__|\*|_)(\S(?:(?!\n[ \t]*\n).)*?)\1(?!\w)", re.DOTALL)
_MD_RULES: tuple[tuple[re.Pattern[str], str], ...] = (
    (re.compile(r"!\[[^\]]*\]\([^)]*\)"), ""),  # images
    (re.compile(r"^[ \t]*(?:[-*_][ \t]*){3,}$", re.MULTILINE), ""),  # horizontal rules
    (re.compile(r"^[ \t]*\[[^\]]+\]:[ \t]*\S+[^\n]*$", re.MULTILINE), ""),  # link definitions
    (re.compile(r"\[([^\]]+)\]\[[^\]]*\]"), r"\1"),  # reference links keep their text
    (re.compile(r"\[\^[^\]]+\]"), ""),  # footnote markers
    (re.compile(r"\[([^\]]*)\]\([^)]*\)"), r"\1"),  # inline links keep their text
    (re.compile(r"^(?:[ \t]*>)+[ \t]?", re.MULTILINE), ""),  # blockquotes, every level
    (re.compile(r"^ {0,3}#{1,6}[ \t]+", re.MULTILINE), ""),  # deeper headings
    (re.compile(r"<!--.*?-->|</?[A-Za-z][^<>]*>", re.DOTALL), ""),  # inline HTML
    (re.compile(r"[ \t]*\|[ \t]*"), " "),  # table cell separators
)


def decode_text(data: bytes) -> str:
    """Decode UTF-16 BOM, UTF-8, or Windows-1252 and normalize newlines."""
    if data.startswith((b"\xff\xfe", b"\xfe\xff")):
        text = data.decode("utf-16")
    else:
        try:
            text = data.decode("utf-8-sig")
        except UnicodeDecodeError:
            encoding = "utf-8" if _VALID_UTF8_MULTIBYTE.search(data) else "cp1252"
            text = data.decode(encoding, errors="replace")
    return text.replace("\r\n", "\n").replace("\r", "\n")


def _text_headings(text: str) -> list[tuple[int, int, str]]:
    candidates: list[tuple[int, int, str, str]] = []
    previous_end: int | None = None
    for match in _TXT_HEADING.finditer(text):
        before = text[: match.start()]
        boundary = (
            match.start() == 0
            or before.endswith("\n\n")
            or match.group(0).lstrip(" \t").startswith("\f")
            or (previous_end is not None and text[previous_end : match.start()] == "\n")
        )
        if boundary:
            title = " ".join(match.group(0).split())
            number = " ".join(match.group("number").lower().split())
            candidates.append((match.start(), match.end(), title, number))
            previous_end = match.end()

    for count in range(3, len(candidates)):
        contents = candidates[:count]
        if any(
            len(text[contents[index][1] : contents[index + 1][0]].split()) > 5
            for index in range(count - 1)
        ):
            break
        later = {heading[3] for heading in candidates[count:]}
        if all(heading[3] in later for heading in contents):
            return [heading[:3] for heading in candidates[count:]]
    return [heading[:3] for heading in candidates]


def read_text(path: Path) -> Book:
    text = _strip_gutenberg(decode_text(path.read_bytes()))
    text = _TXT_SCENE_BREAK.sub("\n", text)
    return Book(path.stem, "", None, tuple(_split(text, _text_headings(text), path.stem)))


def read_markdown(path: Path) -> Book:
    text = _MD_FRONT_MATTER.sub("", decode_text(path.read_bytes()))
    text = _MD_FENCE.sub("", text)
    text = _MD_COMMENT.sub("", text)
    # Setext headings ("Title" over ==== or ----) become ATX so one pattern finds them all.
    # This runs before table-rule removal, which would otherwise eat the ---- underline.
    text = _MD_SETEXT.sub(lambda m: ("# " if m.group(2)[0] == "=" else "## ") + m.group(1), text)
    text = _MD_TABLE_RULE.sub("", text)
    matches = list(_MD_HEADING.finditer(text))
    top_titles = [
        _strip_markdown(m.group(2), allow_lists=False) for m in matches if m.group(1) == "#"
    ]
    title = top_titles[0] if len(top_titles) == 1 else path.stem
    headings = [
        (m.start(), m.end(), _strip_markdown(m.group(2), allow_lists=False)) for m in matches
    ]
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


def _strip_list_markers(text: str) -> str:
    lines: list[str] = []
    previous_blank = True
    previous_list = False
    for line in text.splitlines(keepends=True):
        match = _MD_LIST_MARKER.match(line)
        start = 0
        is_list = False
        if match is not None:
            marker = match.group(2)
            if marker[0].isdigit():
                if previous_blank or previous_list:
                    start = match.end()
                    is_list = True
            else:
                start = match.end()
                is_list = True
        lines.append(line[start:])
        previous_blank = not line.strip()
        previous_list = is_list
    return "".join(lines)


def _strip_markdown(text: str, *, allow_lists: bool = True) -> str:
    protected: list[str] = []

    def protect(match: re.Match[str]) -> str:
        protected.append(match.group(1))
        return f"\ue000{len(protected) - 1}\ue001"

    text = _MD_CODE_SPAN.sub(protect, text)
    text = _MD_BACKSLASH_ESCAPE.sub(protect, text)
    if allow_lists:
        text = _strip_list_markers(text)
    for pattern, replacement in _MD_RULES:
        text = pattern.sub(replacement, text)
    while True:
        stripped = _MD_EMPHASIS.sub(r"\2", text)
        if stripped == text:
            break
        text = stripped
    text = html.unescape(text)
    for index, value in enumerate(protected):
        text = text.replace(f"\ue000{index}\ue001", value)
    return text
