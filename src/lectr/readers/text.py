"""Text cleanup shared by every reader, and HTML-to-text for EPUB/MOBI content."""

import math
import re
import unicodedata
from html.parser import HTMLParser
from typing import NamedTuple

from lectr.book import Chapter

_HYPHEN_BREAK = re.compile(r"(\w)-\n(\w)")
_PARAGRAPH_BREAK = re.compile(r"\n[ \t]*\n")
_LIGATURES = {
    0xFB00: "ff",
    0xFB01: "fi",
    0xFB02: "fl",
    0xFB03: "ffi",
    0xFB04: "ffl",
    0xFB05: "st",
    0xFB06: "st",
}

_SKIP = frozenset({"script", "style", "head", "title"})
_SKIP_EPUB_TYPES = frozenset(
    {"noteref", "footnote", "endnote", "footnotes", "endnotes", "pagebreak"}
)
_SKIP_UNTIL_BLOCK = frozenset({"noteref", "pagebreak"})
_VOID = frozenset(
    {
        "area",
        "base",
        "br",
        "col",
        "embed",
        "hr",
        "img",
        "input",
        "link",
        "meta",
        "param",
        "source",
        "track",
        "wbr",
        "mbp:pagebreak",
    }
)
_BLOCK = frozenset(
    {
        "p",
        "div",
        "br",
        "hr",
        "li",
        "tr",
        "pre",
        "blockquote",
        "section",
        "article",
        "h1",
        "h2",
        "h3",
        "h4",
        "h5",
        "h6",
        "mbp:pagebreak",
        "td",
        "th",
        "dt",
        "dd",
        "caption",
        "figure",
        "figcaption",
        "aside",
        "header",
        "footer",
    }
)
_HEADINGS = frozenset({"h1", "h2", "h3"})
# Superscripts made only of digits/symbols are footnote markers, not words.
_NOTE_MARK = re.compile(r"[\d\s,.*†‡§()\[\]\u2013-]+")


def _join_hyphen_break(match: re.Match[str]) -> str:
    left, right = match.groups()
    separator = "" if left.isalpha() and right.isalpha() else "-"
    return f"{left}{separator}{right}"


def clean_text(text: str) -> str:
    """Normalize Unicode and whitespace into paragraphs separated by one blank line."""
    text = unicodedata.normalize("NFC", text).translate(_LIGATURES)
    text = text.replace("\r\n", "\n").replace("\r", "\n")
    text = _HYPHEN_BREAK.sub(_join_hyphen_break, text)
    paragraphs = (" ".join(p.split()) for p in _PARAGRAPH_BREAK.split(text))
    return "\n\n".join(p for p in paragraphs if p)


class HtmlText(NamedTuple):
    text: str
    first_heading: str | None


