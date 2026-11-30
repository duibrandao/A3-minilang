# Compilador MiniLang (A3 - UNIFACS 2026.2)

**Autor:** Duilio do Nascimento Brandão
**RA:** 12724216242

Trabalho da disciplina de Teoria da Computação e Compiladores. É um compilador/interpretador da linguagem MiniLang feito do zero em Python puro, sem usar bibliotecas externas ou geradores automáticos (tipo PLY/ANTLR).

Para a parte da extensão do trabalho, escolhi a Opção C (suporte ao tipo `real` e conversão automática de `inteiro` para `real`).

## O que precisa para rodar

Só ter o Python 3.8 ou superior instalado na máquina (não precisa instalar nada com `pip`).

## Como usar

Abra o terminal na pasta do projeto e rode:

```
# Rodar um código normalmente
python main.py tests/validos/real.ml

# Ver os detalhes internos (tabela de símbolos e as árvores AST)
python main.py tests/validos/real.ml --ast

# Rodar sem a otimização de constant folding
python main.py tests/validos/real.ml --sem-otimizar

# Rodar os testes que criei para validar o código
python tests/run_tests.py
```

Para rodar outro programa, troque o caminho pelo arquivo `.ml` desejado (exemplos em `tests/validos/` e `tests/invalidos/`).

## Organização dos arquivos

Dividi o projeto nos seguintes arquivos para separar cada etapa do compilador:

* `lexer.py` - Analisador léxico (lê o código, identifica os tokens, conta linha/coluna e ignora comentários).
* `parser.py` - Analisador sintático (monta a AST usando descida recursiva e tenta se recuperar se achar erro de sintaxe).
* `semantic.py` - Analisador semântico (verifica tipos, declarações na tabela de símbolos e anota a árvore).
* `interpreter.py` - Faz uma otimização básica (constant folding) e executa o código direto da AST.
* `main.py` - Arquivo principal que junta tudo e lê os comandos do terminal.
* `tests/` - Pasta com exemplos de códigos que funcionam (`validos/`) e códigos com erro (`invalidos/`) para testar o compilador.

## Exemplo de código na MiniLang

```
programa exemplo:
  var x: inteiro;
  var m: real;
  x = 5;
  m = x / 2.0;
  se (x > 3) escreva(m); senão escreva(0);
fim.
```

(se o código tiver algum erro, o programa avisa no formato `[fase] linha L, coluna C: o que deu errado`)
