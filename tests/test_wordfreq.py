"""Visible smoke tests for the wordfreq package."""

from __future__ import annotations

import io
import json
import subprocess
import sys
from pathlib import Path

import pytest

from wordfreq.cli import count_words, format_table, main

REPO_ROOT = Path(__file__).resolve().parents[1]


def _feed_stdin(monkeypatch: pytest.MonkeyPatch, text: str) -> None:
    monkeypatch.setattr(sys, "stdin", io.StringIO(text))


def _run_module(*args: str, stdin: str = "") -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, "-m", "wordfreq", *args],
        input=stdin,
        capture_output=True,
        text=True,
        cwd=REPO_ROOT,
        check=False,
    )


def test_count_words_basic_ranking() -> None:
    text = "Apple banana apple, cherry! Banana apple."
    assert count_words(text) == [("apple", 3), ("banana", 2), ("cherry", 1)]


def test_format_table_tsv() -> None:
    assert format_table([("apple", 3), ("banana", 2)]) == "apple\t3\nbanana\t2"


def test_format_table_empty_returns_empty_string() -> None:
    assert format_table([]) == ""


def test_cli_top_and_min_len(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    sample = tmp_path / "sample.txt"
    sample.write_text("to be or not to be that is the question", encoding="utf-8")
    rc = main([str(sample), "--min-len", "3", "--top", "2"])
    assert rc == 0
    out = capsys.readouterr().out
    assert out.strip().splitlines() == ["not\t1", "question\t1"]


# --- count_words: tie-breaking, case handling, filtering, validation ---


def test_count_words_breaks_ties_alphabetically() -> None:
    assert count_words("pear apple mango apple pear kiwi") == [
        ("apple", 2),
        ("pear", 2),
        ("kiwi", 1),
        ("mango", 1),
    ]


def test_count_words_tie_order_ignores_input_order() -> None:
    assert count_words("zeta alpha beta") == count_words("beta alpha zeta")
    assert count_words("zeta alpha beta") == [("alpha", 1), ("beta", 1), ("zeta", 1)]


def test_count_words_ignore_case_false_keeps_variants_separate() -> None:
    assert count_words("Apple apple APPLE apple", ignore_case=False) == [
        ("apple", 2),
        ("APPLE", 1),
        ("Apple", 1),
    ]


def test_count_words_ignore_case_default_merges_variants() -> None:
    assert count_words("Apple apple APPLE") == [("apple", 3)]


def test_count_words_only_matches_ascii_alphanumeric_tokens() -> None:
    assert count_words("don't café 42 x_y") == [
        ("42", 1),
        ("caf", 1),
        ("don", 1),
        ("t", 1),
        ("x", 1),
        ("y", 1),
    ]


def test_count_words_min_len_filters_short_tokens() -> None:
    assert count_words("a an the an", min_len=2) == [("an", 2), ("the", 1)]


def test_count_words_top_limits_rows() -> None:
    assert count_words("a a b b c", top=2) == [("a", 2), ("b", 2)]


def test_count_words_top_zero_returns_no_rows() -> None:
    assert count_words("a b", top=0) == []


def test_count_words_empty_text_returns_empty_list() -> None:
    assert count_words("") == []


def test_count_words_rejects_min_len_below_one() -> None:
    with pytest.raises(ValueError, match=r"^min_len must be >= 1$"):
        count_words("a", min_len=0)


def test_count_words_rejects_negative_top() -> None:
    with pytest.raises(ValueError, match=r"^top must be >= 0$"):
        count_words("a", top=-1)


# --- main: default stdin, flags, output formatting ---


def test_cli_reads_stdin_by_default(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    _feed_stdin(monkeypatch, "b a a\n")
    assert main([]) == 0
    assert capsys.readouterr().out == "a\t2\nb\t1\n"


def test_cli_dash_path_reads_stdin(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    _feed_stdin(monkeypatch, "x y y")
    assert main(["-"]) == 0
    assert capsys.readouterr().out == "y\t2\nx\t1\n"


def test_cli_tie_break_is_alphabetical(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    _feed_stdin(monkeypatch, "b a")
    assert main([]) == 0
    assert capsys.readouterr().out == "a\t1\nb\t1\n"


def test_cli_default_lowercases(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    _feed_stdin(monkeypatch, "Apple apple")
    assert main([]) == 0
    assert capsys.readouterr().out == "apple\t2\n"


def test_cli_case_sensitive_preserves_case(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    _feed_stdin(monkeypatch, "Apple apple")
    assert main(["--case-sensitive"]) == 0
    assert capsys.readouterr().out == "Apple\t1\napple\t1\n"


def test_cli_tsv_output_ends_with_single_newline(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    _feed_stdin(monkeypatch, "apple apple apple banana banana")
    assert main([]) == 0
    out = capsys.readouterr().out
    assert out == "apple\t3\nbanana\t2\n"
    assert not out.endswith("\n\n")


def test_cli_empty_tsv_output_writes_nothing(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    _feed_stdin(monkeypatch, "!!! ???")
    assert main([]) == 0
    assert capsys.readouterr().out == ""


def test_cli_json_output_is_array_with_single_trailing_newline(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    _feed_stdin(monkeypatch, "b a a")
    assert main(["--json"]) == 0
    out = capsys.readouterr().out
    assert out == '[{"word": "a", "count": 2}, {"word": "b", "count": 1}]\n'
    assert not out.endswith("\n\n")
    assert json.loads(out) == [{"word": "a", "count": 2}, {"word": "b", "count": 1}]


def test_cli_json_empty_input_prints_empty_array(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    _feed_stdin(monkeypatch, "")
    assert main(["--json"]) == 0
    assert capsys.readouterr().out == "[]\n"


def test_cli_top_zero_succeeds_with_no_rows(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    _feed_stdin(monkeypatch, "a b c")
    assert main(["--top", "0"]) == 0
    assert capsys.readouterr().out == ""


def test_cli_top_zero_json_prints_empty_array(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    _feed_stdin(monkeypatch, "a b c")
    assert main(["--top", "0", "--json"]) == 0
    assert capsys.readouterr().out == "[]\n"


# --- main: argument validation and missing-file errors ---


@pytest.mark.parametrize(
    "argv",
    [
        ["--top", "-1"],
        ["--min-len", "0"],
        ["--min-len", "-3"],
        ["--top", "abc"],
        ["--min-len", "x"],
        ["--no-such-flag"],
    ],
)
def test_cli_invalid_arguments_exit_2_with_stderr(
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
    argv: list[str],
) -> None:
    _feed_stdin(monkeypatch, "a")
    assert main(argv) == 2
    captured = capsys.readouterr()
    assert captured.err != ""
    assert captured.out == ""


def test_cli_missing_file_exits_2_with_stderr(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    missing = tmp_path / "missing.txt"
    assert main([str(missing)]) == 2
    captured = capsys.readouterr()
    assert "cannot read input" in captured.err
    assert captured.out == ""


# --- python -m wordfreq ---


def test_python_m_wordfreq_reads_stdin_and_prints_tsv() -> None:
    result = _run_module("--top", "2", stdin="b a a c c c")
    assert result.returncode == 0
    assert result.stdout == "c\t3\na\t2\n"


def test_python_m_wordfreq_json_output_has_trailing_newline() -> None:
    result = _run_module("--json", stdin="hi hi")
    assert result.returncode == 0
    assert result.stdout == '[{"word": "hi", "count": 2}]\n'


def test_python_m_wordfreq_missing_file_exits_2(tmp_path: Path) -> None:
    result = _run_module(str(tmp_path / "missing.txt"))
    assert result.returncode == 2
    assert result.stderr != ""
