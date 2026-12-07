from __future__ import annotations

import typing

import msgspec

# XXX: Disclosure: There was portions of code was written by AI due to the sheer volume
# of things that were needed. There will be an automation
# script in the future for later versions of pyoxc, likely might take a look at
# parsing the meriyah estree to build this module.
#
# - rearrangement of structure was needed in order to not have
#   to use the kw_only system (this allows for less stressful manipulations)
#
# - If an attribute or field is missing from our ESTree please throw an issue.


class ESNode(msgspec.Struct):
    """Used for detecting children when utilizing a :class:`pyoxc.Visitor`"""


class Position(msgspec.Struct):
    line: int
    column: int


class SourceLocation(msgspec.Struct):
    start: Position
    end: Position
    source: str | None = None


class Program(ESNode, tag="Program"):
    """Primary resource for building estrees from."""

    sourceType: typing.Literal["script", "module"]
    body: list[Statement]
    loc: SourceLocation | None = None
    range: tuple[int, int] | None = None
    hashbang: str | None = None


class Identifier(ESNode, tag="Identifier"):
    name: str
    loc: SourceLocation | None = None
    range: tuple[int, int] | None = None


class Literal(ESNode, tag="Literal"):
    value: str | int | float | bool | None
    loc: SourceLocation | None = None
    range: tuple[int, int] | None = None
    raw: str | None = None
    regex: dict | None = None
    bigint: str | None = None


class BinaryExpression(ESNode, tag="BinaryExpression"):
    operator: str
    left: Expression
    right: Expression
    loc: SourceLocation | None = None
    range: tuple[int, int] | None = None


class UnaryExpression(ESNode, tag="UnaryExpression"):
    operator: str
    prefix: bool
    argument: Expression
    loc: SourceLocation | None = None
    range: tuple[int, int] | None = None


class LogicalExpression(ESNode, tag="LogicalExpression"):
    operator: str
    left: Expression
    right: Expression
    loc: SourceLocation | None = None
    range: tuple[int, int] | None = None


class AssignmentExpression(ESNode, tag="AssignmentExpression"):
    operator: str
    left: Expression | Pattern
    right: Expression
    loc: SourceLocation | None = None
    range: tuple[int, int] | None = None


class UpdateExpression(ESNode, tag="UpdateExpression"):
    operator: str
    argument: Expression
    prefix: bool
    loc: SourceLocation | None = None
    range: tuple[int, int] | None = None


class MemberExpression(ESNode, tag="MemberExpression"):
    object: Expression | Super
    property: Expression | PrivateIdentifier
    computed: bool
    optional: bool = False
    loc: SourceLocation | None = None
    range: tuple[int, int] | None = None


class CallExpression(ESNode, tag="CallExpression"):
    callee: Expression | Super
    arguments: list[Expression | SpreadElement]
    optional: bool = False
    loc: SourceLocation | None = None
    range: tuple[int, int] | None = None


class NewExpression(ESNode, tag="NewExpression"):
    callee: Expression
    arguments: list[Expression | SpreadElement]
    loc: SourceLocation | None = None
    range: tuple[int, int] | None = None


class ArrayExpression(ESNode, tag="ArrayExpression"):
    elements: list[Expression | SpreadElement | None]
    loc: SourceLocation | None = None
    range: tuple[int, int] | None = None


class ObjectExpression(ESNode, tag="ObjectExpression"):
    properties: list[Property | SpreadElement]
    loc: SourceLocation | None = None
    range: tuple[int, int] | None = None


class Property(ESNode, tag="Property"):
    key: Expression | PrivateIdentifier
    value: Expression | Pattern
    kind: typing.Literal["init", "get", "set"]
    method: bool = False
    shorthand: bool = False
    computed: bool = False
    loc: SourceLocation | None = None
    range: tuple[int, int] | None = None


class SequenceExpression(ESNode, tag="SequenceExpression"):
    expressions: list[Expression]
    loc: SourceLocation | None = None
    range: tuple[int, int] | None = None


class ConditionalExpression(ESNode, tag="ConditionalExpression"):
    test: Expression
    consequent: Expression
    alternate: Expression
    loc: SourceLocation | None = None
    range: tuple[int, int] | None = None


class ThisExpression(ESNode, tag="ThisExpression"):
    loc: SourceLocation | None = None
    range: tuple[int, int] | None = None


class Super(ESNode, tag="Super"):
    loc: SourceLocation | None = None
    range: tuple[int, int] | None = None


class MetaProperty(ESNode, tag="MetaProperty"):
    meta: Identifier
    property: Identifier
    loc: SourceLocation | None = None
    range: tuple[int, int] | None = None


class SpreadElement(ESNode, tag="SpreadElement"):
    argument: Expression
    loc: SourceLocation | None = None
    range: tuple[int, int] | None = None


class ArrowFunctionExpression(ESNode, tag="ArrowFunctionExpression"):
    params: list[Pattern]
    body: BlockStatement | Expression
    expression: bool
    loc: SourceLocation | None = None
    range: tuple[int, int] | None = None
    async_: bool = False


class FunctionExpression(ESNode, tag="FunctionExpression"):
    params: list[Pattern]
    body: BlockStatement
    loc: SourceLocation | None = None
    range: tuple[int, int] | None = None
    id: Identifier | None = None
    generator: bool = False
    async_: bool = False


