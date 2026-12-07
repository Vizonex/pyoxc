from msgspec.json import Decoder

from .estree import Program
from .pyoxc import Parser as _Parser
from .pyoxc import SourceType


class Parser(_Parser):
    """Parses Javascript and Typescript programs as
    well as html5 and nodejs scripts."""

    __slots__ = ("_decoder",)

    def __init__(
        self,
        parse_regular_expression: bool = False,
        allow_return_outside_function: bool = False,
        preserve_parens: bool = True,
        allow_v8_intrinsics: bool = False,
        enable_ident_hashes: bool = True,
        source_type: SourceType = SourceType.Mjs,
        strict_estree:bool = False,
    ) -> None:
        """
        :param parse_regular_expression: Whether to parse regular expressions or not.
        :param allow_return_outside_function: Allow [`return`] statements outside of functions.
            By default, a return statement at the top level raises an error.
        :param preserve_parens: emits parenthesized expressions
        :param allow_v8_intrinsics: Allow V8 runtime calls in the AST.
        :param enable_ident_hashes: Precomputed hashes speed up `Ident`-keyed hash map operations in semantic analysis
            and later compilation stages, at a small cost to parsing speed.
        :param source_type: Source Type for JavaScript vs TypeScript / Script vs Module / JSX 
            defaults to MJS.
        :param strict_estree: enable strict msgspec decoding
            with the estree.
        """
        super().__init__(
            parse_regular_expression,
            allow_return_outside_function,
            preserve_parens,
            allow_v8_intrinsics,
            enable_ident_hashes,
            source_type,
        )
        self._decoder = Decoder(Program, strict=strict_estree)

    def parse_to_json(
        self, source_text: str, include_ts_fields: bool = False, ranges: bool = False
    ) -> str:
        """
        :param source_text: the source code to parse through.
        :param include_ts_fields: `true` if output should contain TS fields.
        :param ranges: Get a pair of range fields.
        """
        return super().parse_to_json(source_text, include_ts_fields, ranges)

    def parse(
        self, source_text: str, include_ts_fields: bool = False, ranges: bool = False
    ) -> Program:
        """
        :param source_text: the source code to parse through.
        :param include_ts_fields: `true` if output should contain TS fields.
        :param ranges: Get a pair of range fields.
        """
        return self._decoder.decode(
            super().parse_to_json(source_text, include_ts_fields, ranges)
        )
