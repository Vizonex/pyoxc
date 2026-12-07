import inspect
from collections.abc import Callable

from msgspec.structs import astuple

from .estree import ESNode, Node, Program


# inspired by Cython and blib2to3's visitor style.
class Visitor:
    """
    Visits pyoxc Nodes it uses the same dispatch format as
    Cython excluding a couple of things that can be easily
    taken care of with msgspec.

    For default visitation create a `visit_ESNode` function.
    """

    __slots__ = ("dispatch_table",)

    def __init__(self) -> None:
        super().__init__()
        self.dispatch_table: dict[type[ESNode], Callable[[ESNode], None]] = {}

    def start(self, program: Program):
        for statement in program.body:
            self.visit(statement)

    def find_handler(self, node: ESNode) -> Callable[[ESNode], None]:
        cls = type(node)
        for mro_cls in inspect.getmro(cls):
            handler_method = getattr(self, "visit_" + mro_cls.__name__, None)
            if handler_method is not None:
                return handler_method

        raise RuntimeError(
            f"{self.__class__.__name__} {self!r} does not accept object: {cls.__name__}"
        )

    def visit(self, node: ESNode) -> None:
        try:
            handler_method = self.dispatch_table[type(node)]
        except KeyError:
            handler_method = self.find_handler(node)
            self.dispatch_table[type(node)] = handler_method
        handler_method(node)

    def visit_children(self, node: ESNode):
        """Visits ESNode's children."""
        for i in astuple(node):
            if isinstance(i, Node):
                self.visit(node)
