from parser import Node

class RuntimeErr(Exception):
    pass

def apply_op(op, a, b):
    if op == '+':
        return a + b
    if op == '-':
        return a - b
    if op == '*':
        return a * b
    if op == '/' or op == '%':
        if b == 0:
            raise ZeroDivisionError
        inteiros = isinstance(a, int) and isinstance(b, int)
        if not inteiros:
            if op == '/':
                return a / b
            return a % b
        q = abs(a) // abs(b)
        if (a >= 0) != (b >= 0):
            q = -q
        if op == '/':
            return q
        return a - b * q
    if op == '==':
        return a == b
    if op == '!=':
        return a != b
    if op == '<':
        return a < b
    if op == '<=':
        return a <= b
    if op == '>':
        return a > b
    if op == '>=':
        return a >= b
    if op == 'e':
        return a and b
    if op == 'ou':
        return a or b
LIT = ['Num', 'Real', 'Bool']

def literal(v, like):
    if isinstance(v, bool):
        kind = 'Bool'
    elif isinstance(v, int):
        kind = 'Num'
    else:
        kind = 'Real'
    n = Node(kind, like.line, like.col, v)
    n.type = like.type
    return n

# otimização: constant folding
def fold(n):
    n.kids = [fold(k) for k in n.kids]
    if n.kind == 'Bin' and n.kids[0].kind in LIT and n.kids[1].kind in LIT:
        try:
            return literal(apply_op(n.value, n.kids[0].value, n.kids[1].value), n)
        except ZeroDivisionError:
            return n
    if n.kind == 'Un' and n.kids[0].kind in LIT:
        v = n.kids[0].value
        if n.value == '-':
            return literal(-v, n)
        return literal(not v, n)
    return n

def fmt(v):
    if isinstance(v, bool):
        if v:
            return 'verdadeiro'
        return 'falso'
    return str(v)

def run(prog, inputs=None, out=print):
    tipos = {}
    env = {}
    for k in prog.kids:
        if k.kind == 'Decl':
            name, tp = k.value
            tipos[name] = tp
            if tp == 'inteiro':
                env[name] = 0
            elif tp == 'real':
                env[name] = 0.0
            else:
                env[name] = False
    def ev(n):
        if n.kind in LIT:
            return n.value
        if n.kind == 'Var':
            return env[n.value]
        if n.kind == 'Un':
            v = ev(n.kids[0])
            if n.value == '-':
                return -v
            return not v
        a = ev(n.kids[0])
        if n.value == 'e' and not a:
            return False
        if n.value == 'ou' and a:
            return True
        b = ev(n.kids[1])
        try:
            return apply_op(n.value, a, b)
        except ZeroDivisionError:
            raise RuntimeErr(f"[execução] linha {n.line}, coluna {n.col}: divisão por zero")
    def ex(n):
        k = n.kind
        if k == 'Assign':
            v = ev(n.kids[0])
            if tipos[n.value] == 'real':
                v = float(v)
            env[n.value] = v
        elif k == 'Read':
            if inputs is not None:
                txt = inputs.pop(0).strip()
            else:
                txt = input().strip()
            try:
                if tipos[n.value] == 'inteiro':
                    env[n.value] = int(txt)
                else:
                    env[n.value] = float(txt)
            except ValueError:
                raise RuntimeErr(f"[execução] linha {n.line}, coluna {n.col}: entrada inválida '{txt}'")
        elif k == 'Write':
            out(fmt(ev(n.kids[0])))
        elif k == 'If':
            if ev(n.kids[0]):
                ex(n.kids[1])
            elif len(n.kids) == 3:
                ex(n.kids[2])
        elif k == 'While':
            while ev(n.kids[0]):
                ex(n.kids[1])
        elif k == 'Block':
            for s in n.kids:
                ex(s)
    for k in prog.kids:
        if k.kind != 'Decl':
            ex(k)
