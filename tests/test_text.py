from lectr.book import Chapter
from lectr.readers.text import clean_text, html_to_text, split_long_chapter


def test_short_chapter_is_not_split() -> None:
    chapter = Chapter("One", "a b c")
    assert split_long_chapter(chapter, max_words=3) == [chapter]


def test_long_chapter_splits_into_equal_parts() -> None:  # [G1]
    sizes = [
        [len(part.text.split()) for part in split_long_chapter(Chapter("T", "w " * words))]
        for words in (5_004, 10_001, 23_456)
    ]
    assert sizes == [[2_500, 2_504], [3_300, 3_400, 3_301], [4_700, 4_700, 4_700, 4_700, 4_656]]


def test_parts_never_exceed_the_limit() -> None:
    for words in (5_001, 9_999, 14_999, 100_000):
        parts = split_long_chapter(Chapter("T", "w " * words))
        assert max(len(part.text.split()) for part in parts) <= 5_000
        assert sum(len(part.text.split()) for part in parts) == words


def test_parts_keep_paragraphs_and_are_titled_part_i_of_n() -> None:
    chapter = Chapter("One", "a b\n\nc d\n\ne f")
    assert split_long_chapter(chapter, max_words=4) == [
        Chapter("One (Part 1 of 2)", "a b\n\nc"),
        Chapter("One (Part 2 of 2)", "d\n\ne f"),
    ]


def test_clean_text_collapses_whitespace_inside_paragraphs() -> None:
    assert clean_text("Hello   world\nagain.\n\n\n  Next   para. ") == (
        "Hello world again.\n\nNext para."
    )


def test_clean_text_joins_line_break_hyphenation() -> None:
    assert clean_text("a dark and stor-\nmy night") == "a dark and stormy night"


def test_clean_text_keeps_real_hyphens() -> None:
    assert clean_text("well-known facts") == "well-known facts"


def test_clean_text_of_blank_input_is_empty() -> None:
    assert clean_text(" \n\n \t") == ""


def test_html_to_text_keeps_paragraphs_and_skips_head_script_style() -> None:
    html = (
        "<html><head><title>T</title><style>p{}</style></head><body>"
        "<h1>Chapter  One</h1><p>First.</p><script>x()</script>"
        "<p>Second &amp; last.</p></body></html>"
    )
    result = html_to_text(html)
    assert result.text == "Chapter One\n\nFirst.\n\nSecond & last."
    assert result.first_heading == "Chapter One"


def test_html_to_text_drops_footnote_markers_but_keeps_other_superscripts() -> None:
    html = '<p>Fact<sup>12</sup> and x<sup>th</sup>.<a epub:type="noteref" href="#n1">[1]</a></p>'
    assert html_to_text(html).text == "Fact and xth."


def test_html_to_text_line_break_starts_new_paragraph() -> None:
    assert html_to_text("<p>one<br/>two</p>").text == "one\n\ntwo"


def test_html_to_text_without_heading() -> None:
    assert html_to_text("<p>Hi</p>").first_heading is None