class _Extractor(HTMLParser):
    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.parts: list[str] = []
        self.first_heading: str | None = None
        self._skip_tag: str | None = None
        self._skip_depth = 0
        self._skip_until_block = False
        self._sup: list[str] | None = None
        self._heading: list[str] | None = None
        self._pre_depth = 0

    def _flush_sup(self) -> None:
        if self._sup is None:
            return
        text = "".join(self._sup)
        self._sup = None
        if not _NOTE_MARK.fullmatch(text):
            self.parts.append(text)
            if self._heading is not None:
                self._heading.append(text)

    def _stop_skipping(self) -> None:
        self._skip_tag = None
        self._skip_depth = 0
        self._skip_until_block = False

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        attributes = dict(attrs)
        epub_types = set((attributes.get("epub:type") or "").split())
        skipped_types = epub_types & _SKIP_EPUB_TYPES
        pagebreak_role = attributes.get("role") == "doc-pagebreak"
        should_skip = tag in _SKIP or bool(skipped_types) or pagebreak_role

        if self._skip_tag is not None:
            if (self._skip_tag == "head" and tag == "body") or (
                self._skip_until_block and tag in _BLOCK
            ):
                self._stop_skipping()
            else:
                if tag == self._skip_tag:
                    self._skip_depth += 1
                return

        if should_skip:
            if tag in _VOID:
                return
            self._skip_tag, self._skip_depth = tag, 1
            self._skip_until_block = bool(skipped_types & _SKIP_UNTIL_BLOCK) or pagebreak_role
            return
        if tag == "pre":
            self._pre_depth += 1
        if tag in _BLOCK or tag == "sup":
            self._flush_sup()
        if tag in _BLOCK:
            self.parts.append("\n\n")
            if self._heading is not None:
                self._heading.append(" ")
        if tag == "sup":
            self._sup = []
        if tag in _HEADINGS and self.first_heading is None:
            self._heading = []

    def handle_endtag(self, tag: str) -> None:
        if tag in _VOID:
            return
        if self._skip_tag is not None:
            if tag == self._skip_tag:
                self._skip_depth -= 1
                if self._skip_depth == 0:
                    self._stop_skipping()
            return
        if tag == "pre":
            self._pre_depth = max(0, self._pre_depth - 1)
        if tag == "sup" or tag in _BLOCK:
            self._flush_sup()
        if tag in _BLOCK:
            self.parts.append("\n\n")
            if self._heading is not None:
                self._heading.append(" ")
        if tag in _HEADINGS and self._heading is not None:
            heading = " ".join("".join(self._heading).split())
            self._heading = None
            if heading:
                self.first_heading = heading

    def handle_data(self, data: str) -> None:
        if self._skip_tag is not None:
            return
        if self._pre_depth == 0:
            data = data.replace("\r\n", " ").replace("\r", " ").replace("\n", " ")
        if self._sup is not None:
            self._sup.append(data)
            return
        if self._heading is not None:
            self._heading.append(data)
        self.parts.append(data)

    def unknown_decl(self, data: str) -> None:
        if data.startswith("CDATA["):
            self.handle_data(data.removeprefix("CDATA["))

    def close(self) -> None:
        super().close()
        self._flush_sup()


def html_to_text(html: str) -> HtmlText:
    parser = _Extractor()
    parser.feed(html)
    parser.close()
    return HtmlText(clean_text("".join(parser.parts)), parser.first_heading)


# [G1] kokoro-onnx returns a whole chapter as one in-memory array and the stdlib `wave`
# format tops out at 4 GiB (~24.8 h at 24 kHz), so no chapter is synthesized in one piece
# above ~5,000 words (roughly half an hour). Long chapters become equal-sized parts.
MAX_SEGMENT_WORDS = 5_000
_SENTENCE_END = re.compile(
    r"(?<!\bMr\.)(?<!\bMrs\.)(?<!\bMs\.)(?<!\bDr\.)(?<!\b[A-Z]\.)"
    r"(?:(?<=[.!?])|(?<=[.!?][\"')\]\u2019\u201d]))\s+"
)


def split_long_chapter(chapter: Chapter, max_words: int = MAX_SEGMENT_WORDS) -> list[Chapter]:
    total = len(chapter.text.split())
    if total <= max_words:
        return [chapter]
    grain = max(1, max_words // 50)  # pieces this small let the parts come out even
    count = math.ceil(total / (max_words - grain))  # headroom: no part passes max_words
    target = total / count
    parts: list[list[list[str]]] = [[] for _ in range(count)]  # part -> paragraphs -> pieces
    position = 0
    for paragraph in chapter.text.split("\n\n"):
        started: set[int] = set()
        for sentence in _SENTENCE_END.split(paragraph):
            words = sentence.split()
            for start in range(0, len(words), grain):
                piece = words[start : start + grain]
                # A piece belongs to the part its midpoint falls in.
                index = min(count - 1, int((position + len(piece) / 2) // target))
                if index not in started:
                    parts[index].append([])
                    started.add(index)
                parts[index][-1].append(" ".join(piece))
                position += len(piece)
    return [
        Chapter(
            f"{chapter.title} (Part {number} of {count})",
            "\n\n".join(" ".join(pieces) for pieces in paragraphs),
        )
        for number, paragraphs in enumerate(parts, 1)
    ]