class FunctionDeclaration(ESNode, tag="FunctionDeclaration"):
    params: list[Pattern]
    body: BlockStatement
    loc: SourceLocation | None = None
    range: tuple[int, int] | None = None
    id: Identifier | None = None
    generator: bool = False
    async_: bool = False


class BlockStatement(ESNode, tag="BlockStatement"):
    body: list[Statement]
    loc: SourceLocation | None = None
    range: tuple[int, int] | None = None


class ExpressionStatement(ESNode, tag="ExpressionStatement"):
    expression: Expression
    loc: SourceLocation | None = None
    range: tuple[int, int] | None = None


class ReturnStatement(ESNode, tag="ReturnStatement"):
    loc: SourceLocation | None = None
    range: tuple[int, int] | None = None
    argument: Expression | None = None


class IfStatement(ESNode, tag="IfStatement"):
    test: Expression
    consequent: Statement
    alternate: Statement | None = None
    loc: SourceLocation | None = None
    range: tuple[int, int] | None = None


class VariableDeclaration(ESNode, tag="VariableDeclaration"):
    declarations: list[VariableDeclarator]
    kind: typing.Literal["var", "let", "const"]
    loc: SourceLocation | None = None
    range: tuple[int, int] | None = None


class VariableDeclarator(ESNode, tag="VariableDeclarator"):
    id: Pattern
    init: Expression | None = None
    loc: SourceLocation | None = None
    range: tuple[int, int] | None = None


class ArrayPattern(ESNode, tag="ArrayPattern"):
    elements: list[Pattern | None]
    loc: SourceLocation | None = None
    range: tuple[int, int] | None = None


class ObjectPattern(ESNode, tag="ObjectPattern"):
    properties: list[AssignmentProperty | RestElement]
    loc: SourceLocation | None = None
    range: tuple[int, int] | None = None


class AssignmentProperty(ESNode, tag="AssignmentProperty"):
    key: Expression | PrivateIdentifier
    value: Pattern
    loc: SourceLocation | None = None
    range: tuple[int, int] | None = None
    shorthand: bool = False
    computed: bool = False


class RestElement(ESNode, tag="RestElement"):
    argument: Pattern
    loc: SourceLocation | None = None
    range: tuple[int, int] | None = None


class AssignmentPattern(ESNode, tag="AssignmentPattern"):
    left: Pattern
    right: Expression
    loc: SourceLocation | None = None
    range: tuple[int, int] | None = None


class PrivateIdentifier(ESNode, tag="PrivateIdentifier"):
    name: str
    loc: SourceLocation | None = None
    range: tuple[int, int] | None = None


Expression = (
    Identifier
    | Literal
    | BinaryExpression
    | UnaryExpression
    | LogicalExpression
    | AssignmentExpression
    | UpdateExpression
    | MemberExpression
    | CallExpression
    | NewExpression
    | ArrayExpression
    | ObjectExpression
    | SequenceExpression
    | ConditionalExpression
    | ThisExpression
    | MetaProperty
    | ArrowFunctionExpression
    | FunctionExpression
)

Statement = (
    ExpressionStatement
    | BlockStatement
    | ReturnStatement
    | IfStatement
    | VariableDeclaration
    | FunctionDeclaration
)

Pattern = Identifier | ArrayPattern | ObjectPattern | RestElement | AssignmentPattern

Node = (
    ArrayExpression
    | ArrayPattern
    | ArrowFunctionExpression
    | AssignmentExpression
    | AssignmentPattern
    | AssignmentProperty
    | BinaryExpression
    | BlockStatement
    | CallExpression
    | ConditionalExpression
    | ExpressionStatement
    | FunctionDeclaration
    | FunctionExpression
    | Identifier
    | IfStatement
    | Literal
    | LogicalExpression
    | MemberExpression
    | MetaProperty
    | NewExpression
    | ObjectExpression
    | ObjectPattern
    | PrivateIdentifier
    | Program
    | Property
    | RestElement
    | ReturnStatement
    | SequenceExpression
    | SpreadElement
    | Super
    | ThisExpression
    | UnaryExpression
    | UpdateExpression
    | VariableDeclaration
    | VariableDeclarator
)

__all__ = [
    "ArrayExpression",
    "ArrayPattern",
    "ArrowFunctionExpression",
    "AssignmentExpression",
    "AssignmentPattern",
    "AssignmentProperty",
    "BinaryExpression",
    "BlockStatement",
    "CallExpression",
    "ConditionalExpression",
    "Expression",
    "ExpressionStatement",
    "FunctionDeclaration",
    "FunctionExpression",
    "Identifier",
    "IfStatement",
    "Literal",
    "LogicalExpression",
    "MemberExpression",
    "MetaProperty",
    "NewExpression",
    "Node",
    "ObjectExpression",
    "ObjectPattern",
    "Pattern",
    "Position",
    "PrivateIdentifier",
    "Program",
    "Property",
    "RestElement",
    "ReturnStatement",
    "SequenceExpression",
    "SourceLocation",
    "SpreadElement",
    "Statement",
    "Super",
    "ThisExpression",
    "UnaryExpression",
    "UpdateExpression",
    "VariableDeclaration",
    "VariableDeclarator",
]
