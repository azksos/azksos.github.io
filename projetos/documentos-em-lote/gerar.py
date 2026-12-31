"""Gera um documento do Word por linha do Excel.

modelo.docx: escreva {{Nome da coluna}} onde o dado deve entrar.
dados.xlsx: a primeira linha tem os nomes das colunas; cada linha seguinte vira um documento.
Linha com campo vazio não gera documento e aparece na lista do final.
"""
import os
import re
import sys
from datetime import date, datetime
from pathlib import Path

from docx import Document
from openpyxl import load_workbook

PASTA = Path(os.environ.get("DOCS_PASTA") or Path(__file__).resolve().parent)
NOME = "Termo {{Número}} - {{Nome}}"   # nome de cada arquivo gerado
CAMPO = re.compile(r"\{\{\s*(.+?)\s*\}\}")


def formatar(v):
    if isinstance(v, (datetime, date)):
        return f"{v:%d/%m/%Y}"
    if isinstance(v, float) and not v.is_integer():
        return f"{v:,.2f}".replace(",", "_").replace(".", ",").replace("_", ".")
    if isinstance(v, float):
        v = int(v)
    return "" if v is None else str(v).strip()


def paragrafos(parte):
    """Todos os parágrafos, inclusive dentro de tabelas."""
    yield from parte.paragraphs
    for tabela in parte.tables:
        for linha in tabela.rows:
            for celula in linha.cells:
                yield from paragrafos(celula)


def todos(doc):
    yield from paragrafos(doc)
    for s in doc.sections:
        yield from paragrafos(s.header)
        yield from paragrafos(s.footer)


def preencher(par, dados):
    """Troca os campos mantendo a formatação. O Word às vezes parte {{Nome}} em vários trechos."""
    trechos = par.runs
    texto = "".join(t.text for t in trechos)
    for m in reversed(list(CAMPO.finditer(texto))):
        pos, valor = 0, dados[m[1]]
        for t in trechos:
            ini, fim = max(m.start() - pos, 0), min(m.end() - pos, len(t.text))
            tam = len(t.text)
            if ini < fim:
                t.text = t.text[:ini] + valor + t.text[fim:]
                valor = ""   # o valor entra só no primeiro trecho
            pos += tam


def main():
    modelo, planilha = PASTA / "modelo.docx", PASTA / "dados.xlsx"
    for arq in (modelo, planilha):
        if not arq.exists():
            sys.exit(f"ERRO: não encontrei {arq.name}")
    linhas = list(load_workbook(planilha, data_only=True).worksheets[0].iter_rows(values_only=True))
    if not linhas:
        sys.exit("ERRO: dados.xlsx está vazio")
    colunas = [formatar(c) for c in linhas[0]]
    campos = {c for p in todos(Document(modelo)) for c in CAMPO.findall("".join(t.text for t in p.runs))}
    campos |= set(CAMPO.findall(NOME))
    faltam = sorted(campos - set(colunas))
    if faltam:
        sys.exit("ERRO: o modelo usa campos que não existem na planilha: " + ", ".join(faltam))

    saida, feitos, pulados = PASTA / "saida", set(), []
    saida.mkdir(exist_ok=True)
    for num, linha in enumerate(linhas[1:], 2):
        dados = dict(zip(colunas, map(formatar, linha)))
        if not any(dados.values()):
            continue
        vazios = sorted(c for c in campos if not dados[c])
        if vazios:
            pulados.append(f"linha {num}: falta {', '.join(vazios)}")
            continue
        nome = CAMPO.sub(lambda m: dados[m[1]], NOME)
        nome = re.sub(r'[<>:"/\\|?*\x00-\x1f]', "-", nome).rstrip(". ")[:120]
        if nome.lower() in feitos:
            pulados.append(f"linha {num}: já existe um documento com o nome '{nome}'")
            continue
        doc = Document(modelo)
        for p in todos(doc):
            preencher(p, dados)
        try:
            doc.save(saida / f"{nome}.docx")
        except PermissionError:
            pulados.append(f"linha {num}: feche '{nome}.docx' no Word e rode de novo")
            continue
        feitos.add(nome.lower())
    print(f"{len(feitos)} documento(s) criado(s) na pasta saida.")
    for p in pulados:
        print("  Não gerado,", p)


if __name__ == "__main__":
    main()
