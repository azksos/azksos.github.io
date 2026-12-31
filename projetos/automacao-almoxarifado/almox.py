"""Funções compartilhadas pelos projetos do almoxarifado."""
import os
import shutil
import sys
from collections import defaultdict
from datetime import date, datetime
from pathlib import Path

from openpyxl import load_workbook
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter

# ALMOX_PASTA permite usar outra pasta de dados (os testes usam isso)
PASTA = Path(os.environ.get("ALMOX_PASTA") or Path(__file__).resolve().parent)
PLANILHA = PASTA / "almoxarifado.xlsx"
SAIDA = PASTA / "saida"
FONTE = "Arial"


def texto(v):
    """Código como texto: 1001.0 vira '1001', None vira ''."""
    if v is None:
        return ""
    if isinstance(v, float) and v.is_integer():
        v = int(v)
    return str(v).strip().upper()


def numero(v, onde):
    if v is None or v == "":
        return 0.0
    if isinstance(v, bool) or not isinstance(v, (int, float)):
        sys.exit(f"ERRO: valor não numérico em {onde}: {v!r}")
    return float(v)


def abrir():
    if not PLANILHA.exists():
        sys.exit(f"ERRO: não encontrei {PLANILHA}")
    return load_workbook(PLANILHA)


def produtos(wb):
    """Lê a aba Produtos: {codigo: dados}."""
    itens = {}
    for n, r in enumerate(wb["Produtos"].iter_rows(min_row=2, max_col=11, values_only=True), 2):
        cod = texto(r[0])
        if not cod:
            continue
        if cod in itens:
            sys.exit(f"ERRO: código {cod} repetido na aba Produtos (linha {n})")
        o = f"Produtos, linha {n}"
        itens[cod] = dict(
            codigo=cod, descricao=r[1] or "", unidade=r[2] or "", local=str(r[3] or ""),
            inicial=numero(r[4], o), minimo=numero(r[5], o), maximo=numero(r[6], o),
            custo=numero(r[7], o), fornecedor=r[8] or "SEM FORNECEDOR", email=r[9] or "",
            pedido=numero(r[10], o))
    return itens


def movimentos(wb):
    """Lê a aba Movimentos como lista de dicionários."""
    lista = []
    for n, r in enumerate(wb["Movimentos"].iter_rows(min_row=2, max_col=7, values_only=True), 2):
        if not texto(r[2]):
            continue
        d = r[0].date() if isinstance(r[0], datetime) else r[0]
        if not isinstance(d, date):
            sys.exit(f"ERRO: data inválida em Movimentos, linha {n}: {r[0]!r}")
        tipo = texto(r[1])
        if tipo not in ("ENTRADA", "SAÍDA", "AJUSTE"):
            sys.exit(f"ERRO: tipo inválido em Movimentos, linha {n}: {r[1]!r}")
        lista.append(dict(data=d, tipo=tipo, codigo=texto(r[2]),
                          qtd=numero(r[3], f"Movimentos, linha {n}"),
                          setor=r[4] or "Não informado", documento=texto(r[5])))
    return lista


def saldos(prods, movs):
    s = defaultdict(float, {c: p["inicial"] for c, p in prods.items()})
    for m in movs:
        if m["codigo"] not in prods:
            print(f"AVISO: {m['codigo']} está em Movimentos, mas não em Produtos")
        s[m["codigo"]] += -m["qtd"] if m["tipo"] == "SAÍDA" else m["qtd"]
    return {c: round(v, 4) for c, v in s.items()}


def gravar_movimentos(wb, linhas):
    """Acrescenta linhas (data, tipo, codigo, qtd, setor, documento, responsavel)."""
    ws = wb["Movimentos"]
    lin = ws.max_row
    while lin > 1 and ws.cell(lin, 3).value in (None, ""):
        lin -= 1
    for dados in linhas:
        lin += 1
        for col, v in enumerate(dados, 1):
            c = ws.cell(lin, col, v)
            c.font = Font(name=FONTE, size=10)
        ws.cell(lin, 1).number_format = "dd/mm/yyyy"


def somar_pedido(wb, codigo, qtd):
    """Soma qtd à coluna "Já pedido"; negativo quando o material chega. Nunca fica abaixo de zero."""
    ws = wb["Produtos"]
    for lin in range(2, ws.max_row + 1):
        if texto(ws.cell(lin, 1).value) == codigo:
            atual = numero(ws.cell(lin, 11).value, f"Produtos, linha {lin}")
            ws.cell(lin, 11).value = max(0, round(atual + qtd, 4))
            return


def salvar_planilha(wb):
    """Faz uma cópia de segurança e salva a planilha principal."""
    bkp = PASTA / "backup"
    bkp.mkdir(exist_ok=True)
    shutil.copy2(PLANILHA, bkp / f"almoxarifado_{datetime.now():%Y%m%d_%H%M%S}.xlsx")
    salvar(wb, PLANILHA)


def salvar(wb, caminho):
    caminho.parent.mkdir(parents=True, exist_ok=True)
    try:
        wb.save(caminho)
    except PermissionError:
        sys.exit(f"ERRO: feche o arquivo {caminho.name} no Excel e rode de novo.")


def cabecalho(ws, linha, titulos, larguras):
    for i, (t, larg) in enumerate(zip(titulos, larguras), 1):
        c = ws.cell(linha, i, t)
        c.font = Font(name=FONTE, size=10, bold=True, color="FFFFFF")
        c.fill = PatternFill("solid", fgColor="1F4E78")
        c.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
        ws.column_dimensions[get_column_letter(i)].width = larg


def fonte_padrao(wb):
    for ws in wb:
        for row in ws.iter_rows():
            for c in row:
                if c.font.name != FONTE:
                    c.font = Font(name=FONTE, size=10)
