# Grammar Specification

## EBNF Grammar for the Mini-Language

```ebnf
program       → statement* EOF

statement     → func_decl
              | if_stmt
              | while_stmt
              | print_stmt
              | return_stmt
              | let_stmt
              | assignment
              | expr_stmt

block         → '{' statement* '}'

func_decl     → 'func' IDENTIFIER '(' params? ')' block
params        → IDENTIFIER (',' IDENTIFIER)*

if_stmt       → 'if' '(' expression ')' block ('else' block)?
while_stmt    → 'while' '(' expression ')' block
print_stmt    → 'print' '(' expression ')' ';'
return_stmt   → 'return' expression? ';'
let_stmt      → 'let' IDENTIFIER '=' expression ';'
assignment    → IDENTIFIER '=' expression ';'
expr_stmt     → expression ';'

expression    → logic_or
logic_or      → logic_and ('||' logic_and)*
logic_and     → comparison ('&&' comparison)*
comparison    → addition (('>' | '<' | '>=' | '<=' | '==' | '!=') addition)*
addition      → multiplication (('+' | '-') multiplication)*
multiplication→ unary (('*' | '/' | '%') unary)*
unary         → ('-' | '!') unary | call
call          → primary ('(' arguments? ')')?
arguments     → expression (',' expression)*
primary       → NUMBER | IDENTIFIER | 'true' | 'false' | '(' expression ')'
```

## Operator Precedence (lowest to highest)

| Precedence | Operators       | Associativity |
|------------|-----------------|---------------|
| 1          | `\|\|`          | Left          |
| 2          | `&&`            | Left          |
| 3          | `== !=`         | Left          |
| 4          | `> < >= <=`     | Left          |
| 5          | `+ -`           | Left          |
| 6          | `* / %`         | Left          |
| 7          | `- !` (unary)   | Right         |
| 8          | `()` (call)     | Left          |

## Token Types

| Category     | Tokens                                          |
|-------------|--------------------------------------------------|
| Literals    | `NUMBER` (int/float), `IDENTIFIER`, `true`, `false` |
| Arithmetic  | `+` `-` `*` `/` `%`                              |
| Comparison  | `>` `<` `>=` `<=` `==` `!=`                      |
| Logical     | `&&` `\|\|` `!`                                  |
| Assignment  | `=`                                               |
| Delimiters  | `(` `)` `{` `}` `;` `,`                          |
| Keywords    | `if` `else` `while` `func` `return` `print` `let`|
| Comments    | `// line comment` `/* block comment */`           |
