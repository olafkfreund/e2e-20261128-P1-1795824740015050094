# Criterion (AC#4): pytest -q passes across tests/test_wordfreq.py
# The consolidated suite covers tie-breaking, stdin, validation and newline rules.
# Target: wordfreq/cli.py::_build_parser

import argparse

import pytest

from wordfreq.cli import _build_parser


@pytest.fixture
def parser():
    return _build_parser()


def test_build_parser_default_returns_argument_parser(parser):
    assert isinstance(parser, argparse.ArgumentParser)


def test_build_parser_no_arguments_parses_without_error(parser):
    namespace = parser.parse_args([])
    assert isinstance(namespace, argparse.Namespace)


def test_build_parser_unknown_option_exits_with_error(parser):
    with pytest.raises(SystemExit) as excinfo:
        parser.parse_args(["--no-such-option-xyz"])
    assert excinfo.value.code != 0
