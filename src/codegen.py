from .ast_nodes import *


class TACInstruction:
    __slots__ = ('op', 'arg1', 'arg2', 'result')

    def __init__(self, op: str, arg1=None, arg2=None, result=None):
        self.op = op
        self.arg1 = arg1
        self.arg2 = arg2
        self.result = result

    def __repr__(self):
        parts = [self.op]
        if self.arg1 is not None:
            parts.append(str(self.arg1))
        if self.arg2 is not None:
            parts.append(str(self.arg2))
        if self.result is not None:
            parts.append(f"-> {self.result}")
        return ' '.join(parts)

    def to_string(self) -> str:
        op = self.op
        if op == 'LABEL':
            return f"{self.arg1}:"
        if op == 'GOTO':
            return f"  goto {self.arg1}"
        if op == 'IF_FALSE':
            return f"  if_false {self.arg1} goto {self.arg2}"
        if op == 'PRINT':
            return f"  print {self.arg1}"
        if op == 'STORE':
            return f"  {self.result} = {self.arg1}"
        if op == 'LOAD':
            return f"  {self.result} = {self.arg1}"
        if op == 'LOAD_CONST':
            return f"  {self.result} = {self.arg1}"
        if op == 'PARAM':
            return f"  param {self.arg1}"
        if op == 'CALL':
            return f"  {self.result} = call {self.arg1}, {self.arg2}"
        if op == 'RETURN':
            val = self.arg1 if self.arg1 is not None else ""
            return f"  return {val}"
        if op == 'FUNC_BEGIN':
            return f"\nfunc {self.arg1}({self.arg2}):"
        if op == 'FUNC_END':
            return f"  end_func {self.arg1}"
        if op == 'NEG':
            return f"  {self.result} = -{self.arg1}"
        if op == 'NOT':
            return f"  {self.result} = !{self.arg1}"

        OP_SYMBOLS = {
            'ADD': '+', 'SUB': '-', 'MUL': '*', 'DIV': '/', 'MOD': '%',
            'GT': '>', 'LT': '<', 'GTE': '>=', 'LTE': '<=',
            'EQ': '==', 'NEQ': '!=', 'AND': '&&', 'OR': '||',
        }
        if op in OP_SYMBOLS:
            return f"  {self.result} = {self.arg1} {OP_SYMBOLS[op]} {self.arg2}"

        return f"  {op} {self.arg1} {self.arg2} -> {self.result}"


OP_MAP = {
    '+': 'ADD', '-': 'SUB', '*': 'MUL', '/': 'DIV', '%': 'MOD',
    '>': 'GT', '<': 'LT', '>=': 'GTE', '<=': 'LTE',
    '==': 'EQ', '!=': 'NEQ', '&&': 'AND', '||': 'OR',
}


class CodeGenerator:
    def __init__(self):
        self.instructions: list[TACInstruction] = []
        self._temp_count = 0
        self._label_count = 0

    def new_temp(self) -> str:
        self._temp_count += 1
        return f"t{self._temp_count}"

    def new_label(self) -> str:
        self._label_count += 1
        return f"L{self._label_count}"

    def emit(self, op, arg1=None, arg2=None, result=None):
        instr = TACInstruction(op, arg1, arg2, result)
        self.instructions.append(instr)
        return instr

    def generate(self, program: Program) -> list[TACInstruction]:
        for stmt in program.statements:
            self._gen(stmt)
        self.emit('HALT')
        return self.instructions

    def get_code_string(self) -> str:
        return '\n'.join(i.to_string() for i in self.instructions)

    def _gen(self, node: ASTNode) -> str | None:
        method = f'_gen_{type(node).__name__}'
        visitor = getattr(self, method, None)
        if visitor:
            return visitor(node)
        raise RuntimeError(f"CodeGen: No handler for {type(node).__name__}")

    def _gen_NumberLiteral(self, node: NumberLiteral) -> str:
        t = self.new_temp()
        self.emit('LOAD_CONST', node.value, None, t)
        return t

    def _gen_BoolLiteral(self, node: BoolLiteral) -> str:
        t = self.new_temp()
        self.emit('LOAD_CONST', 1 if node.value else 0, None, t)
        return t

    def _gen_Identifier(self, node: Identifier) -> str:
        t = self.new_temp()
        self.emit('LOAD', node.name, None, t)
        return t

    def _gen_BinaryOp(self, node: BinaryOp) -> str:
        left = self._gen(node.left)
        right = self._gen(node.right)
        t = self.new_temp()
        self.emit(OP_MAP[node.op], left, right, t)
        return t

    def _gen_UnaryOp(self, node: UnaryOp) -> str:
        operand = self._gen(node.operand)
        t = self.new_temp()
        op = 'NEG' if node.op == '-' else 'NOT'
        self.emit(op, operand, None, t)
        return t

    def _gen_Assignment(self, node: Assignment) -> str:
        val = self._gen(node.value)
        self.emit('STORE', val, None, node.name)
        return node.name

    def _gen_PrintStatement(self, node: PrintStatement) -> str:
        val = self._gen(node.expression)
        self.emit('PRINT', val)
        return None

    def _gen_Block(self, node: Block) -> str:
        for stmt in node.statements:
            self._gen(stmt)
        return None

    def _gen_IfStatement(self, node: IfStatement) -> str:
        cond = self._gen(node.condition)
        else_label = self.new_label()
        end_label = self.new_label()

        if node.else_block:
            self.emit('IF_FALSE', cond, else_label)
            self._gen(node.then_block)
            self.emit('GOTO', end_label)
            self.emit('LABEL', else_label)
            self._gen(node.else_block)
            self.emit('LABEL', end_label)
        else:
            self.emit('IF_FALSE', cond, end_label)
            self._gen(node.then_block)
            self.emit('LABEL', end_label)
        return None

    def _gen_WhileStatement(self, node: WhileStatement) -> str:
        start_label = self.new_label()
        end_label = self.new_label()

        self.emit('LABEL', start_label)
        cond = self._gen(node.condition)
        self.emit('IF_FALSE', cond, end_label)
        self._gen(node.body)
        self.emit('GOTO', start_label)
        self.emit('LABEL', end_label)
        return None

    def _gen_FunctionDecl(self, node: FunctionDecl) -> str:
        self.emit('FUNC_BEGIN', node.name, ', '.join(node.params))
        self._gen(node.body)
        self.emit('FUNC_END', node.name)
        return None

    def _gen_ReturnStatement(self, node: ReturnStatement) -> str:
        val = None
        if node.expression:
            val = self._gen(node.expression)
        self.emit('RETURN', val)
        return None

    def _gen_FunctionCall(self, node: FunctionCall) -> str:
        arg_temps = []
        for arg in node.arguments:
            arg_temps.append(self._gen(arg))
        for at in arg_temps:
            self.emit('PARAM', at)
        t = self.new_temp()
        self.emit('CALL', node.name, len(node.arguments), t)
        return t
