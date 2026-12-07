import pyoxc
from pyoxc.estree import Program


def test_sanity_check():
    parser = pyoxc.Parser()
    assert parser.source_type == pyoxc.SourceType.Mjs


def test_parser():
    parser = pyoxc.Parser()
    program = parser.parse("1 + 2")
    assert isinstance(program, Program)
