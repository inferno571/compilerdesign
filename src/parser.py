from .tokens import Token, TokenType
from .ast_nodes import *


class ParseError(Exception):
    def __init__(self, message, token=None):
        self.token = token
        loc = f"[Line {token.line}, Col {token.column}] " if token else ""
        super().__init__(f"{loc}Parse Error: {message}")


class Parser:
    def __init__(self, tokens: list[Token]):
        self.tokens = tokens
        self.pos = 0

    def current(self) -> Token:
        return self.tokens[self.pos]

    def previous(self) -> Token:
        return self.tokens[self.pos - 1]

    def at_end(self) -> bool:
        return self.current().type == TokenType.EOF

    def check(self, *types: TokenType) -> bool:
        return not self.at_end() and self.current().type in types

    def advance(self) -> Token:
        tok = self.current()
        if not self.at_end():
            self.pos += 1
        return tok

    def match(self, *types: TokenType) -> Token | None:
        if self.check(*types):
            return self.advance()
        return None

    def expect(self, type: TokenType, message: str) -> Token:
        if self.check(type):
            return self.advance()
        raise ParseError(message, self.current())

    def parse(self) -> Program:
        stmts = []
        while not self.at_end():
            stmts.append(self.statement())
        return Program(statements=stmts)

    def statement(self):
        if self.check(TokenType.FUNC):
            return self.func_decl()
        if self.check(TokenType.IF):
            return self.if_stmt()
        if self.check(TokenType.WHILE):
            return self.while_stmt()
        if self.check(TokenType.PRINT):
            return self.print_stmt()
        if self.check(TokenType.RETURN):
            return self.return_stmt()
        if self.check(TokenType.LET):
            return self.let_stmt()
        if self.check(TokenType.LBRACE):
            return self.block()
        return self.assignment_or_expr()

    def block(self) -> Block:
        tok = self.expect(TokenType.LBRACE, "Expected '{'")
        stmts = []
        while not self.check(TokenType.RBRACE) and not self.at_end():
            stmts.append(self.statement())
        self.expect(TokenType.RBRACE, "Expected '}'")
        return Block(statements=stmts, line=tok.line, column=tok.column)

    def func_decl(self):
        tok = self.advance()
        name_tok = self.expect(TokenType.IDENTIFIER, "Expected function name")
        self.expect(TokenType.LPAREN, "Expected '(' after function name")
        params = []
        if not self.check(TokenType.RPAREN):
            params.append(self.expect(TokenType.IDENTIFIER, "Expected parameter name").value)
            while self.match(TokenType.COMMA):
                params.append(self.expect(TokenType.IDENTIFIER, "Expected parameter name").value)
        self.expect(TokenType.RPAREN, "Expected ')' after parameters")
        body = self.block()
        return FunctionDecl(name=name_tok.value, params=params, body=body,
                            line=tok.line, column=tok.column)

    def if_stmt(self):
        tok = self.advance()
        self.expect(TokenType.LPAREN, "Expected '(' after 'if'")
        cond = self.expression()
        self.expect(TokenType.RPAREN, "Expected ')' after condition")
        then_b = self.block()
        else_b = None
        if self.match(TokenType.ELSE):
            else_b = self.block()
        return IfStatement(condition=cond, then_block=then_b, else_block=else_b,
                           line=tok.line, column=tok.column)

    def while_stmt(self):
        tok = self.advance()
        self.expect(TokenType.LPAREN, "Expected '(' after 'while'")
        cond = self.expression()
        self.expect(TokenType.RPAREN, "Expected ')' after condition")
        body = self.block()
        return WhileStatement(condition=cond, body=body, line=tok.line, column=tok.column)

    def print_stmt(self):
        tok = self.advance()
        self.expect(TokenType.LPAREN, "Expected '(' after 'print'")
        expr = self.expression()
        self.expect(TokenType.RPAREN, "Expected ')' after expression")
        self.expect(TokenType.SEMICOLON, "Expected ';' after print statement")
        return PrintStatement(expression=expr, line=tok.line, column=tok.column)

    def return_stmt(self):
        tok = self.advance()
        expr = None
        if not self.check(TokenType.SEMICOLON):
            expr = self.expression()
        self.expect(TokenType.SEMICOLON, "Expected ';' after return")
        return ReturnStatement(expression=expr, line=tok.line, column=tok.column)

    def let_stmt(self):
        tok = self.advance()
        name_tok = self.expect(TokenType.IDENTIFIER, "Expected variable name after 'let'")
        self.expect(TokenType.EQUAL, "Expected '=' in let statement")
        value = self.expression()
        self.expect(TokenType.SEMICOLON, "Expected ';' after let statement")
        return Assignment(name=name_tok.value, value=value,
                          line=tok.line, column=tok.column)

    def assignment_or_expr(self):
        if (self.check(TokenType.IDENTIFIER)
                and self.pos + 1 < len(self.tokens)
                and self.tokens[self.pos + 1].type == TokenType.EQUAL):
            name_tok = self.advance()
            self.advance()
            value = self.expression()
            self.expect(TokenType.SEMICOLON, "Expected ';' after assignment")
            return Assignment(name=name_tok.value, value=value,
                              line=name_tok.line, column=name_tok.column)

        expr = self.expression()
        self.expect(TokenType.SEMICOLON, "Expected ';' after expression")
        return expr

    def expression(self):
        return self.logic_or()

    def logic_or(self):
        node = self.logic_and()
        while self.match(TokenType.OR):
            op_tok = self.previous()
            right = self.logic_and()
            node = BinaryOp(op='||', left=node, right=right,
                            line=op_tok.line, column=op_tok.column)
        return node

    def logic_and(self):
        node = self.comparison()
        while self.match(TokenType.AND):
            op_tok = self.previous()
            right = self.comparison()
            node = BinaryOp(op='&&', left=node, right=right,
                            line=op_tok.line, column=op_tok.column)
        return node

    def comparison(self):
        node = self.addition()
        cmp_types = (TokenType.GREATER, TokenType.LESS,
                     TokenType.GREATER_EQUAL, TokenType.LESS_EQUAL,
                     TokenType.EQUAL_EQUAL, TokenType.BANG_EQUAL)
        while self.match(*cmp_types):
            op_tok = self.previous()
            right = self.addition()
            node = BinaryOp(op=op_tok.value, left=node, right=right,
                            line=op_tok.line, column=op_tok.column)
        return node

    def addition(self):
        node = self.multiplication()
        while self.match(TokenType.PLUS, TokenType.MINUS):
            op_tok = self.previous()
            right = self.multiplication()
            node = BinaryOp(op=op_tok.value, left=node, right=right,
                            line=op_tok.line, column=op_tok.column)
        return node

    def multiplication(self):
        node = self.unary()
        while self.match(TokenType.STAR, TokenType.SLASH, TokenType.PERCENT):
            op_tok = self.previous()
            right = self.unary()
            node = BinaryOp(op=op_tok.value, left=node, right=right,
                            line=op_tok.line, column=op_tok.column)
        return node

    def unary(self):
        if self.match(TokenType.MINUS, TokenType.BANG):
            op_tok = self.previous()
            operand = self.unary()
            return UnaryOp(op=op_tok.value, operand=operand,
                           line=op_tok.line, column=op_tok.column)
        return self.call()

    def call(self):
        node = self.primary()
        if isinstance(node, Identifier) and self.match(TokenType.LPAREN):
            args = []
            if not self.check(TokenType.RPAREN):
                args.append(self.expression())
                while self.match(TokenType.COMMA):
                    args.append(self.expression())
            self.expect(TokenType.RPAREN, "Expected ')' after arguments")
            return FunctionCall(name=node.name, arguments=args,
                                line=node.line, column=node.column)
        return node

    def primary(self):
        if self.match(TokenType.NUMBER):
            tok = self.previous()
            val = float(tok.value) if '.' in tok.value else int(tok.value)
            return NumberLiteral(value=val, line=tok.line, column=tok.column)

        if self.match(TokenType.TRUE):
            tok = self.previous()
            return BoolLiteral(value=True, line=tok.line, column=tok.column)

        if self.match(TokenType.FALSE):
            tok = self.previous()
            return BoolLiteral(value=False, line=tok.line, column=tok.column)

        if self.match(TokenType.IDENTIFIER):
            tok = self.previous()
            return Identifier(name=tok.value, line=tok.line, column=tok.column)

        if self.match(TokenType.LPAREN):
            expr = self.expression()
            self.expect(TokenType.RPAREN, "Expected ')' after expression")
            return expr

        raise ParseError(f"Unexpected token: {self.current().value!r}", self.current())
