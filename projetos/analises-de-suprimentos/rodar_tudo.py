"""Gera os cinco relatórios de uma vez."""
import economia
import excesso
import fornecedores
import ponto_de_pedido
import previsao

for projeto in (previsao, ponto_de_pedido, excesso, fornecedores, economia):
    print(f"\n{projeto.__doc__.splitlines()[0]}")
    projeto.main()
