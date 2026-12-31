# Juntar planilhas

Junta planilhas de formatos diferentes em uma só e separa o que precisa de correção.

[Testar a demonstração no navegador](https://azksos.github.io/demos/planilhas/index.html)

- Lê todos os `.xlsx` e `.csv` da pasta `entrada`. No Excel, lê a primeira aba.
- Reconhece colunas com nomes e ordens diferentes, mesmo com título acima do cabeçalho.
- Entende datas como `03/12/2026` e `2026-12-03`, e valores como `R$ 1.234,50` e `1234.50`.
- Não adivinha: linha com data inválida, valor ilegível ou nota repetida vai para a aba Problemas, com arquivo, linha e motivo.
- Gera `saida/consolidado.xlsx` com resumo por origem e mês. Os originais não são alterados.

## Como usar

1. `py -m pip install -r requirements.txt`
2. Coloque seus arquivos em `entrada` e apague os exemplos.
3. Ajuste os nomes de coluna em `colunas.json`.
4. `py juntar.py`

Um valor como `1.234`, sem vírgula, é lido como mil duzentos e trinta e quatro. Nota repetida é a que tem o mesmo número e o mesmo fornecedor; fica a primeira.

Testes: `py -m pip install pytest` e `py -m pytest testes.py`. Os dados são fictícios.
