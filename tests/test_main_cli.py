# AC#3: main reads stdin by default, honors flags, trailing newline rules,
# returns 0 or 2 with stderr: main reads stdin by default or for '-', honors
# --case-sensitive/--top/--min-len/--json, ends output with newline (nothing
# for empty TSV), returns 0, and returns 2 with stderr on bad args, negative
# --top or missing file; --top 0 returns 0 with no rows.

import io
import json
import sys

import pytest

from wordfreq.cli import main


@pytest.fixture
def stdin_text(monkeypatch):
    def _set(text):
        monkeypatch.setattr(sys, "stdin", io.StringIO(text))

    return _set


def test_main_reads_stdin_by_default_returns_zero(stdin_text, capsys):
    stdin_text("hello hello world\n")
    rc = main([])
    captured = capsys.readouterr()
    assert rc == 0
    assert "hello" in captured.out


def test_main_dash_argument_reads_stdin_returns_zero(stdin_text, capsys):
    stdin_text("alpha beta alpha\n")
    rc = main(["-"])
    captured = capsys.readouterr()
    assert rc == 0
    assert "alpha" in captured.out


def test_main_case_sensitive_flag_keeps_case_distinct(stdin_text, capsys):
    stdin_text("Apple apple\n")
    rc = main(["--case-sensitive"])
    captured = capsys.readouterr()
    assert rc == 0
    assert "Apple" in captured.out
    assert "apple" in captured.out


def test_main_default_case_folding_merges_case_variants(stdin_text, capsys):
    stdin_text("Apple apple\n")
    rc = main([])
    captured = capsys.readouterr()
    assert rc == 0
    assert captured.out.count("\n") == 1


def test_main_top_flag_limits_rows_to_two(stdin_text, capsys):
    stdin_text("one one one two two three\n")
    rc = main(["--top", "2"])
    captured = capsys.readouterr()
    assert rc == 0
    rows = [line for line in captured.out.splitlines() if line.strip()]
    assert len(rows) == 2


def test_main_min_len_flag_excludes_short_words(stdin_text, capsys):
    stdin_text("a a a bb bb cat\n")
    rc = main(["--min-len", "3"])
    captured = capsys.readouterr()
    assert rc == 0
    assert "cat" in captured.out
    assert "bb" not in captured.out


def test_main_json_flag_emits_parseable_json(stdin_text, capsys):
    stdin_text("red red blue\n")
    rc = main(["--json"])
    captured = capsys.readouterr()
    assert rc == 0
    json.loads(captured.out)


def test_main_output_ends_with_newline(stdin_text, capsys):
    stdin_text("word word\n")
    rc = main([])
    captured = capsys.readouterr()
    assert rc == 0
    assert captured.out.endswith("\n")


def test_main_empty_input_prints_nothing(stdin_text, capsys):
    stdin_text("")
    rc = main([])
    captured = capsys.readouterr()
    assert rc == 0
    assert captured.out == ""


def test_main_top_zero_returns_zero_with_no_rows(stdin_text, capsys):
    stdin_text("one two three\n")
    rc = main(["--top", "0"])
    captured = capsys.readouterr()
    assert rc == 0
    rows = [line for line in captured.out.splitlines() if line.strip()]
    assert rows == []


@pytest.mark.parametrize(
    "argv",
    [
        pytest.param(["--top", "-1"], id="negative-top"),
        pytest.param(["--bogus-flag"], id="unknown-flag"),
        pytest.param(["--top", "notanumber"], id="non-integer-top"),
        pytest.param(["/nonexistent/path/to/file.txt"], id="missing-file"),
    ],
)
def test_main_bad_arguments_returns_two_with_stderr(argv, stdin_text, capsys):
    stdin_text("x y z\n")
    rc = main(argv)
    captured = capsys.readouterr()
    assert rc == 2
    assert captured.err.strip() != ""
