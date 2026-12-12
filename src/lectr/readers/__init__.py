"""Turn a book file into a Book, whatever its format."""

from collections.abc import Callable
from pathlib import Path

from lectr.book import Book, Chapter
from lectr.errors import BookError
from lectr.readers.plain import read_markdown, read_text
from lectr.readers.text import clean_text, split_long_chapter

_READERS: dict[str, Callable[[Path], Book]] = {
    ".txt": read_text,
    ".md": read_markdown,
    ".markdown": read_markdown,
}
SUPPORTED_EXTENSIONS = tuple(sorted(_READERS))


def read_book(path: Path) -> Book:
    reader = _READERS.get(path.suffix.lower())
    if reader is None:
        raise BookError(
            f"Unsupported format '{path.suffix or path.name}'. "
            f"Supported: {', '.join(SUPPORTED_EXTENSIONS)}."
        )
    if not path.is_file():
        raise BookError(f"File not found: {path}")
    book = reader(path)
    chapters = tuple(
        segment
        for number, chapter in enumerate(book.chapters, 1)
        if (text := clean_text(chapter.text))
        for segment in split_long_chapter(
            Chapter(chapter.title.strip() or f"Chapter {number}", text)
        )
    )
    if not chapters:
        raise BookError(f"No readable text found in {path.name}.")
    return Book(
        " ".join(book.title.split()) or path.stem,
        " ".join(book.author.split()) or "Unknown",
        book.cover,
        chapters,
    )
