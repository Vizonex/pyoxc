"""
A Python module implemented in Rust.
"""

from enum import IntEnum

__all__ = ["OxcError", "Parser", "SourceType"]

class OxcError(Exception):
    """Raised when OXC is at fault."""

class Parser:
    def __init__(
        self,
        /,
        parse_regular_expression: bool = False,
        allow_return_outside_function: bool = False,
        preserve_parens: bool = True,
        allow_v8_intrinsics: bool = False,
        enable_ident_hashes: bool = True,
        source_type: SourceType = ...,
    ) -> None: ...
    def parse_to_json(
        self, /, source_text: str, include_ts_fields: bool = False, ranges: bool = False
    ) -> str:
        """
        Parses javascript
        There is no direct parse function
        (which is handled via python to create a msgspec estree)
        """
    @property
    def source_type(self, /) -> SourceType: ...
    @source_type.setter
    def source_type(self, /, source_type: SourceType) -> None: ...

class SourceType(IntEnum):
    """
    Used for handpicking OXC SourceTypes
    Each one is derrived from a function of SourceType
    SEE: https://docs.rs/oxc_span/latest/oxc_span/struct.SourceType.html#method.mjs
    This method was chosen to limit the costliness of the setup.
    """

    Cjs = 0
    Dts = 1
    Jsx = 2
    Mjs = 3
    Script = 4
    Ts = 5
    Tsx = 6
    Unambiguous = 7
