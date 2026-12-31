"""Recria almoxarifado.xlsx com dados fictícios. APAGA a planilha atual."""

import random

import almox as a
from datetime import date, timedelta
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill
from openpyxl.formatting.rule import CellIsRule
from openpyxl.worksheet.datavalidation import DataValidation

A, B, C = [("Fornecedor Exemplo " + x, f"vendas.{x.lower()}@example.com") for x in "ABC"]
P = [
    ("EPI001", "Luva nitrílica", "UN", "A-01", 800, 300, 1000, 0.9, A),
    ("EPI002", "Óculos de proteção", "UN", "A-01", 60, 25, 80, 8.5, A),
    ("EPI003", "Capacete de segurança", "UN", "A-02", 30, 10, 40, 32, A),
    ("EPI004", "Protetor auricular", "PAR", "A-02", 300, 100, 400, 1.6, A),
    ("ESC001", "Papel A4 500 folhas", "PCT", "B-01", 90, 30, 120, 27.9, B),
    ("ESC002", "Caneta azul", "UN", "B-01", 150, 50, 200, 1.2, B),
    ("ESC003", "Toner impressora", "UN", "B-02", 8, 3, 10, 189, B),
    ("LIM001", "Detergente 5 L", "GL", "C-01", 25, 10, 40, 22, C),
    ("LIM002", "Papel toalha", "FD", "C-01", 50, 20, 80, 18.5, C),
    ("LIM003", "Saco de lixo 100 L", "PCT", "C-02", 70, 20, 80, 24, C),
    ("MAN001", "Fita isolante 20 m", "RL", "D-01", 60, 20, 80, 6.9, B),
    ("MAN002", "Rolamento 6204", "UN", "D-01", 15, 4, 20, 28, B),
]
wb = Workbook()
ws = wb.active
ws.title = "Leia-me"
for i, t in enumerate(
    [
        "Controle do almoxarifado",
        "Dados de exemplo fictícios: substitua pelos seus.",
        "Produtos: preencha as colunas A a K (cabeçalho azul). L e M são calculadas.",
        "Movimentos: Tipo deve ser Entrada, Saída ou Ajuste. Ajuste aceita quantidade negativa.",
        "Saldo = estoque inicial + entradas - saídas + ajustes.",
        "Situação COMPRAR: saldo + já pedido menor ou igual ao mínimo.",
        "De-Para: liga o código do fornecedor na NF-e ao seu código. Fator = unidades de estoque por unidade da nota.",
    ],
    1,
):
    ws.cell(i, 1, t).font = Font(name="Arial", size=14 if i == 1 else 10, bold=i == 1)
ws.column_dimensions["A"].width = 100
ws = wb.create_sheet("Produtos")
a.cabecalho(
    ws,
    1,
    [
        "Código",
        "Descrição",
        "Un.",
        "Local",
        "Estoque inicial",
        "Mínimo",
        "Máximo",
        "Custo (R$)",
        "Fornecedor",
        "E-mail do fornecedor",
        "Já pedido",
        "Saldo",
        "Situação",
    ],
    [11, 28, 7, 9, 10, 10, 10, 11, 24, 28, 10, 10, 13],
)
for c in ("L1", "M1"):
    ws[c].fill = PatternFill("solid", fgColor="595959")
for i in range(2, 501):
    if i - 2 < len(P):
        p = P[i - 2]
        for col, v in enumerate([*p[:8], *p[8], 0], 1):
            ws.cell(i, col, v)
    ws.cell(
        i,
        12,
        f'=IF(A{i}="","",E{i}+SUMIFS(Movimentos!$D:$D,Movimentos!$C:$C,A{i},Movimentos!$B:$B,"Entrada")-SUMIFS(Movimentos!$D:$D,Movimentos!$C:$C,A{i},Movimentos!$B:$B,"Saída")+SUMIFS(Movimentos!$D:$D,Movimentos!$C:$C,A{i},Movimentos!$B:$B,"Ajuste"))',
    )
    ws.cell(i, 13, f'=IF(A{i}="","",IF(L{i}+K{i}<=F{i},"COMPRAR","OK"))')
    ws.cell(i, 8).number_format = "#,##0.00"
ws.conditional_formatting.add(
    "M2:M500",
    CellIsRule(
        operator="equal",
        formula=['"COMPRAR"'],
        fill=PatternFill("solid", bgColor="FFC7CE"),
        font=Font(color="9C0006", bold=True),
    ),
)
ws.freeze_panes = "C2"
ws = wb.create_sheet("Movimentos")
a.cabecalho(
    ws,
    1,
    ["Data", "Tipo", "Código", "Quantidade", "Setor / Origem", "Documento", "Responsável"],
    [12, 11, 11, 12, 26, 48, 18],
)
dv = DataValidation(type="list", formula1='"Entrada,Saída,Ajuste"')
ws.add_data_validation(dv)
dv.add("B2:B20000")
ws.freeze_panes = "A2"
random.seed(7)
s = {p[0]: p[4] for p in P}
L = []
d = date(2026, 9, 1)
k = 0
while d <= date(2026, 12, 30):
    if d.weekday() < 5:
        p = random.choice([p for p in P if p[0] != "MAN002"])
        q = max(1, round(p[6] * random.uniform(0.04, 0.13)))
        if q <= s[p[0]]:
            k += 1
            s[p[0]] -= q
            L.append(
                (
                    d,
                    "Saída",
                    p[0],
                    q,
                    random.choice(["Produção", "Manutenção", "Administrativo", "Limpeza"]),
                    f"REQ-{k:04}",
                    "Exemplo",
                )
            )
    if d == date(2026, 11, 3):
        for p in P[4:9]:
            q = p[6] - s[p[0]]
            if q > 0:
                s[p[0]] += q
                L.append((d, "Entrada", p[0], q, p[8][0], "NF-EXEMPLO", "Exemplo"))
    d += timedelta(1)
a.gravar_movimentos(wb, L)
ws = wb.create_sheet("De-Para")
a.cabecalho(
    ws,
    1,
    ["CNPJ/CPF do fornecedor", "Código do fornecedor", "Descrição na nota", "Código interno", "Fator"],
    [24, 22, 40, 16, 10],
)
ws.append(["00000000000000", "LUV-CX", "LUVA NITRILICA CX 100", "EPI001", 100])
a.fonte_padrao(wb)
a.salvar(wb, a.PLANILHA)
