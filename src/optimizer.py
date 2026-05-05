import operator
from .codegen import TACInstruction


ARITH_OPS = {
    'ADD': operator.add,
    'SUB': operator.sub,
    'MUL': operator.mul,
    'DIV': lambda a, b: a / b if b != 0 else None,
    'MOD': lambda a, b: a % b if b != 0 else None,
}

CMP_OPS = {
    'GT': operator.gt,
    'LT': operator.lt,
    'GTE': operator.ge,
    'LTE': operator.le,
    'EQ': operator.eq,
    'NEQ': operator.ne,
}


class Optimizer:
    def __init__(self, instructions: list[TACInstruction]):
        self.instructions = list(instructions)
        self.stats = {
            'constant_folds': 0,
            'constant_props': 0,
            'dead_code_removed': 0,
            'strength_reductions': 0,
        }

    def optimize_all(self) -> list[TACInstruction]:
        self.constant_folding()
        self.constant_propagation()
        self.strength_reduction()
        self.dead_code_elimination()
        return self.instructions

    def constant_folding(self):
        new_instrs = []
        for instr in self.instructions:
            if instr.op in ARITH_OPS and self._is_const(instr.arg1) and self._is_const(instr.arg2):
                fn = ARITH_OPS[instr.op]
                result = fn(self._const_val(instr.arg1), self._const_val(instr.arg2))
                if result is not None:
                    new_instrs.append(TACInstruction('LOAD_CONST', result, None, instr.result))
                    self.stats['constant_folds'] += 1
                    continue
            if instr.op in CMP_OPS and self._is_const(instr.arg1) and self._is_const(instr.arg2):
                fn = CMP_OPS[instr.op]
                result = 1 if fn(self._const_val(instr.arg1), self._const_val(instr.arg2)) else 0
                new_instrs.append(TACInstruction('LOAD_CONST', result, None, instr.result))
                self.stats['constant_folds'] += 1
                continue
            if instr.op == 'NEG' and self._is_const(instr.arg1):
                new_instrs.append(TACInstruction('LOAD_CONST', -self._const_val(instr.arg1), None, instr.result))
                self.stats['constant_folds'] += 1
                continue
            new_instrs.append(instr)
        self.instructions = new_instrs

    def constant_propagation(self):
        constants = {}

        for instr in self.instructions:
            if instr.op == 'LOAD_CONST' and instr.result:
                constants[instr.result] = instr.arg1

        new_instrs = []
        for instr in self.instructions:
            new_instr = TACInstruction(instr.op, instr.arg1, instr.arg2, instr.result)
            if new_instr.arg1 in constants and new_instr.op not in ('LOAD_CONST', 'LABEL', 'FUNC_BEGIN'):
                new_instr.arg1 = constants[new_instr.arg1]
                self.stats['constant_props'] += 1
            if new_instr.arg2 in constants:
                new_instr.arg2 = constants[new_instr.arg2]
                self.stats['constant_props'] += 1
            new_instrs.append(new_instr)
        self.instructions = new_instrs

        self.constant_folding()

    def strength_reduction(self):
        new_instrs = []
        for instr in self.instructions:
            if instr.op == 'MUL' and self._const_val(instr.arg2) == 2:
                new_instrs.append(TACInstruction('ADD', instr.arg1, instr.arg1, instr.result))
                self.stats['strength_reductions'] += 1
                continue
            if instr.op == 'MUL' and self._const_val(instr.arg1) == 2:
                new_instrs.append(TACInstruction('ADD', instr.arg2, instr.arg2, instr.result))
                self.stats['strength_reductions'] += 1
                continue
            if instr.op == 'MUL' and self._const_val(instr.arg2) == 1:
                new_instrs.append(TACInstruction('LOAD', instr.arg1, None, instr.result))
                self.stats['strength_reductions'] += 1
                continue
            if instr.op == 'MUL' and self._const_val(instr.arg2) == 0:
                new_instrs.append(TACInstruction('LOAD_CONST', 0, None, instr.result))
                self.stats['strength_reductions'] += 1
                continue
            if instr.op in ('ADD', 'SUB') and self._const_val(instr.arg2) == 0:
                new_instrs.append(TACInstruction('LOAD', instr.arg1, None, instr.result))
                self.stats['strength_reductions'] += 1
                continue
            new_instrs.append(instr)
        self.instructions = new_instrs

    def dead_code_elimination(self):
        new_instrs = []
        skip = False
        for instr in self.instructions:
            if instr.op in ('LABEL', 'FUNC_BEGIN', 'FUNC_END'):
                skip = False
            if not skip:
                new_instrs.append(instr)
            else:
                self.stats['dead_code_removed'] += 1
            if instr.op in ('GOTO', 'RETURN', 'HALT'):
                skip = True
        self.instructions = new_instrs

    @staticmethod
    def _is_const(val) -> bool:
        return isinstance(val, (int, float))

    @staticmethod
    def _const_val(val):
        if isinstance(val, (int, float)):
            return val
        return None
