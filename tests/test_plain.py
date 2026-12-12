from pathlib import Path

import pytest

from lectr.errors import BookError
from lectr.readers import read_book
from lectr.readers.plain import decode_text


def test_txt_splits_on_chapter_headings(tmp_path: Path) -> None:
    path = tmp_path / "moby.txt"
    path.write_text(
        "Call me reader.\n\nCHAPTER I. Loomings\n\nIt was\nwet.\n\nChapter 2\n\nDry now.\n",
        encoding="utf-8",
    )
    book = read_book(path)
    assert (book.title, book.author) == ("moby", "Unknown")
    assert [(c.title, c.text) for c in book.chapters] == [
        ("Front Matter", "Call me reader."),
        ("CHAPTER I. Loomings", "It was wet."),
        ("Chapter 2", "Dry now."),
    ]


def test_txt_prose_starting_with_chapter_words_is_not_a_heading(tmp_path: Path) -> None:
    path = tmp_path / "notes.txt"
    path.write_text("Part of the problem was rain.\nChapter 3 was the best one.\n")
    book = read_book(path)
    assert [c.title for c in book.chapters] == ["notes"]


def test_txt_windows_1252_is_decoded(tmp_path: Path) -> None:
    path = tmp_path / "cafe.txt"
    path.write_bytes("Café society — fine.".encode("cp1252"))
    assert read_book(path).chapters[0].text == "Café society — fine."


def test_markdown_headings_become_chapters_and_markup_is_stripped(tmp_path: Path) -> None:
    path = tmp_path / "book.md"
    path.write_text(
        "# The Book\n\n## Start\n\nSome *bold* text with a [link](http://x) and `code`.\n\n"
        "![img](a.png)\n\n```\n## not a heading\n```\n\n## End\n\n- item one\n> quoted\n",
        encoding="utf-8",
    )
    book = read_book(path)
    assert book.title == "The Book"
    assert [(c.title, c.text) for c in book.chapters] == [
        ("Start", "Some bold text with a link and code."),
        ("End", "item one quoted"),
    ]


def test_unsupported_extension_lists_supported_formats(tmp_path: Path) -> None:
    path = tmp_path / "book.docx"
    path.write_text("x")
    with pytest.raises(BookError, match=r"Unsupported format '\.docx'.*\.txt"):
        read_book(path)


def test_missing_file(tmp_path: Path) -> None:
    with pytest.raises(BookError, match="File not found"):
        read_book(tmp_path / "nope.txt")


def test_book_without_text(tmp_path: Path) -> None:
    path = tmp_path / "blank.txt"
    path.write_text("  \n\n  ")
    with pytest.raises(BookError, match="No readable text"):
        read_book(path)


def test_book_without_chapter_markers_is_segmented(tmp_path: Path) -> None:  # [G1]
    path = tmp_path / "long.txt"
    path.write_text("\n\n".join(["word " * 1000] * 12))
    book = read_book(path)
    assert [c.title for c in book.chapters] == [
        "long (Part 1 of 3)",
        "long (Part 2 of 3)",
        "long (Part 3 of 3)",
    ]
    assert all(len(c.text.split()) <= 5_000 for c in book.chapters)


def test_gutenberg_header_and_licence_are_dropped(tmp_path: Path) -> None:  # [A12]
    path = tmp_path / "pg.txt"
    path.write_text(
        "The Project Gutenberg eBook of X\n\n*** START OF THE PROJECT GUTENBERG EBOOK X ***\n\n"
        "CHAPTER I.\n\nStory.\n\n*** END OF THE PROJECT GUTENBERG EBOOK X ***\n\nLicence text.\n"
    )
    assert [(c.title, c.text) for c in read_book(path).chapters] == [("CHAPTER I.", "Story.")]


def test_markdown_front_matter_setext_tables_and_title_markup(tmp_path: Path) -> None:  # [A13]
    path = tmp_path / "b.md"
    path.write_text(
        "---\ntitle: x\n---\nBook *Name*\n=========\n\n## *Chapter* [One](x)\n\n"
        "| a | b |\n|---|---|\n| c | d |\n\nSecond\n------\n\nEnd.\n"
    )
    book = read_book(path)
    assert book.title == "Book Name"
    assert [(c.title, c.text) for c in book.chapters] == [
        ("Chapter One", "a b c d"),
        ("Second", "End."),
    ]


def test_decode_text_normalizes_windows_newlines() -> None:
    assert decode_text(b"one\r\ntwo\rthree\n") == "one\ntwo\nthree\n"
