"""Leitura dos dados, parâmetros e gravação dos relatórios."""
import os
import sys
from collections import defaultdict
from datetime import date, datetime, timedelta
from pathlib import Path

from openpyxl import Workbook, load_workbook
from openpyxl.chart import BarChart, Reference
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter

PASTA = Path(os.environ.get("SUPRIMENTOS_PASTA") or Path(__file__).resolve().parent)

# Premissas: ajuste para a realidade da sua empresa
NIVEL_SERVICO = {"A": 0.98, "B": 0.95, "C": 0.90}   # chance de não faltar durante a reposição
CUSTO_POR_PEDIDO = 80.0      # R$ para emitir, receber e pagar um pedido
CUSTO_DE_MANTER = 0.20       # por ano, sobre o valor em estoque
MESES_PARADO = 6             # sem consumo por este tempo = item parado
OTIF_MINIMO = 0.80           # só compara preço com fornecedor que entrega bem
PESOS = {"prazo": 0.4, "completo": 0.2, "qualidade": 0.2, "preco": 0.2}


def _dia(v, onde):
    if isinstance(v, datetime):
        return v.date()
    if isinstance(v, date):
        return v
    sys.exit(f"ERRO: data inválida em {onde}: {v!r}")


def _num(v, onde):
    if isinstance(v, bool) or not isinstance(v, (int, float)) or v < 0:
        sys.exit(f"ERRO: número inválido em {onde}: {v!r}")
    return v


def ler():
    """Devolve (itens, meses, consumo, pedidos). Mês sem linha de consumo conta como zero."""
    arq = PASTA / "dados.xlsx"
    if not arq.exists():
        sys.exit(f"ERRO: não encontrei {arq}")
    wb = load_workbook(arq, data_only=True)
    itens = {}
    for n, r in enumerate(wb["Itens"].iter_rows(min_row=2, max_col=5, values_only=True), 2):
        if r[0]:
            o = f"Itens, linha {n}"
            itens[r[0]] = dict(codigo=r[0], descricao=r[1], custo=_num(r[2], o), estoque=_num(r[3], o), minimo=_num(r[4], o))
    soma = defaultdict(float)
    for n, r in enumerate(wb["Consumo"].iter_rows(min_row=2, max_col=3, values_only=True), 2):
        if r[1]:
            o = f"Consumo, linha {n}"
            if r[1] not in itens:
                sys.exit(f"ERRO: {r[1]} não está na aba Itens ({o})")
            soma[r[1], _dia(r[0], o).replace(day=1)] += _num(r[2], o)
    if not soma:
        sys.exit("ERRO: a aba Consumo está vazia")
    mes, fim, meses = min(m for _, m in soma), max(m for _, m in soma), []
    while mes <= fim:
        meses.append(mes)
        mes = (mes + timedelta(32)).replace(day=1)
    consumo = {c: [soma[c, m] for m in meses] for c in itens}
    pedidos = []
    for n, r in enumerate(wb["Pedidos"].iter_rows(min_row=2, max_col=10, values_only=True), 2):
        if r[0]:
            o = f"Pedidos, linha {n}"
            if r[2] not in itens:
                sys.exit(f"ERRO: {r[2]} não está na aba Itens ({o})")
            pedidos.append(dict(pedido=r[0], fornecedor=r[1], codigo=r[2], data=_dia(r[3], o), prometida=_dia(r[4], o),
                                recebida=_dia(r[5], o) if r[5] else None, qtd=_num(r[6], o), recebido=_num(r[7] or 0, o),
                                rejeitado=_num(r[8] or 0, o), preco=_num(r[9], o)))
    return itens, meses, consumo, pedidos


def enfeitar(wb):
    for ws in wb:
        for linha in ws.iter_rows():
            for c in linha:
                c.font = Font(name="Arial", size=10)
        for c in ws[1]:
            c.font = Font(name="Arial", size=10, bold=True, color="FFFFFF")
            c.fill = PatternFill("solid", fgColor="1F4E78")
            c.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
        for i, coluna in enumerate(ws.iter_cols(min_row=2), 1):
            maior = max((len(str(c.value)) for c in coluna if c.value is not None and not str(c.value).startswith("=")), default=0)
            ws.column_dimensions[get_column_letter(i)].width = min(48, max(14, maior + 3))
        ws.freeze_panes = "A2"


def gravar(nome, abas, notas, grafico=None):
    """abas: {título: (cabeçalho, linhas, {coluna: formato}, [colunas com total])}. grafico: (aba, col rótulo, col valor, título)."""
    wb = Workbook()
    wb.remove(wb.active)
    totais = []
    for titulo, (cab, linhas, formatos, somar) in abas.items():
        ws = wb.create_sheet(titulo)
        ws.append(cab)
        for linha in linhas:
            ws.append(linha)
        fim = len(linhas) + 1
        if somar and linhas:
            ws.cell(fim + 1, 1, "Total")
            for nome_col in somar:
                j = cab.index(nome_col) + 1
                letra = get_column_letter(j)
                ws.cell(fim + 1, j, f"=SUM({letra}2:{letra}{fim})")
            totais.append((ws, fim + 1))
        for nome_col, fmt in formatos.items():
            for c in ws[get_column_letter(cab.index(nome_col) + 1)][1:]:
                c.number_format = fmt
    ws = wb.create_sheet("Como ler")
    ws.append(["Como ler este relatório"])
    for nota in notas:
        ws.append([nota])
    enfeitar(wb)
    ws.column_dimensions["A"].width = 110
    for aba, lin in totais:
        for c in aba[lin]:
            c.font = Font(name="Arial", size=10, bold=True)
    if grafico and abas[grafico[0]][1]:
        titulo, rotulo, valor, texto = grafico
        ws, (cab, linhas, *_) = wb[titulo], abas[titulo]
        g = BarChart()
        g.type, g.title, g.legend, g.roundedCorners = "bar", texto, None, False
        g.title.overlay = False
        g.add_data(Reference(ws, min_col=cab.index(valor) + 1, min_row=2, max_row=len(linhas) + 1))
        g.set_categories(Reference(ws, min_col=cab.index(rotulo) + 1, min_row=2, max_row=len(linhas) + 1))
        g.x_axis.delete = g.y_axis.delete = False
        g.x_axis.scaling.orientation, g.y_axis.majorGridlines, g.gapWidth = "maxMin", None, 50
        g.series[0].graphicalProperties.solidFill = "1F4E78"
        g.width, g.height = 20, 9
        ws.add_chart(g, f"A{len(linhas) + 5}")
    saida = PASTA / "saida"
    saida.mkdir(exist_ok=True)
    try:
        wb.save(saida / f"{nome}.xlsx")
    except PermissionError:
        sys.exit(f"ERRO: feche {nome}.xlsx no Excel e rode de novo.")
    print(f"Criado: saida/{nome}.xlsx")


def reais(v):
    return "R$ " + f"{v:,.2f}".replace(",", "_").replace(".", ",").replace("_", ".")
