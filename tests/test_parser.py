import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.lexer import Lexer
from src.parser import Parser, ParseError
from src.ast_nodes import *


def parse(source):
    tokens = Lexer(source).tokenize()
    return Parser(tokens).parse()


def test_arithmetic():
    ast = parse("print(4 - 2 * 2);")
    assert isinstance(ast, Program)
    stmt = ast.statements[0]
    assert isinstance(stmt, PrintStatement)
    expr = stmt.expression
    assert isinstance(expr, BinaryOp) and expr.op == '-'
    print("[PASS] test_arithmetic")


def test_assignment():
    ast = parse("x = 10;")
    stmt = ast.statements[0]
    assert isinstance(stmt, Assignment)
    assert stmt.name == 'x'
    assert isinstance(stmt.value, NumberLiteral) and stmt.value.value == 10
    print("[PASS] test_assignment")


def test_if_else():
    ast = parse("if (x > 5) { print(1); } else { print(0); }")
    stmt = ast.statements[0]
    assert isinstance(stmt, IfStatement)
    assert stmt.else_block is not None
    print("[PASS] test_if_else")


def test_while():
    ast = parse("while (x > 0) { x = x - 1; }")
    stmt = ast.statements[0]
    assert isinstance(stmt, WhileStatement)
    assert isinstance(stmt.condition, BinaryOp) and stmt.condition.op == '>'
    print("[PASS] test_while")


def test_function():
    ast = parse("func add(a, b) { return a + b; }")
    stmt = ast.statements[0]
    assert isinstance(stmt, FunctionDecl)
    assert stmt.name == 'add'
    assert stmt.params == ['a', 'b']
    print("[PASS] test_function")


def test_function_call():
    ast = parse("print(add(3, 4));")
    stmt = ast.statements[0]
    assert isinstance(stmt, PrintStatement)
    call = stmt.expression
    assert isinstance(call, FunctionCall)
    assert call.name == 'add'
    assert len(call.arguments) == 2
    print("[PASS] test_function_call")


def test_precedence():
    ast = parse("print(2 + 3 * 4);")
    expr = ast.statements[0].expression
    assert isinstance(expr, BinaryOp) and expr.op == '+'
    assert isinstance(expr.right, BinaryOp) and expr.right.op == '*'
    print("[PASS] test_precedence")


def test_unary():
    ast = parse("print(-5);")
    expr = ast.statements[0].expression
    assert isinstance(expr, UnaryOp) and expr.op == '-'
    print("[PASS] test_unary")


def test_parse_error():
    try:
        parse("print(;")
        assert False, "Should have raised ParseError"
    except ParseError:
        pass
    print("[PASS] test_parse_error")


if __name__ == '__main__':
    test_arithmetic()
    test_assignment()
    test_if_else()
    test_while()
    test_function()
    test_function_call()
    test_precedence()
    test_unary()
    test_parse_error()
    print("\nAll parser tests passed!")
