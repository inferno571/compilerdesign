from .tokens import Token, TokenType, KEYWORDS


class LexerError(Exception):
    def __init__(self, message, line, column):
        self.line = line
        self.column = column
        super().__init__(f"[Line {line}, Col {column}] Lexer Error: {message}")


class Lexer:
    def __init__(self, source: str):
        self.source = source
        self.pos = 0
        self.line = 1
        self.column = 1
        self.tokens: list[Token] = []

    def peek(self) -> str | None:
        if self.pos < len(self.source):
            return self.source[self.pos]
        return None

    def peek_next(self) -> str | None:
        if self.pos + 1 < len(self.source):
            return self.source[self.pos + 1]
        return None

    def advance(self) -> str:
        ch = self.source[self.pos]
        self.pos += 1
        if ch == '\n':
            self.line += 1
            self.column = 1
        else:
            self.column += 1
        return ch

    def add_token(self, type: TokenType, value: str, line: int, column: int):
        self.tokens.append(Token(type, value, line, column))

    def skip_whitespace(self):
        while self.pos < len(self.source) and self.source[self.pos] in ' \t\r\n':
            self.advance()

    def skip_line_comment(self):
        while self.pos < len(self.source) and self.source[self.pos] != '\n':
            self.advance()

    def skip_block_comment(self):
        start_line, start_col = self.line, self.column
        self.advance()
        while self.pos < len(self.source):
            if self.source[self.pos] == '*' and self.peek_next() == '/':
                self.advance()
                self.advance()
                return
            self.advance()
        raise LexerError("Unterminated block comment", start_line, start_col)

    def read_number(self) -> Token:
        start_col = self.column
        start_pos = self.pos
        while self.pos < len(self.source) and self.source[self.pos].isdigit():
            self.advance()
        if self.pos < len(self.source) and self.source[self.pos] == '.':
            if self.pos + 1 < len(self.source) and self.source[self.pos + 1].isdigit():
                self.advance()
                while self.pos < len(self.source) and self.source[self.pos].isdigit():
                    self.advance()
        return Token(TokenType.NUMBER, self.source[start_pos:self.pos], self.line, start_col)

    def read_identifier(self) -> Token:
        start_col = self.column
        start_pos = self.pos
        while self.pos < len(self.source) and (self.source[self.pos].isalnum() or self.source[self.pos] == '_'):
            self.advance()
        value = self.source[start_pos:self.pos]
        token_type = KEYWORDS.get(value, TokenType.IDENTIFIER)
        return Token(token_type, value, self.line, start_col)

    def tokenize(self) -> list[Token]:
        SINGLE_CHARS = {
            '+': TokenType.PLUS, '-': TokenType.MINUS,
            '*': TokenType.STAR, '/': TokenType.SLASH, '%': TokenType.PERCENT,
            '>': TokenType.GREATER, '<': TokenType.LESS,
            '=': TokenType.EQUAL, '!': TokenType.BANG,
            '(': TokenType.LPAREN, ')': TokenType.RPAREN,
            '{': TokenType.LBRACE, '}': TokenType.RBRACE,
            ';': TokenType.SEMICOLON, ',': TokenType.COMMA,
        }

        while self.pos < len(self.source):
            self.skip_whitespace()
            if self.pos >= len(self.source):
                break

            ch = self.source[self.pos]
            col, line = self.column, self.line

            if ch == '/' and self.peek_next() == '/':
                self.advance(); self.advance()
                self.skip_line_comment()
                continue
            if ch == '/' and self.peek_next() == '*':
                self.advance()
                self.skip_block_comment()
                continue

            if ch.isdigit():
                self.tokens.append(self.read_number())
                continue

            if ch.isalpha() or ch == '_':
                self.tokens.append(self.read_identifier())
                continue

            two_char = {
                ('>', '='): TokenType.GREATER_EQUAL,
                ('<', '='): TokenType.LESS_EQUAL,
                ('=', '='): TokenType.EQUAL_EQUAL,
                ('!', '='): TokenType.BANG_EQUAL,
                ('&', '&'): TokenType.AND,
                ('|', '|'): TokenType.OR,
            }
            nxt = self.peek_next()
            if (ch, nxt) in two_char:
                self.advance(); self.advance()
                self.add_token(two_char[(ch, nxt)], ch + nxt, line, col)
                continue

            if ch in SINGLE_CHARS:
                self.advance()
                self.add_token(SINGLE_CHARS[ch], ch, line, col)
                continue

            raise LexerError(f"Unexpected character: {ch!r}", line, col)

        self.add_token(TokenType.EOF, '', self.line, self.column)
        return self.tokens
