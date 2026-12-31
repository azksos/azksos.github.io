# Análises de suprimentos

Cinco análises em Python que respondem perguntas de gestão a partir de três abas do Excel: itens, consumo mensal e pedidos de compra.

[Testar a demonstração no navegador](https://azksos.github.io/demos/suprimentos/index.html)

| Projeto | Arquivo | Pergunta que responde |
|---|---|---|
| 1. Previsão de demanda | `previsao.py` | Quanto vamos consumir no mês que vem, e qual é o erro esperado? |
| 2. Ponto de pedido | `ponto_de_pedido.py` | Quando comprar, e quanto, para não faltar? |
| 3. Capital parado | `excesso.py` | Quanto dinheiro está em estoque que não precisava estar? |
| 4. Avaliação de fornecedores | `fornecedores.py` | Quem entrega no prazo, completo, com qualidade e bom preço? |
| 5. Economia em compras | `economia.py` | Em quais itens vale negociar primeiro? |

## Como usar

1. `py -m pip install -r requirements.txt`
2. Substitua os dados de `dados.xlsx`, mantendo os cabeçalhos. A previsão precisa de pelo menos 24 meses completos.
3. Ajuste as premissas no começo de `comum.py`: nível de serviço, custo por pedido, custo de manter estoque e pesos da nota.
4. `py rodar_tudo.py`, ou rode um arquivo por vez. Os relatórios ficam em `saida`.

## Métodos

- **Previsão:** testa cinco métodos simples. O método é escolhido em 6 meses e avaliado nos 6 seguintes, que não participaram da escolha.
- **Ponto de pedido:** consumo durante o prazo real de entrega mais estoque de segurança, que considera a variação do consumo e do prazo.
- **Capital parado:** estoque acima do ponto de pedido mais o lote econômico, e itens sem consumo há 6 meses.
- **Fornecedores:** OTIF é o pedido entregue no prazo e completo ao mesmo tempo.
- **Economia:** compara com o fornecedor mais barato que tem OTIF de pelo menos 80%. É potencial para negociar, não economia garantida.

Cada relatório tem uma aba "Como ler" com as premissas e os limites.

Testes: `py -m pip install pytest` e `py -m pytest testes.py`. Todos os dados são fictícios; `criar_exemplo.py` recria a planilha e apaga a atual.
