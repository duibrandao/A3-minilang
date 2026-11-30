# Extensão: tipo real com coerção inteiro -> real
programa media:
  var a, b: inteiro;
  var m: real;
  a = 7;
  b = 2;
  m = (a + b) / 2.0;
  escreva(m);
  m = a;            # coerção: 7 vira 7.0
  escreva(m);
  escreva(7 / 2);   # divisão inteira
  escreva(7 % 2);
  escreva(1.5 * 2);
fim.
