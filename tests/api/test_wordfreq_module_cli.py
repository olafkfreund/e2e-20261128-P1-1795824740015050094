# Criterion (AC#3): Verify running `python -m wordfreq` as a subprocess reads stdin,
# emits TSV/JSON with a trailing newline, and exits 2 with non-empty stderr for a
# missing file or negative --top.
# Target: wordfreq/cli.py::main (driven through `python -m wordfreq`).

import subprocess
import sys

import pytest


def run_wordfreq(args, stdin_text=None, cwd=None):
    """Run `python -m wordfreq` as a real subprocess and return the result."""
    return subprocess.run(
        [sys.executable, "-m", "wordfreq", *args],
        input=stdin_text,
        capture_output=True,
        text=True,
        timeout=30,
        cwd=cwd,
    )


def test_wordfreq_module_reads_stdin_exits_zero():
    result = run_wordfreq([], stdin_text="the cat and the dog\nthe end\n")
    assert result.returncode == 0


def test_wordfreq_module_reads_stdin_output_ends_with_trailing_newline():
    result = run_wordfreq([], stdin_text="the cat and the dog\nthe end\n")
    assert result.stdout.endswith("\n")


def test_wordfreq_module_reads_stdin_emits_nonempty_stdout():
    result = run_wordfreq([], stdin_text="the cat and the dog\nthe end\n")
    assert result.stdout.strip() != ""


def test_wordfreq_module_missing_file_exits_two(tmp_path):
    missing = tmp_path / "does_not_exist.txt"
    result = run_wordfreq([str(missing)])
    assert result.returncode == 2


def test_wordfreq_module_missing_file_writes_nonempty_stderr(tmp_path):
    missing = tmp_path / "does_not_exist.txt"
    result = run_wordfreq([str(missing)])
    assert result.stderr.strip() != ""


@pytest.mark.parametrize(
    "top_args",
    [["--top", "-1"], ["--top=-1"]],
    ids=["top-separate-value", "top-equals-value"],
)
def test_wordfreq_module_negative_top_exits_two(top_args):
    result = run_wordfreq(top_args, stdin_text="the cat and the dog\n")
    assert result.returncode == 2


@pytest.mark.parametrize(
    "top_args",
    [["--top", "-1"], ["--top=-1"]],
    ids=["top-separate-value", "top-equals-value"],
)
def test_wordfreq_module_negative_top_writes_nonempty_stderr(top_args):
    result = run_wordfreq(top_args, stdin_text="the cat and the dog\n")
    assert result.stderr.strip() != ""
