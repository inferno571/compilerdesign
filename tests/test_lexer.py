import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.lexer import Lexer, LexerError
from src.tokens import TokenType


def test_numbers():
    tokens = Lexer("42 3.14").tokenize()
    assert tokens[0].type == TokenType.NUMBER and tokens[0].value == '42'
    assert tokens[1].type == TokenType.NUMBER and tokens[1].value == '3.14'
    print("[PASS] test_numbers")


def test_operators():
    tokens = Lexer("+ - * / >= == != && ||").tokenize()
    expected = [TokenType.PLUS, TokenType.MINUS, TokenType.STAR, TokenType.SLASH,
                TokenType.GREATER_EQUAL, TokenType.EQUAL_EQUAL, TokenType.BANG_EQUAL,
                TokenType.AND, TokenType.OR, TokenType.EOF]
    for tok, exp in zip(tokens, expected):
        assert tok.type == exp, f"Expected {exp}, got {tok.type}"
    print("[PASS] test_operators")


def test_keywords():
    tokens = Lexer("if else while print true false func return let").tokenize()
    expected = [TokenType.IF, TokenType.ELSE, TokenType.WHILE, TokenType.PRINT,
                TokenType.TRUE, TokenType.FALSE, TokenType.FUNC, TokenType.RETURN,
                TokenType.LET, TokenType.EOF]
    for tok, exp in zip(tokens, expected):
        assert tok.type == exp, f"Expected {exp}, got {tok.type}"
    print("[PASS] test_keywords")


def test_identifiers():
    tokens = Lexer("x myVar _foo bar123").tokenize()
    for i in range(4):
        assert tokens[i].type == TokenType.IDENTIFIER
    print("[PASS] test_identifiers")


def test_comments():
    tokens = Lexer("x = 5; // this is a comment\ny = 10;").tokenize()
    assert len(tokens) == 9, f"Expected 9 tokens, got {len(tokens)}"
    print("[PASS] test_comments")


def test_block_comments():
    tokens = Lexer("x /* block comment */ = 5;").tokenize()
    types = [t.type for t in tokens]
    assert TokenType.IDENTIFIER in types
    assert TokenType.EQUAL in types
    print("[PASS] test_block_comments")


def test_line_tracking():
    tokens = Lexer("x\ny\nz").tokenize()
    assert tokens[0].line == 1
    assert tokens[1].line == 2
    assert tokens[2].line == 3
    print("[PASS] test_line_tracking")


def test_lexer_error():
    try:
        Lexer("x = @;").tokenize()
        assert False, "Should have raised LexerError"
    except LexerError as e:
        assert '@' in str(e)
    print("[PASS] test_lexer_error")


if __name__ == '__main__':
    test_numbers()
    test_operators()
    test_keywords()
    test_identifiers()
    test_comments()
    test_block_comments()
    test_line_tracking()
    test_lexer_error()
    print("\nAll lexer tests passed!")
