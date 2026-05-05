from dataclasses import dataclass, field
from typing import Optional


@dataclass
class ASTNode:
    line: int = 0
    column: int = 0


@dataclass
class NumberLiteral(ASTNode):
    value: float = 0.0

@dataclass
class BoolLiteral(ASTNode):
    value: bool = False

@dataclass
class Identifier(ASTNode):
    name: str = ""

@dataclass
class BinaryOp(ASTNode):
    op: str = ""
    left: ASTNode = None
    right: ASTNode = None

@dataclass
class UnaryOp(ASTNode):
    op: str = ""
    operand: ASTNode = None

@dataclass
class FunctionCall(ASTNode):
    name: str = ""
    arguments: list = field(default_factory=list)


@dataclass
class Assignment(ASTNode):
    name: str = ""
    value: ASTNode = None

@dataclass
class IfStatement(ASTNode):
    condition: ASTNode = None
    then_block: ASTNode = None
    else_block: Optional[ASTNode] = None

@dataclass
class WhileStatement(ASTNode):
    condition: ASTNode = None
    body: ASTNode = None

@dataclass
class PrintStatement(ASTNode):
    expression: ASTNode = None

@dataclass
class ReturnStatement(ASTNode):
    expression: Optional[ASTNode] = None

@dataclass
class Block(ASTNode):
    statements: list = field(default_factory=list)

@dataclass
class FunctionDecl(ASTNode):
    name: str = ""
    params: list = field(default_factory=list)
    body: ASTNode = None


@dataclass
class Program(ASTNode):
    statements: list = field(default_factory=list)


def pretty_print(node: ASTNode, indent: int = 0) -> str:
    p = "  " * indent
    lines = []

    if isinstance(node, Program):
        lines.append(f"{p}Program")
        for s in node.statements:
            lines.append(pretty_print(s, indent + 1))
    elif isinstance(node, Block):
        lines.append(f"{p}Block")
        for s in node.statements:
            lines.append(pretty_print(s, indent + 1))
    elif isinstance(node, NumberLiteral):
        lines.append(f"{p}Number({node.value})")
    elif isinstance(node, BoolLiteral):
        lines.append(f"{p}Bool({node.value})")
    elif isinstance(node, Identifier):
        lines.append(f"{p}Ident({node.name})")
    elif isinstance(node, BinaryOp):
        lines.append(f"{p}BinaryOp({node.op})")
        lines.append(pretty_print(node.left, indent + 1))
        lines.append(pretty_print(node.right, indent + 1))
    elif isinstance(node, UnaryOp):
        lines.append(f"{p}UnaryOp({node.op})")
        lines.append(pretty_print(node.operand, indent + 1))
    elif isinstance(node, Assignment):
        lines.append(f"{p}Assign({node.name})")
        lines.append(pretty_print(node.value, indent + 1))
    elif isinstance(node, IfStatement):
        lines.append(f"{p}If")
        lines.append(f"{p}  Cond: {pretty_print(node.condition, 0).strip()}")
        lines.append(pretty_print(node.then_block, indent + 1))
        if node.else_block:
            lines.append(f"{p}Else")
            lines.append(pretty_print(node.else_block, indent + 1))
    elif isinstance(node, WhileStatement):
        lines.append(f"{p}While")
        lines.append(f"{p}  Cond: {pretty_print(node.condition, 0).strip()}")
        lines.append(pretty_print(node.body, indent + 1))
    elif isinstance(node, PrintStatement):
        lines.append(f"{p}Print")
        lines.append(pretty_print(node.expression, indent + 1))
    elif isinstance(node, ReturnStatement):
        lines.append(f"{p}Return")
        if node.expression:
            lines.append(pretty_print(node.expression, indent + 1))
    elif isinstance(node, FunctionDecl):
        lines.append(f"{p}FuncDecl({node.name}, params={node.params})")
        lines.append(pretty_print(node.body, indent + 1))
    elif isinstance(node, FunctionCall):
        lines.append(f"{p}Call({node.name})")
        for a in node.arguments:
            lines.append(pretty_print(a, indent + 1))
    else:
        lines.append(f"{p}Unknown({type(node).__name__})")

    return "\n".join(lines)
