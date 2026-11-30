class Node:
    def __init__(self, kind, line, col, value=None, kids=None):
        self.kind = kind
        self.line = line
        self.col = col
        self.value = value
        self.kids = kids or []
        self.type = None

class ParseError(Exception):
    def __init__(self, msg, tok):
        self.msg = msg
        self.tok = tok
    def __str__(self):
        return f"[sintático] linha {self.tok.line}, coluna {self.tok.col}: {self.msg}"

def show(t):
    if t.type == 'EOF':
        return "fim do arquivo"
    return f"'{t.value}'"

def print_ast(n, ind=0):
    texto = "  " * ind + n.kind
    if n.value is not None:
        texto += f" = {n.value}"
    if n.type:
        texto += f"  : {n.type}"
    print(texto)
    for k in n.kids:
        print_ast(k, ind + 1)

class Parser:
    def __init__(self, tokens):
        self.toks = tokens
        self.pos = 0
        self.errors = []
    def peek(self):
        return self.toks[self.pos]
    def next(self):
        t = self.toks[self.pos]
        if t.type != 'EOF':
            self.pos += 1
        return t
    def expect(self, tp):
        t = self.peek()
        if t.type != tp:
            nome = 'identificador' if tp == 'ID' else f"'{tp}'"
            raise ParseError(f"esperado {nome}, encontrado {show(t)}", t)
        return self.next()
    def semi(self):
        if self.peek().type == ';':
            self.next()
        else:
            t = self.peek()
            self.errors.append(ParseError(f"esperado ';', encontrado {show(t)}", t))
    # modo pânico: pula tokens até um ponto seguro para continuar
    def sync(self):
        while True:
            t = self.peek().type
            if t == 'EOF':
                return
            if t == ';':
                self.next()
                return
            if t in ['}', 'fim', 'se', 'enquanto', 'escreva', 'leia', 'var']:
                return
            self.pos += 1
    def program(self):
        t0 = self.peek()
        name = None
        try:
            self.expect('programa')
            name = self.expect('ID').value
            self.expect(':')
        except ParseError as e:
            self.errors.append(e)
        kids = []
        while self.peek().type == 'var':
            start = self.pos
            try:
                kids += self.decl()
            except ParseError as e:
                self.errors.append(e)
                self.sync()
                if self.pos == start:
                    self.pos += 1
        kids += self.stmt_list(['fim'])
        try:
            self.expect('fim')
            self.expect('.')
            if self.peek().type != 'EOF':
                t = self.peek()
                self.errors.append(ParseError(f"texto inesperado após o ponto final: {show(t)}", t))
        except ParseError as e:
            self.errors.append(e)
        return Node('Program', t0.line, t0.col, name, kids)
    def decl(self):
        self.expect('var')
        ids = [self.expect('ID')]
        while self.peek().type == ',':
            self.next()
            ids.append(self.expect('ID'))
        self.expect(':')
        t = self.peek()
        if t.type not in ['inteiro', 'booleano', 'real']:
            raise ParseError(f"tipo esperado (inteiro, booleano ou real), encontrado {show(t)}", t)
        self.next()
        self.semi()
        nodes = []
        for i in ids:
            nodes.append(Node('Decl', i.line, i.col, (i.value, t.type)))
        return nodes
    def stmt_list(self, stops):
        out = []
        while self.peek().type not in stops and self.peek().type != 'EOF':
            start = self.pos
            try:
                out.append(self.stmt())
            except ParseError as e:
                self.errors.append(e)
                self.sync()
                if self.pos == start:
                    self.pos += 1
        return out
    def stmt(self):
        t = self.peek()
        if t.type == 'ID':
            self.next()
            self.expect('=')
            e = self.expr()
            self.semi()
            return Node('Assign', t.line, t.col, t.value, [e])
        if t.type == 'leia':
            self.next()
            self.expect('(')
            i = self.expect('ID')
            self.expect(')')
            self.semi()
            return Node('Read', i.line, i.col, i.value)
        if t.type == 'escreva':
            self.next()
            self.expect('(')
            e = self.expr()
            self.expect(')')
            self.semi()
            return Node('Write', t.line, t.col, None, [e])
        if t.type == 'se':
            self.next()
            self.expect('(')
            c = self.expr()
            self.expect(')')
            kids = [c, self.stmt()]
            # dangling else: o 'senão' fica com o 'se' mais próximo
            if self.peek().type == 'senão':
                self.next()
                kids.append(self.stmt())
            return Node('If', t.line, t.col, None, kids)
        if t.type == 'enquanto':
            self.next()
            self.expect('(')
            c = self.expr()
            self.expect(')')
            return Node('While', t.line, t.col, None, [c, self.stmt()])
        if t.type == '{':
            self.next()
            body = self.stmt_list(['}', 'fim'])
            self.expect('}')
            return Node('Block', t.line, t.col, None, body)
        raise ParseError(f"comando inesperado {show(t)}", t)
    def binary(self, ops, sub):
        left = sub()
        while self.peek().type in ops:
            op = self.next()
            right = sub()
            left = Node('Bin', op.line, op.col, op.type, [left, right])
        return left
    def expr(self):
        return self.binary(['ou'], self.and_)
    def and_(self):
        return self.binary(['e'], self.not_)
    def not_(self):
        if self.peek().type == 'não':
            t = self.next()
            return Node('Un', t.line, t.col, 'não', [self.not_()])
        return self.rel()
    def rel(self):
        left = self.add()
        if self.peek().type in ['==', '!=', '<', '<=', '>', '>=']:
            op = self.next()
            right = self.add()
            return Node('Bin', op.line, op.col, op.type, [left, right])
        return left
    def add(self):
        return self.binary(['+', '-'], self.mul)
    def mul(self):
        return self.binary(['*', '/', '%'], self.unary)
    def unary(self):
        if self.peek().type == '-':
            t = self.next()
            return Node('Un', t.line, t.col, '-', [self.unary()])
        return self.primary()
    def primary(self):
        t = self.peek()
        if t.type == 'NUM':
            self.next()
            return Node('Num', t.line, t.col, t.value)
        if t.type == 'REAL':
            self.next()
            return Node('Real', t.line, t.col, t.value)
        if t.type == 'verdadeiro' or t.type == 'falso':
            self.next()
            return Node('Bool', t.line, t.col, t.type == 'verdadeiro')
        if t.type == 'ID':
            self.next()
            return Node('Var', t.line, t.col, t.value)
        if t.type == '(':
            self.next()
            e = self.expr()
            self.expect(')')
            return e
        raise ParseError(f"expressão esperada, encontrado {show(t)}", t)

def parse(tokens):
    p = Parser(tokens)
    ast = p.program()
    erros = []
    for e in p.errors:
        erros.append(str(e))
    return ast, erros
