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


def test_utf16_text_is_decoded() -> None:
    assert decode_text("Chapter 2\n\nHello.".encode("utf-16")) == "Chapter 2\n\nHello."


def test_mostly_utf8_text_keeps_unicode_with_one_bad_byte() -> None:
    data = "“Hello” — café.".encode() + b"\xff"
    text = decode_text(data)
    assert text.startswith("“Hello” — café.")
    assert "â" not in text


def test_txt_heading_does_not_consume_number_word_body(tmp_path: Path) -> None:
    path = tmp_path / "body.txt"
    path.write_text("Chapter 4\nThree-no, four-men stood there.\nRest of it.")
    chapter = read_book(path).chapters[0]
    assert chapter.title == "Chapter 4"
    assert chapter.text.startswith("Three-no, four-men")


def test_txt_supports_one_hundred_and_one_hundred_one(tmp_path: Path) -> None:
    path = tmp_path / "hundreds.txt"
    path.write_text(
        "Chapter Ninety Nine\n\n99\n\nChapter One Hundred\n\n100\n\n"
        "Chapter One Hundred and One\n\n101\n\nChapter Two\n\n2"
    )
    assert [c.title for c in read_book(path).chapters] == [
        "Chapter Ninety Nine",
        "Chapter One Hundred",
        "Chapter One Hundred and One",
        "Chapter Two",
    ]


def test_txt_heading_accepts_form_feed_page_break(tmp_path: Path) -> None:
    path = tmp_path / "pages.txt"
    path.write_text("Chapter 1\n\na\n\fChapter 2\n\nb")
    assert [c.title for c in read_book(path).chapters] == ["Chapter 1", "Chapter 2"]


def test_txt_rejects_wrapped_prose_as_heading(tmp_path: Path) -> None:
    path = tmp_path / "wrapped.txt"
    path.write_text("As was shown in\nChapter 3. The rest of the men went home, and\nslept.")
    assert [c.title for c in read_book(path).chapters] == ["wrapped"]


def test_txt_folds_repeated_contents_into_front_matter(tmp_path: Path) -> None:
    path = tmp_path / "contents.txt"
    path.write_text(
        "Contents\n\nChapter 1\nChapter 2\nChapter 3\n\nPreface stays.\n\n"
        "Chapter 1\n\nOne.\n\nChapter 2\n\nTwo.\n\nChapter 3\n\nThree."
    )
    chapters = read_book(path).chapters
    assert [c.title for c in chapters] == ["Front Matter", "Chapter 1", "Chapter 2", "Chapter 3"]
    assert "Preface stays." in chapters[0].text
    assert chapters[1].text == "One."


def test_plain_text_scene_breaks_are_not_narrated(tmp_path: Path) -> None:
    path = tmp_path / "scene.txt"
    path.write_text("Chapter 1\n\na\n\n* * *\n\nb")
    chapter = read_book(path).chapters[0]
    assert "*" not in chapter.text
    assert chapter.text == "a\n\nb"


def test_txt_detects_long_chapter_title(tmp_path: Path) -> None:
    title = (
        "Chapter 2. In Which Phileas Fogg and Passepartout Accept Each Other, "
        "the One as Master, the Other as Man"
    )
    path = tmp_path / "long-title.txt"
    path.write_text(f"Chapter 1\n\nOne.\n\n{title}\n\nTwo.")
    assert [c.title for c in read_book(path).chapters] == ["Chapter 1", title]


def test_markdown_leading_horizontal_rule_is_not_front_matter(tmp_path: Path) -> None:
    path = tmp_path / "rules.md"
    path.write_text("---\n\n# One\n\nFirst chapter.\n\n---\n\n# Two\n\nSecond.")
    assert [c.title for c in read_book(path).chapters] == ["One", "Two"]


def test_markdown_requires_matching_fence_length(tmp_path: Path) -> None:
    path = tmp_path / "fences.md"
    path.write_text(
        "# Book\n\n## One\n\nBefore.\n\n````python\nx\n```\ny\n````\n\n"
        "Between.\n\n```\nhidden\n```\n\nAfter."
    )
    chapter = read_book(path).chapters[0]
    assert "Before." in chapter.text
    assert "Between." in chapter.text
    assert "After." in chapter.text
    assert "hidden" not in chapter.text


def test_markdown_inline_and_indented_fences(tmp_path: Path) -> None:
    path = tmp_path / "inline-fence.md"
    path.write_text(
        "# Book\n\n## One\n\n```inline``` stays as inline code.\n\n"
        "  ```\n  hidden indented code\n  ```\n\nTail remains."
    )
    text = read_book(path).chapters[0].text
    assert "inline" in text
    assert "Tail remains." in text
    assert "hidden indented code" not in text


def test_markdown_comments_are_removed_before_headings(tmp_path: Path) -> None:
    path = tmp_path / "comments.md"
    path.write_text("# Book\n\n## Keep\n\nGood.\n\n<!--\n## Cut chapter\n\nsecret draft\n-->")
    assert [(c.title, c.text) for c in read_book(path).chapters] == [("Keep", "Good.")]


