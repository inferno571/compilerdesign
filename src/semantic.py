from .ast_nodes import *


class SemanticError(Exception):
    def __init__(self, message, line=0, column=0):
        self.line = line
        self.column = column
        super().__init__(f"[Line {line}, Col {column}] Semantic Error: {message}")


class Symbol:
    def __init__(self, name: str, kind: str, stype: str = "unknown", params=None):
        self.name = name
        self.kind = kind
        self.stype = stype
        self.params = params

    def __repr__(self):
        if self.kind == 'function':
            return f"Symbol(func {self.name}({', '.join(self.params or [])}) -> {self.stype})"
        return f"Symbol({self.kind} {self.name}: {self.stype})"


class SymbolTable:
    def __init__(self, parent=None):
        self.symbols: dict[str, Symbol] = {}
        self.parent = parent

    def define(self, name: str, symbol: Symbol):
        self.symbols[name] = symbol

    def lookup(self, name: str) -> Symbol | None:
        if name in self.symbols:
            return self.symbols[name]
        if self.parent:
            return self.parent.lookup(name)
        return None

    def lookup_local(self, name: str) -> Symbol | None:
        return self.symbols.get(name)

    def all_symbols(self) -> dict[str, Symbol]:
        result = {}
        if self.parent:
            result.update(self.parent.all_symbols())
        result.update(self.symbols)
        return result


class SemanticAnalyzer:
    def __init__(self):
        self.global_scope = SymbolTable()
        self.current_scope = self.global_scope
        self.errors: list[str] = []
        self.warnings: list[str] = []
        self.in_function = False
        self.global_scope.define('print', Symbol('print', 'function', 'unknown', ['expr']))

    def analyze(self, program: Program) -> tuple[list[str], list[str]]:
        for stmt in program.statements:
            self._visit(stmt)
        return self.errors, self.warnings

    def _error(self, msg, node: ASTNode):
        self.errors.append(f"[L{node.line}:C{node.column}] {msg}")

    def _warn(self, msg, node: ASTNode):
        self.warnings.append(f"[L{node.line}:C{node.column}] {msg}")

    def _push_scope(self):
        self.current_scope = SymbolTable(parent=self.current_scope)

    def _pop_scope(self):
        self.current_scope = self.current_scope.parent

    def _visit(self, node: ASTNode) -> str:
        method = f'_visit_{type(node).__name__}'
        visitor = getattr(self, method, None)
        if visitor:
            return visitor(node)
        return "unknown"

    def _visit_Program(self, node: Program) -> str:
        for stmt in node.statements:
            self._visit(stmt)
        return "void"

    def _visit_Block(self, node: Block) -> str:
        self._push_scope()
        for stmt in node.statements:
            self._visit(stmt)
        self._pop_scope()
        return "void"

    def _visit_NumberLiteral(self, node: NumberLiteral) -> str:
        return "number"

    def _visit_BoolLiteral(self, node: BoolLiteral) -> str:
        return "bool"

    def _visit_Identifier(self, node: Identifier) -> str:
        sym = self.current_scope.lookup(node.name)
        if sym is None:
            self._error(f"Undefined variable '{node.name}'", node)
            return "unknown"
        return sym.stype

    def _visit_BinaryOp(self, node: BinaryOp) -> str:
        left_t = self._visit(node.left)
        right_t = self._visit(node.right)

        arith_ops = {'+', '-', '*', '/', '%'}
        cmp_ops = {'>', '<', '>=', '<=', '==', '!='}
        logic_ops = {'&&', '||'}

        if node.op in arith_ops:
            if left_t != "unknown" and right_t != "unknown":
                if left_t != "number" or right_t != "number":
                    self._warn(f"Arithmetic operator '{node.op}' used with non-numeric types ({left_t}, {right_t})", node)
            return "number"
        elif node.op in cmp_ops:
            return "bool"
        elif node.op in logic_ops:
            if left_t != "unknown" and left_t != "bool":
                self._warn(f"Logical operator '{node.op}' used with non-boolean left operand ({left_t})", node)
            if right_t != "unknown" and right_t != "bool":
                self._warn(f"Logical operator '{node.op}' used with non-boolean right operand ({right_t})", node)
            return "bool"
        return "unknown"

    def _visit_UnaryOp(self, node: UnaryOp) -> str:
        self._visit(node.operand)
        if node.op == '-':
            return "number"
        if node.op == '!':
            return "bool"
        return "unknown"

    def _visit_Assignment(self, node: Assignment) -> str:
        val_type = self._visit(node.value)
        existing = self.current_scope.lookup(node.name)
        if existing and existing.kind == 'function':
            self._error(f"Cannot assign to function '{node.name}'", node)
        self.current_scope.define(node.name, Symbol(node.name, 'variable', val_type))
        return "void"

    def _visit_IfStatement(self, node: IfStatement) -> str:
        cond_t = self._visit(node.condition)
        if cond_t != "unknown" and cond_t != "bool":
            self._warn(f"If condition has type '{cond_t}', expected 'bool'", node)
        self._visit(node.then_block)
        if node.else_block:
            self._visit(node.else_block)
        return "void"

    def _visit_WhileStatement(self, node: WhileStatement) -> str:
        cond_t = self._visit(node.condition)
        if cond_t != "unknown" and cond_t != "bool":
            self._warn(f"While condition has type '{cond_t}', expected 'bool'", node)
        self._visit(node.body)
        return "void"

    def _visit_PrintStatement(self, node: PrintStatement) -> str:
        self._visit(node.expression)
        return "void"

    def _visit_ReturnStatement(self, node: ReturnStatement) -> str:
        if not self.in_function:
            self._error("'return' used outside of a function", node)
        if node.expression:
            self._visit(node.expression)
        return "void"

    def _visit_FunctionDecl(self, node: FunctionDecl) -> str:
        existing = self.current_scope.lookup_local(node.name)
        if existing:
            self._warn(f"Function '{node.name}' redefined", node)

        self.current_scope.define(node.name,
            Symbol(node.name, 'function', 'unknown', node.params))

        self._push_scope()
        prev_in_func = self.in_function
        self.in_function = True
        for p in node.params:
            self.current_scope.define(p, Symbol(p, 'variable', 'unknown'))
        self._visit(node.body)
        self.in_function = prev_in_func
        self._pop_scope()
        return "void"

    def _visit_FunctionCall(self, node: FunctionCall) -> str:
        sym = self.current_scope.lookup(node.name)
        if sym is None:
            self._error(f"Undefined function '{node.name}'", node)
        elif sym.kind != 'function':
            self._error(f"'{node.name}' is not a function", node)
        elif sym.params is not None and node.name != 'print':
            if len(node.arguments) != len(sym.params):
                self._error(
                    f"Function '{node.name}' expects {len(sym.params)} args, got {len(node.arguments)}",
                    node)
        for arg in node.arguments:
            self._visit(arg)
        return "unknown"
