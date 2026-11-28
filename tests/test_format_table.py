# AC#2: format_table formats (word, count) rows as word\tcount lines separated by \n
# (no trailing newline) and returns "" for empty input.

from wordfreq.cli import format_table


def test_format_table_multiple_rows_joined_with_newline_no_trailing_newline():
    rows = [("apple", 3), ("banana", 2), ("cherry", 1)]

    assert format_table(rows) == "apple\t3\nbanana\t2\ncherry\t1"


def test_format_table_single_row_has_no_trailing_newline():
    rows = [("apple", 3)]

    assert format_table(rows) == "apple\t3"


def test_format_table_empty_input_returns_empty_string():
    assert format_table([]) == ""