def test_markdown_whitespace_before_rule_is_not_setext_heading(tmp_path: Path) -> None:
    path = tmp_path / "scene.md"
    path.write_text("Scene one.\n \n---\n\nScene two.")
    chapters = read_book(path).chapters
    assert len(chapters) == 1
    assert chapters[0].title == "scene"
    assert "Scene one." in chapters[0].text
    assert "Scene two." in chapters[0].text


def test_markdown_bold_setext_heading(tmp_path: Path) -> None:
    path = tmp_path / "bold-setext.md"
    path.write_text("Book\n=====\n\n**Chapter Two**\n=====\n\nText.")
    assert read_book(path).chapters[-1].title == "Chapter Two"


def test_markdown_indented_atx_heading(tmp_path: Path) -> None:
    path = tmp_path / "indented.md"
    path.write_text("a\n\n  ## Two\n\nb")
    assert [(c.title, c.text) for c in read_book(path).chapters] == [
        ("Front Matter", "a"),
        ("Two", "b"),
    ]


def test_markdown_multiple_top_headings_use_filename_title(tmp_path: Path) -> None:
    path = tmp_path / "my-book.md"
    path.write_text("---\ntitle: My Book\n---\n# Chapter 1\n\nOne.\n\n# Chapter 2\n\nTwo.")
    book = read_book(path)
    assert book.title == "my-book"
    assert [c.title for c in book.chapters] == ["Chapter 1", "Chapter 2"]


def test_markdown_literal_comparison_is_not_html(tmp_path: Path) -> None:
    path = tmp_path / "comparison.md"
    path.write_text(
        "# Book\n\n## Math\n\nIf x < 5 then stop.\n\nWhole paragraph here.\n\nAnd y > 3 is fine."
    )
    assert read_book(path).chapters[0].text == (
        "If x < 5 then stop.\n\nWhole paragraph here.\n\nAnd y > 3 is fine."
    )


def test_markdown_only_strips_real_numeric_list_items(tmp_path: Path) -> None:
    path = tmp_path / "numbers.md"
    path.write_text(
        "# Book\n\n## 3. The Return\n\nHe was born in\n1984. He died later.\n\n1. First\n2. Second"
    )
    chapter = read_book(path).chapters[0]
    assert chapter.title == "3. The Return"
    assert chapter.text == "He was born in 1984. He died later.\n\nFirst Second"


def test_markdown_preserves_word_and_math_symbols(tmp_path: Path) -> None:
    path = tmp_path / "symbols.md"
    path.write_text("# Book\n\n## Symbols\n\n5*3 and 4*2\n\nsnake_case_name file_a, file_b")
    assert read_book(path).chapters[0].text == "5*3 and 4*2\n\nsnake_case_name file_a, file_b"


def test_markdown_strips_multiline_and_nested_emphasis(tmp_path: Path) -> None:
    path = tmp_path / "emphasis.md"
    path.write_text("# Book\n\n## Emphasis\n\n*emphasis that\nwraps*\n\n***both***\n\n**a *b* c**")
    assert read_book(path).chapters[0].text == "emphasis that wraps\n\nboth\n\na b c"


def test_markdown_decodes_html_entities(tmp_path: Path) -> None:
    path = tmp_path / "entities.md"
    path.write_text("# Book\n\n## Entities\n\nTwo words&nbsp;here a&mdash;b.")
    assert read_book(path).chapters[0].text == f"Two words here a{chr(0x2014)}b."


def test_markdown_reference_links_and_footnotes(tmp_path: Path) -> None:
    path = tmp_path / "references.md"
    path.write_text(
        "# Book\n\n## References\n\nSee [the site][1] and note[^1].\n\n"
        "[![alt](img)](url)\n\n[1]: http://example.com/x"
    )
    text = read_book(path).chapters[0].text
    assert text == "See the site and note."
    assert "http" not in text
    assert "[]" not in text


def test_markdown_backslash_escapes_are_literal(tmp_path: Path) -> None:
    path = tmp_path / "escapes.md"
    path.write_text("# Book\n\n## Escapes\n\nIt\\'s 1986\\.\n\n\\*star\\*")
    assert read_book(path).chapters[0].text == "It's 1986.\n\n*star*"


def test_markdown_inline_code_is_protected(tmp_path: Path) -> None:
    path = tmp_path / "code.md"
    path.write_text("# Book\n\n## Code\n\nThe `<div>` tag and `a*b*c` and `x | y`.")
    assert read_book(path).chapters[0].text == "The <div> tag and a*b*c and x | y."


def test_markdown_nested_blockquote_markers_are_removed(tmp_path: Path) -> None:
    path = tmp_path / "quotes.md"
    path.write_text("# Book\n\n## Quotes\n\n> ### The Stack\n\n>> Nested quote")
    assert read_book(path).chapters[0].text == "The Stack\n\nNested quote"
