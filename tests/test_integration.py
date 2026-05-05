import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.lexer import Lexer
from src.parser import Parser
from src.semantic import SemanticAnalyzer
from src.codegen import CodeGenerator
from src.optimizer import Optimizer
from src.vm import VirtualMachine


def run(source: str) -> list[str]:
    tokens = Lexer(source).tokenize()
    ast = Parser(tokens).parse()
    analyzer = SemanticAnalyzer()
    errors, _ = analyzer.analyze(ast)
    assert not errors, f"Semantic errors: {errors}"
    codegen = CodeGenerator()
    instructions = codegen.generate(ast)
    optimizer = Optimizer(instructions)
    optimized = optimizer.optimize_all()
    vm = VirtualMachine(optimized)
    return vm.run()


def test_arithmetic():
    assert run("print(4 - 2 * 2);") == ['0']
    assert run("print((4 + 2) * 3);") == ['18']
    result = run("print(10 / 2);")
    assert result == ['5'] or result == ['5.0']
    print("[PASS] test_arithmetic")


def test_variables():
    output = run("x = 10; y = x + 5; print(y);")
    assert output == ['15']
    print("[PASS] test_variables")


def test_if_else():
    output = run("x = 10; if (x > 5) { print(1); } else { print(0); }")
    assert output == ['1']
    output = run("x = 3; if (x > 5) { print(1); } else { print(0); }")
    assert output == ['0']
    print("[PASS] test_if_else")


def test_while_loop():
    output = run("""
        x = 3;
        while (x > 0) {
            print(x);
            x = x - 1;
        }
    """)
    assert output == ['3', '2', '1']
    print("[PASS] test_while_loop")


def test_functions():
    output = run("""
        func add(a, b) {
            return a + b;
        }
        print(add(3, 4));
    """)
    assert output == ['7']
    print("[PASS] test_functions")


def test_nested_expressions():
    output = run("print((2 + 3) * (4 - 1));")
    assert output == ['15']
    print("[PASS] test_nested_expressions")


def test_boolean_logic():
    output = run("""
        x = 5;
        if (x > 3 && x < 10) {
            print(1);
        } else {
            print(0);
        }
    """)
    assert output == ['1']
    print("[PASS] test_boolean_logic")


def test_unary_negation():
    output = run("print(-5 + 10);")
    assert output == ['5']
    print("[PASS] test_unary_negation")


def test_multiple_functions():
    output = run("""
        func square(x) {
            return x * x;
        }
        func double(x) {
            return x * 2;
        }
        print(square(3));
        print(double(5));
    """)
    assert output == ['9', '10']
    print("[PASS] test_multiple_functions")


def test_constant_folding_optimization():
    output = run("print(3 + 4 * 2);")
    assert output == ['11']
    print("[PASS] test_constant_folding_optimization")


if __name__ == '__main__':
    test_arithmetic()
    test_variables()
    test_if_else()
    test_while_loop()
    test_functions()
    test_nested_expressions()
    test_boolean_logic()
    test_unary_negation()
    test_multiple_functions()
    test_constant_folding_optimization()
    print("\nAll integration tests passed!")
