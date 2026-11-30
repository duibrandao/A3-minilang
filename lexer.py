KEYWORDS = ['programa', 'var', 'inteiro', 'booleano', 'real', 'se', 'senão',
            'enquanto', 'escreva', 'leia', 'verdadeiro', 'falso',
            'e', 'ou', 'não', 'fim']
ALIASES = {'senao': 'senão', 'nao': 'não'}

class Token:
    def __init__(self, type, value, line, col):
        self.type = type
        self.value = value
        self.line = line
        self.col = col

def tokenize(src):
    tokens = []
    errors = []
    i = 0
    line = 1
    col = 1
    n = len(src)
    while i < n:
        c = src[i]
        if c == '\n':
            line += 1
            col = 1
            i += 1
            continue
        if c in ' \t\r':
            i += 1
            col += 1
            continue
        if c == '#':
            while i < n and src[i] != '\n':
                i += 1
                col += 1
            continue
        start = i
        scol = col
        if c.isalpha():
            while i < n and (src[i].isalnum() or src[i] == '_'):
                i += 1
            word = src[start:i]
            if word in ALIASES:
                word = ALIASES[word]
            if word in KEYWORDS:
                tokens.append(Token(word, word, line, scol))
            else:
                tokens.append(Token('ID', word, line, scol))
        elif c.isdigit():
            while i < n and src[i].isdigit():
                i += 1
            kind = 'NUM'
            if i + 1 < n and src[i] == '.' and src[i + 1].isdigit():
                kind = 'REAL'
                i += 1
                while i < n and src[i].isdigit():
                    i += 1
            if i < n and (src[i].isalpha() or src[i] == '_'):
                while i < n and (src[i].isalnum() or src[i] == '_'):
                    i += 1
                errors.append(f"[léxico] linha {line}, coluna {scol}: token inválido '{src[start:i]}' (número seguido de letras)")
            else:
                text = src[start:i]
                if kind == 'NUM':
                    tokens.append(Token('NUM', int(text), line, scol))
                else:
                    tokens.append(Token('REAL', float(text), line, scol))
        else:
            two = src[i:i + 2]
            if two in ['==', '!=', '<=', '>=']:
                i += 2
                tokens.append(Token(two, two, line, scol))
            elif c in '=<>+-*/%(){};:,.':
                i += 1
                tokens.append(Token(c, c, line, scol))
            elif c == '!':
                i += 1
                errors.append(f"[léxico] linha {line}, coluna {scol}: '!' sozinho é inválido (use '!=' ou 'não')")
            else:
                i += 1
                errors.append(f"[léxico] linha {line}, coluna {scol}: caractere inválido '{c}'")
        col += i - start
    tokens.append(Token('EOF', 'EOF', line, col))
    return tokens, errors
