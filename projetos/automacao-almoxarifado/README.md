# Automação de almoxarifado

Cinco automações em Python e VBS que trabalham sobre uma única planilha de estoque do Excel.

[Testar a demonstração no navegador](https://azksos.github.io/demos/automacoes/index.html)

| Projeto | Arquivo | O que faz |
|---|---|---|
| 1. Movimentos | `1_registrar_movimento.vbs` | Registra entradas e saídas por janelas simples, aceita leitor de código de barras e bloqueia saída sem saldo |
| 2. Pedidos | `2_pedidos_compra.py` e `2b_rascunhos_outlook.vbs` | Gera um pedido por fornecedor para os itens no mínimo, mostra quantos dias o saldo dura e cria rascunhos no Outlook |
| 3. NF-e | `3_importar_nfe.py` | Lê o XML, converte o código do fornecedor, lança a entrada uma única vez e avisa quando o preço muda mais de 10% |
| 4. Inventário | `4_inventario.py` | Cria a folha de contagem sem mostrar o saldo, calcula divergências e acuracidade e lança os ajustes |
| 5. Relatório | `5_relatorio_mensal.py` | Resumo do mês, consumo por setor com gráfico, curva ABC e itens parados |

## Como usar (Windows)

1. Instale o Python 3.9 ou mais novo.
2. Nesta pasta, rode `py -m pip install -r requirements.txt`.
3. Abra `menu.bat`.

Feche a planilha no Excel antes de rodar os scripts em Python. Os resultados ficam em `saida/`, e uma cópia da planilha vai para `backup/` antes de cada alteração.

## Como usar com seus dados

1. Na aba Produtos, substitua as colunas A a K. As colunas L e M são fórmulas, prontas até a linha 500.
2. Apague os exemplos das abas Movimentos e De-Para, mantendo os cabeçalhos.
3. Apague o XML de exemplo da pasta `xml_nfe`.

## Regras de cálculo

- **Saldo:** estoque inicial + entradas - saídas + ajustes.
- **Compra:** quando saldo + já pedido chega ao mínimo, pede o que falta para o máximo. A coluna "Já pedido" sobe ao marcar o pedido e baixa quando a entrada é lançada pelo projeto 1 ou 3.
- **NF-e:** a nota só entra se todos os itens estiverem na aba De-Para. A chave de acesso impede lançamento repetido. A data lançada é a da importação.
- **Curva ABC:** consumo em R$ dos últimos 12 meses pelo custo atual. A até 80%, B até 95%, C o resto.
- **Inventário:** pare as movimentações entre gerar a folha e terminar a contagem.

## Testes

```
py -m pip install pytest
py -m pytest testes.py
```

Os testes cobrem os scripts em Python. Os arquivos VBS e o `menu.bat` dependem do Windows, do Excel e do Outlook clássico, e não têm teste automático.

Todos os dados são fictícios. `criar_exemplo.py` recria a planilha de exemplo e apaga a atual.
