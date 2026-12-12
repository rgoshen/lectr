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


def test_parts_respect_quoted_sentence_ends_titles_and_initials() -> None:
    quoted = 'She said, "I do not think we should go there today at all."'
    quoted_parts = split_long_chapter(Chapter("T", " ".join([quoted] * 500)))
    assert all(part.text.endswith('."') for part in quoted_parts)

    titled = "We then met Mr. Smith at the old mill by the river today."
    titled_parts = split_long_chapter(Chapter("T", " ".join([titled] * 441)))
    assert all(part.text.endswith("today.") for part in titled_parts)

    initial = "We then met A. Smith at the old mill by the river today."
    initial_parts = split_long_chapter(Chapter("T", " ".join([initial] * 441)))
    assert all(part.text.endswith("today.") for part in initial_parts)


def test_clean_text_collapses_whitespace_inside_paragraphs() -> None:
    assert clean_text("Hello   world\nagain.\n\n\n  Next   para. ") == (
        "Hello world again.\n\nNext para."
    )


def test_clean_text_normalizes_unicode_and_expands_ligatures() -> None:
    assert clean_text("o\ufb03ce ba\ufb04e cafe\u0301") == "office baffle caf\u00e9"


def test_clean_text_joins_line_break_hyphenation() -> None:
    assert clean_text("a dark and stor-\nmy night") == "a dark and stormy night"


def test_clean_text_keeps_hyphens_in_numeric_ranges() -> None:
    assert clean_text("1914-\n1918 and pp. 10-\n20") == "1914-1918 and pp. 10-20"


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


def test_html_to_text_drops_range_and_parenthesized_footnote_markers() -> None:
    html = "<p>A<sup>1-3</sup>B<sup>[4\u20136]</sup>C<sup>(1)</sup>D<sup>2.</sup></p>"
    assert html_to_text(html).text == "ABCD"


def test_html_to_text_flushes_unclosed_and_nested_superscripts() -> None:
    assert html_to_text("<p>E = mc<sup>2</p><p>After.</p>").text == "E = mc\n\nAfter."
    assert html_to_text("<p>x<sup>th<p>Next.</p>").text == "xth\n\nNext."
    assert html_to_text("<p>x<sup>th<sup>2</sup>after</p>").text == "xthafter"


def test_html_to_text_keeps_footnote_markers_out_of_headings() -> None:
    marked = html_to_text("<h1>Chapter One<sup>1</sup></h1>")
    kept = html_to_text("<h1>Chapter x<sup>th</sup></h1>")

    assert marked == ("Chapter One", "Chapter One")
    assert kept == ("Chapter xth", "Chapter xth")


def test_html_to_text_recovers_from_unclosed_skipped_elements() -> None:
    omitted_head_end = "<html><head><title>T</title><body><p>Body text</p></body></html>"
    unclosed_noteref = '<p>Fact<a epub:type="noteref">[1]<p>After.</p>'
    void_noteref = '<p>Before<img epub:type="noteref">After</p>'

    assert html_to_text(omitted_head_end).text == "Body text"
    assert html_to_text(unclosed_noteref).text == "Fact\n\nAfter."
    assert html_to_text(void_noteref).text == "BeforeAfter"


def test_html_to_text_skips_footnote_bodies_and_keeps_following_text() -> None:
    html = '<p>Before.</p><aside epub:type="footnote"><p>1. The note.</p></aside><p>After.</p>'
    assert html_to_text(html).text == "Before.\n\nAfter."


def test_html_to_text_skips_print_page_numbers() -> None:
    inline = '<p>The dog <span epub:type="pagebreak" id="p24">24</span>ran.</p>'
    block = '<div role="doc-pagebreak">24</div><p>After.</p>'
    void = '<p>The dog <hr epub:type="pagebreak"/>ran.</p>'

    assert html_to_text(inline).text == "The dog ran."
    assert html_to_text(block).text == "After."
    assert html_to_text(void).text == "The dog ran."


def test_html_to_text_separates_multiline_headings() -> None:
    result = html_to_text("<h2>CHAPTER I<br/>THE RIVER BANK</h2>")
    assert result.first_heading == "CHAPTER I THE RIVER BANK"


def test_html_to_text_separates_table_cells_and_other_blocks() -> None:
    assert html_to_text("<tr><td>10</td><td>20</td></tr>").text == "10\n\n20"
    assert html_to_text("<dt>Term</dt><dd>Definition</dd>").text == "Term\n\nDefinition"
    html = "<figure><figcaption>Caption</figcaption></figure><aside>Aside</aside>"
    assert html_to_text(html).text == "Caption\n\nAside"


def test_html_to_text_preserves_cdata() -> None:
    html = "<pre><![CDATA[if a > b: x]]></pre><p>tail</p>"
    assert html_to_text(html).text == "if a > b: x\n\ntail"


def test_html_to_text_treats_source_newlines_as_spaces_outside_pre() -> None:
    html = "<p>The first-\nand second-class cars</p><p>The dog\n\n<b>ran</b> away.</p>"
    assert html_to_text(html).text == ("The first- and second-class cars\n\nThe dog ran away.")


def test_html_to_text_line_break_starts_new_paragraph() -> None:
    assert html_to_text("<p>one<br/>two</p>").text == "one\n\ntwo"


def test_html_to_text_without_heading() -> None:
    assert html_to_text("<p>Hi</p>").first_heading is None
