# Documentos em lote

Gera um documento do Word para cada linha do Excel: termos, declarações, contratos, cartas.

[Testar a demonstração no navegador](https://azksos.github.io/demos/documentos/index.html)

- No modelo do Word, escreva `{{Nome da coluna}}` onde o dado deve entrar. Funciona em texto, tabela, cabeçalho e rodapé, e mantém a formatação.
- Para se o modelo pedir um campo que não existe na planilha.
- Linha com campo vazio não gera documento e aparece na lista do final.

## Como usar

1. `py -m pip install -r requirements.txt`
2. Edite `modelo.docx` e `dados.xlsx`.
3. `py gerar.py`. Os documentos ficam em `saida`.

O nome dos arquivos é definido em `NOME`, no começo de `gerar.py`. Rodar de novo substitui os documentos de mesmo nome.

Testes: `py -m pip install pytest` e `py -m pytest testes.py`. Os dados são fictícios.
