from .codegen import TACInstruction


class VMError(Exception):
    pass


class VirtualMachine:
    def __init__(self, instructions: list[TACInstruction], max_steps: int = 100_000):
        self.instructions = instructions
        self.max_steps = max_steps
        self.registers: dict = {}
        self.variables: dict = {}
        self.output: list[str] = []
        self.pc = 0
        self.call_stack: list = []
        self.param_stack: list = []
        self.label_map: dict = {}
        self.func_map: dict = {}
        self._halted = False

    def run(self) -> list[str]:
        self._build_maps()
        steps = 0
        while self.pc < len(self.instructions) and not self._halted:
            steps += 1
            if steps > self.max_steps:
                raise VMError(f"Execution exceeded {self.max_steps} steps (infinite loop?)")
            instr = self.instructions[self.pc]
            self._execute(instr)
        return self.output

    def _build_maps(self):
        for i, instr in enumerate(self.instructions):
            if instr.op == 'LABEL':
                self.label_map[instr.arg1] = i
            elif instr.op == 'FUNC_BEGIN':
                self.func_map[instr.arg1] = i

    def _get_val(self, operand):
        if operand is None:
            return None
        if isinstance(operand, (int, float)):
            return operand
        if isinstance(operand, str):
            if operand in self.registers:
                return self.registers[operand]
            if operand in self.variables:
                return self.variables[operand]
        raise VMError(f"Undefined operand: {operand}")

    def _execute(self, instr: TACInstruction):
        op = instr.op

        if op == 'HALT':
            self._halted = True
            return

        if op == 'LOAD_CONST':
            self.registers[instr.result] = instr.arg1
            self.pc += 1
            return

        if op == 'LOAD':
            val = self._get_val(instr.arg1)
            self.registers[instr.result] = val
            self.pc += 1
            return

        if op == 'STORE':
            val = self._get_val(instr.arg1)
            self.variables[instr.result] = val
            self.pc += 1
            return

        if op == 'PRINT':
            val = self._get_val(instr.arg1)
            if isinstance(val, float) and val == int(val):
                val = int(val)
            self.output.append(str(val))
            self.pc += 1
            return

        if op == 'LABEL':
            self.pc += 1
            return

        if op == 'GOTO':
            if instr.arg1 not in self.label_map:
                raise VMError(f"Undefined label: {instr.arg1}")
            self.pc = self.label_map[instr.arg1]
            return

        if op == 'IF_FALSE':
            val = self._get_val(instr.arg1)
            if not val:
                if instr.arg2 not in self.label_map:
                    raise VMError(f"Undefined label: {instr.arg2}")
                self.pc = self.label_map[instr.arg2]
            else:
                self.pc += 1
            return

        if op == 'NEG':
            self.registers[instr.result] = -self._get_val(instr.arg1)
            self.pc += 1
            return

        if op == 'NOT':
            self.registers[instr.result] = 0 if self._get_val(instr.arg1) else 1
            self.pc += 1
            return

        if op == 'PARAM':
            self.param_stack.append(self._get_val(instr.arg1))
            self.pc += 1
            return

        if op == 'CALL':
            func_name = instr.arg1
            n_args = instr.arg2
            if func_name == 'print':
                args = [self.param_stack.pop() for _ in range(n_args)][::-1]
                for a in args:
                    if isinstance(a, float) and a == int(a):
                        a = int(a)
                    self.output.append(str(a))
                self.registers[instr.result] = 0
                self.pc += 1
                return

            if func_name not in self.func_map:
                raise VMError(f"Undefined function: {func_name}")

            self.call_stack.append((self.pc + 1, dict(self.registers), instr.result))
            args = [self.param_stack.pop() for _ in range(n_args)][::-1]

            func_pc = self.func_map[func_name]
            func_instr = self.instructions[func_pc]
            param_names = [p.strip() for p in func_instr.arg2.split(',') if p.strip()]

            for name, val in zip(param_names, args):
                self.variables[name] = val
            self.pc = func_pc + 1
            return

        if op == 'RETURN':
            ret_val = self._get_val(instr.arg1) if instr.arg1 is not None else 0
            if self.call_stack:
                return_pc, saved_regs, result_reg = self.call_stack.pop()
                self.registers = saved_regs
                self.registers[result_reg] = ret_val
                self.pc = return_pc
            else:
                self._halted = True
            return

        if op == 'FUNC_BEGIN':
            depth = 1
            self.pc += 1
            while self.pc < len(self.instructions) and depth > 0:
                if self.instructions[self.pc].op == 'FUNC_BEGIN':
                    depth += 1
                elif self.instructions[self.pc].op == 'FUNC_END':
                    depth -= 1
                self.pc += 1
            return

        if op == 'FUNC_END':
            if self.call_stack:
                return_pc, saved_regs, result_reg = self.call_stack.pop()
                self.registers = saved_regs
                self.registers[result_reg] = 0
                self.pc = return_pc
            else:
                self.pc += 1
            return

        BINARY_OPS = {
            'ADD': lambda a, b: a + b,
            'SUB': lambda a, b: a - b,
            'MUL': lambda a, b: a * b,
            'DIV': lambda a, b: a / b if b != 0 else (_ for _ in ()).throw(VMError("Division by zero")),
            'MOD': lambda a, b: a % b if b != 0 else (_ for _ in ()).throw(VMError("Modulo by zero")),
            'GT':  lambda a, b: 1 if a > b else 0,
            'LT':  lambda a, b: 1 if a < b else 0,
            'GTE': lambda a, b: 1 if a >= b else 0,
            'LTE': lambda a, b: 1 if a <= b else 0,
            'EQ':  lambda a, b: 1 if a == b else 0,
            'NEQ': lambda a, b: 1 if a != b else 0,
            'AND': lambda a, b: 1 if (a and b) else 0,
            'OR':  lambda a, b: 1 if (a or b) else 0,
        }

        if op in BINARY_OPS:
            a = self._get_val(instr.arg1)
            b = self._get_val(instr.arg2)
            self.registers[instr.result] = BINARY_OPS[op](a, b)
            self.pc += 1
            return

        raise VMError(f"Unknown instruction: {op}")
