import sys
from lexer import tokenize
from parser import parse, print_ast
from semantic import analyze
from interpreter import fold, run, RuntimeErr

def compilar(src):
    tokens, e1 = tokenize(src)
    if e1:
        return None, e1, [], {}
    ast, e2 = parse(tokens)
    symbols, e3, avisos = analyze(ast)
    return ast, e1 + e2 + e3, avisos, symbols

def main():
    args = [a for a in sys.argv[1:] if not a.startswith('--')]
    if not args:
        print("uso: python main.py programa.ml [--ast] [--sem-otimizar]")
        return 2
    with open(args[0], encoding='utf-8') as f:
        src = f.read()
    ast, erros, avisos, symbols = compilar(src)
    for a in avisos:
        print(a)
    if erros:
        for e in erros:
            print(e)
        print(f"\n{len(erros)} erro(s). Compilação abortada.")
        return 1
    mostrar = '--ast' in sys.argv
    if mostrar:
        print("=== TABELA DE SÍMBOLOS ===")
        for s in symbols.values():
            print(f"{s.name}: {s.type} (escopo {s.scope}, declarada em {s.line}:{s.col})")
        print("\n=== AST ANOTADA (antes da otimização) ===")
        print_ast(ast)
    if '--sem-otimizar' not in sys.argv:
        ast = fold(ast)
        if mostrar:
            print("\n=== AST APÓS CONSTANT FOLDING ===")
            print_ast(ast)
    if mostrar:
        print("\n=== EXECUÇÃO ===")
    try:
        run(ast)
    except RuntimeErr as e:
        print(e)
        return 1
    return 0
if __name__ == '__main__':
    sys.exit(main())
