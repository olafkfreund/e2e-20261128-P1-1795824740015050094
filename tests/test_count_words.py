# Criterion (AC#1): count_words extracts tokens, lowercases, filters by min_len,
# sorts by (-count, word), raises ValueError for min_len < 1 or top < 0.
#
# Subtask: count-words-tokenize-sort-validate
# Verify count_words extracts [A-Za-z0-9]+ tokens, lowercases by default,
# preserves case with ignore_case=False, filters by min_len, sorts by
# (-count, word), applies top, and raises the exact ValueErrors.

import pytest

from wordfreq.cli import count_words


def test_count_words_extracts_alnum_tokens_only():
    result = count_words("hello, world! foo_bar 42")

    words = {word for word, _count in result}
    assert words == {"hello", "world", "foo", "bar", "42"}


def test_count_words_lowercases_by_default():
    result = count_words("Apple apple APPLE")

    assert result == [("apple", 3)]


def test_count_words_preserves_case_when_ignore_case_false():
    result = count_words("Apple apple", ignore_case=False)

    assert sorted(result) == [("Apple", 1), ("apple", 1)]


def test_count_words_filters_tokens_shorter_than_min_len():
    result = count_words("a bb ccc", min_len=2)

    words = {word for word, _count in result}
    assert words == {"bb", "ccc"}


def test_count_words_sorts_by_count_descending():
    result = count_words("b a c c b b")

    assert result == [("b", 3), ("c", 2), ("a", 1)]


def test_count_words_breaks_count_ties_by_word_ascending():
    result = count_words("zeta alpha alpha zeta")

    assert result == [("alpha", 2), ("zeta", 2)]


def test_count_words_top_limits_to_first_n_sorted_results():
    result = count_words("b a c c b b", top=2)

    assert result == [("b", 3), ("c", 2)]


@pytest.mark.parametrize(
    "kwargs",
    [
        {"min_len": 0},
        {"min_len": -1},
        {"top": -1},
    ],
    ids=["min_len_zero", "min_len_negative", "top_negative"],
)
def test_count_words_invalid_arguments_raise_value_error(kwargs):
    with pytest.raises(ValueError):
        count_words("hello world", **kwargs)
