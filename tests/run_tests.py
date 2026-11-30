# Executa: python tests/run_tests.py
import sys, os, glob
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))
from main import compilar
from interpreter import fold, run
base = os.path.dirname(__file__)
falhas = 0
for f in sorted(glob.glob(os.path.join(base, 'validos', '*.ml'))):
    nome = os.path.basename(f)
    ast, erros, _, _ = compilar(open(f, encoding='utf-8').read())
    saida = []
    if not erros:
        entrada = None
        if os.path.exists(f[:-3] + '.in'):
            entrada = open(f[:-3] + '.in').read().split('\n')
        run(fold(ast), entrada, saida.append)
    esperado = open(f[:-3] + '.out', encoding='utf-8').read().split()
    ok = not erros and saida == esperado
    print(("OK    " if ok else "FALHA ") + "validos/" + nome)
    falhas += not ok
for f in sorted(glob.glob(os.path.join(base, 'invalidos', '*.ml'))):
    nome = os.path.basename(f)
    _, erros, _, _ = compilar(open(f, encoding='utf-8').read())
    esperado = open(f[:-3] + '.err', encoding='utf-8').read().strip().split('\n')
    ok = erros == esperado
    print(("OK    " if ok else "FALHA ") + "invalidos/" + nome)
    if not ok:
        print("  obtido:"); [print("   ", e) for e in erros]
    falhas += not ok
print("\nTodos os testes passaram." if not falhas else f"\n{falhas} falha(s).")
sys.exit(1 if falhas else 0)
