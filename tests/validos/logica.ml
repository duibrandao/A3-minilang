# Lógica, dangling else, leia
programa logica:
  var x: inteiro;
  var ok: booleano;
  leia(x);
  ok = x > 3 e não (x == 10);
  escreva(ok);
  se (x > 0)
    se (x > 100)
      escreva(1);
    senão
      escreva(2);   # este senão pertence ao se mais interno
  escreva(-x + 10 - 3 - 2);
fim.
