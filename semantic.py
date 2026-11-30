NUM = ['inteiro', 'real']

class Symbol:
    def __init__(self, name, type, scope, line, col):
        self.name = name
        self.type = type
        self.scope = scope
        self.line = line
        self.col = col

class Semantic:
    def __init__(self):
        self.symbols = {}
        self.errors = []
        self.warnings = []
        self.inicializadas = []
        self.avisadas = []
    def err(self, n, msg):
        self.errors.append(f"[semântico] linha {n.line}, coluna {n.col}: {msg}")
    def run(self, prog):
        for k in prog.kids:
            if k.kind == 'Decl':
                name, tp = k.value
                if name in self.symbols:
                    s = self.symbols[name]
                    self.err(k, f"variável '{name}' já declarada (linha {s.line}, coluna {s.col})")
                else:
                    self.symbols[name] = Symbol(name, tp, 'global', k.line, k.col)
            else:
                self.stmt(k)
    def stmt(self, n):
        k = n.kind
        if k == 'Assign':
            t = self.expr(n.kids[0])
            s = self.symbols.get(n.value)
            if s is None:
                self.err(n, f"variável '{n.value}' não declarada")
            else:
                n.type = s.type
                ok = t == s.type or (s.type == 'real' and t == 'inteiro')
                if t != 'erro' and not ok:
                    self.err(n, f"incompatibilidade de tipo: não é possível atribuir {t} a '{n.value}' ({s.type})")
            self.inicializadas.append(n.value)
        elif k == 'Read':
            s = self.symbols.get(n.value)
            if s is None:
                self.err(n, f"'leia' em variável não declarada '{n.value}'")
            else:
                n.type = s.type
                if s.type == 'booleano':
                    self.err(n, f"'leia' não suporta variável booleana '{n.value}'")
            self.inicializadas.append(n.value)
        elif k == 'Write':
            self.expr(n.kids[0])
        elif k == 'If' or k == 'While':
            t = self.expr(n.kids[0])
            if t != 'booleano' and t != 'erro':
                self.err(n.kids[0], f"condição deve ser booleana, mas é {t}")
            for s in n.kids[1:]:
                self.stmt(s)
        elif k == 'Block':
            for s in n.kids:
                self.stmt(s)
    def expr(self, n):
        k = n.kind
        t = 'erro'
        if k == 'Num':
            t = 'inteiro'
        elif k == 'Real':
            t = 'real'
        elif k == 'Bool':
            t = 'booleano'
        elif k == 'Var':
            s = self.symbols.get(n.value)
            if s is None:
                self.err(n, f"variável '{n.value}' não declarada")
            else:
                t = s.type
                if n.value not in self.inicializadas and n.value not in self.avisadas:
                    self.avisadas.append(n.value)
                    self.warnings.append(f"[aviso] linha {n.line}, coluna {n.col}: variável '{n.value}' usada antes de ser inicializada")
        elif k == 'Un':
            a = self.expr(n.kids[0])
            if n.value == '-':
                if a in NUM:
                    t = a
                elif a != 'erro':
                    self.err(n, f"operador '-' exige operando numérico, recebeu {a}")
            else:
                if a == 'booleano':
                    t = 'booleano'
                elif a != 'erro':
                    self.err(n, f"operador 'não' exige operando booleano, recebeu {a}")
        elif k == 'Bin':
            op = n.value
            a = self.expr(n.kids[0])
            b = self.expr(n.kids[1])
            bad = a == 'erro' or b == 'erro'
            if op in ['+', '-', '*', '/', '%']:
                if a in NUM and b in NUM and not (op == '%' and 'real' in [a, b]):
                    if 'real' in [a, b]:
                        t = 'real'
                    else:
                        t = 'inteiro'
                elif not bad:
                    if op == '%':
                        exige = "operandos inteiros"
                    else:
                        exige = "operandos numéricos"
                    self.err(n, f"operador '{op}' exige {exige}, recebeu {a} e {b}")
            elif op in ['e', 'ou']:
                t = 'booleano'
                if not bad and not (a == 'booleano' and b == 'booleano'):
                    self.err(n, f"operador '{op}' exige operandos booleanos, recebeu {a} e {b}")
            elif op in ['==', '!=']:
                t = 'booleano'
                if not bad and not ((a in NUM and b in NUM) or (a == 'booleano' and b == 'booleano')):
                    self.err(n, f"operador '{op}' não pode comparar {a} com {b}")
            else:
                t = 'booleano'
                if not bad and not (a in NUM and b in NUM):
                    self.err(n, f"operador '{op}' exige operandos numéricos, recebeu {a} e {b}")
        n.type = t
        return t

def analyze(prog):
    s = Semantic()
    s.run(prog)
    return s.symbols, s.errors, s.warnings
