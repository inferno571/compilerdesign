import sys
import os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from src.lexer import Lexer, LexerError
from src.parser import Parser, ParseError
from src.semantic import SemanticAnalyzer
from src.codegen import CodeGenerator
from src.optimizer import Optimizer
from src.vm import VirtualMachine, VMError
from src.ast_nodes import pretty_print
from src.visualizer import visualize_ast


BANNER = """
+==============================================================+
|          Mini-Language Compiler Toolkit                      |
|                                                              |
|  Phases: Lexer > Parser > Semantic > CodeGen > Optimizer > VM|
+==============================================================+
"""

HELP_TEXT = """
Commands (REPL mode):
  :tokens     - Show token list for last input
  :ast        - Show AST pretty-print
  :tac        - Show generated Three-Address Code
  :optimized  - Show optimized TAC
  :stats      - Show optimization statistics
  :visualize  - Show AST graph (matplotlib)
  :symbols    - Show symbol table
  :all        - Show all pipeline stages
  :help       - Show this help
  :exit       - Exit the REPL

Language features:
  x = 10;
  let y = x + 5;
  print(x + y);
  if (x > 5) { print(1); }
  if (x > 5) { y = 1; } else { y = 0; }
  while (x > 0) { x = x - 1; }
  func add(a, b) { return a + b; }
  print(add(3, 4));
"""


def compile_and_run(source: str, show_all=False, show_tokens=False,
                    show_ast=False, show_tac=False, show_optimized=False,
                    show_stats=False, show_symbols=False, do_visualize=False):
    results = {}

    lexer = Lexer(source)
    tokens = lexer.tokenize()
    results['tokens'] = tokens

    if show_all or show_tokens:
        print("\n=== TOKENS ===")
        for tok in tokens:
            if tok.type.name != 'EOF':
                print(f"  {tok}")

    parser = Parser(tokens)
    ast = parser.parse()
    results['ast'] = ast

    if show_all or show_ast:
        print("\n=== ABSTRACT SYNTAX TREE ===")
        print(pretty_print(ast))

    analyzer = SemanticAnalyzer()
    errors, warnings = analyzer.analyze(ast)
    results['semantic_errors'] = errors
    results['semantic_warnings'] = warnings

    if show_all or show_symbols:
        print("\n=== SYMBOL TABLE ===")
        for name, sym in analyzer.current_scope.all_symbols().items():
            print(f"  {sym}")

    if warnings:
        print("\n[WARN] Semantic Warnings:")
        for w in warnings:
            print(f"  {w}")

    if errors:
        print("\n[ERROR] Semantic Errors:")
        for e in errors:
            print(f"  {e}")
        return results

    codegen = CodeGenerator()
    instructions = codegen.generate(ast)
    results['tac'] = instructions

    if show_all or show_tac:
        print("\n=== THREE-ADDRESS CODE ===")
        print(codegen.get_code_string())

    optimizer = Optimizer(instructions)
    optimized = optimizer.optimize_all()
    results['optimized'] = optimized
    results['opt_stats'] = optimizer.stats

    if show_all or show_optimized:
        print("\n=== OPTIMIZED TAC ===")
        for instr in optimized:
            print(instr.to_string())

    if show_all or show_stats:
        print("\n=== OPTIMIZATION STATS ===")
        for key, val in optimizer.stats.items():
            print(f"  {key}: {val}")

    vm = VirtualMachine(optimized)
    output = vm.run()
    results['output'] = output

    if output:
        print("\n=== OUTPUT ===")
        for line in output:
            print(f"  {line}")

    if do_visualize:
        visualize_ast(ast, title="AST Visualization")

    return results


def repl():
    print(BANNER)
    print("Type ':help' for commands, ':exit' to quit.\n")

    history_source = None
    history_results = None

    while True:
        try:
            lines = []
            prompt = ">>> "
            while True:
                line = input(prompt)
                if line.startswith(':'):
                    break
                lines.append(line)
                prompt = "... "
                text = '\n'.join(lines)
                if text.strip() and (text.rstrip().endswith(';') or text.rstrip().endswith('}')):
                    if text.count('{') <= text.count('}'):
                        break

            if line.startswith(':'):
                cmd = line.strip().lower()
                if cmd == ':exit':
                    print("Goodbye!")
                    break
                if cmd == ':help':
                    print(HELP_TEXT)
                    continue
                if cmd == ':tokens' and history_results:
                    print("\n=== TOKENS ===")
                    for t in history_results.get('tokens', []):
                        if t.type.name != 'EOF':
                            print(f"  {t}")
                    continue
                if cmd == ':ast' and history_results:
                    print("\n=== AST ===")
                    print(pretty_print(history_results['ast']))
                    continue
                if cmd == ':tac' and history_results:
                    print("\n=== TAC ===")
                    for i in history_results.get('tac', []):
                        print(i.to_string())
                    continue
                if cmd == ':optimized' and history_results:
                    print("\n=== OPTIMIZED TAC ===")
                    for i in history_results.get('optimized', []):
                        print(i.to_string())
                    continue
                if cmd == ':stats' and history_results:
                    print("\n=== OPTIMIZATION STATS ===")
                    for k, v in history_results.get('opt_stats', {}).items():
                        print(f"  {k}: {v}")
                    continue
                if cmd == ':symbols' and history_results:
                    print("(symbols shown during compilation)")
                    continue
                if cmd == ':visualize' and history_results:
                    visualize_ast(history_results['ast'])
                    continue
                if cmd == ':all' and history_source:
                    compile_and_run(history_source, show_all=True)
                    continue
                print(f"Unknown command: {cmd}")
                continue

            source = '\n'.join(lines)
            if not source.strip():
                continue

            history_source = source
            history_results = compile_and_run(source)

        except (LexerError, ParseError) as e:
            print(f"\n[ERROR] {e}")
        except VMError as e:
            print(f"\n[ERROR] Runtime Error: {e}")
        except KeyboardInterrupt:
            print("\n\nInterrupted. Type ':exit' to quit.")
        except EOFError:
            print("\nGoodbye!")
            break


def run_file(filepath: str):
    if not os.path.exists(filepath):
        print(f"Error: File not found: {filepath}")
        sys.exit(1)

    with open(filepath, 'r') as f:
        source = f.read()

    print(f"Compiling: {filepath}")
    print("-" * 50)

    try:
        compile_and_run(source, show_all=True)
    except (LexerError, ParseError) as e:
        print(f"\n[ERROR] {e}")
        sys.exit(1)
    except VMError as e:
        print(f"\n[ERROR] Runtime Error: {e}")
        sys.exit(1)


if __name__ == '__main__':
    if len(sys.argv) > 1:
        arg = sys.argv[1]
        if arg in ('--help', '-h'):
            print(HELP_TEXT)
        else:
            run_file(arg)
    else:
        repl()
