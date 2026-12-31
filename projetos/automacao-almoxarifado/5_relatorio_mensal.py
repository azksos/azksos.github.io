"""PROJETO 5 - Relatório mensal: resumo, consumo por setor, curva ABC e itens parados.

  python 5_relatorio_mensal.py            mês atual
  python 5_relatorio_mensal.py 2026-11    mês escolhido
ABC: consumo em R$ dos 12 meses até o mês (A até 80%, B até 95%, C o resto).
Valores pelo custo atual do cadastro.
"""
import calendar
import sys
from collections import defaultdict
from datetime import date, datetime

from openpyxl import Workbook
from openpyxl.chart import BarChart, Reference
from openpyxl.styles import Font

import almox as a

try:
    ref = datetime.strptime(sys.argv[1], "%Y-%m").date() if len(sys.argv) > 1 else date.today()
except ValueError:
    sys.exit("Use o formato AAAA-MM, por exemplo 2026-11")
ini = ref.replace(day=1)
fim = ref.replace(day=calendar.monthrange(ref.year, ref.month)[1])
ini12 = date(ini.year - (ini.month < 12), ini.month % 12 + 1, 1)

wb = a.abrir()
prods = a.produtos(wb)
movs = [m for m in a.movimentos(wb) if m["data"] <= fim]
saldo = a.saldos(prods, movs)
setor, consumo, ultima, anterior = defaultdict(float), defaultdict(float), {}, 0.0
ini_ant = date(ini.year - (ini.month == 1), (ini.month - 2) % 12 + 1, 1)
for m in movs:
    if m["tipo"] != "SAÍDA" or m["codigo"] not in prods:
        continue
    c = m["codigo"]
    ultima[c] = max(m["data"], ultima.get(c, m["data"]))
    if m["data"] >= ini:
        setor[m["setor"]] += m["qtd"] * prods[c]["custo"]
    elif m["data"] >= ini_ant:
        anterior += m["qtd"] * prods[c]["custo"]
    if m["data"] >= ini12:
        consumo[c] += m["qtd"]

rel = Workbook()
ws = rel.active
ws.title = "Consumo por setor"
ws["A1"] = f"Consumo por setor em {ini:%m/%Y}"
ws["A1"].font = Font(name=a.FONTE, size=14, bold=True)
a.cabecalho(ws, 3, ["Setor", "Consumo (R$)", "% do total"], [24, 16, 12])
linhas = sorted(setor.items(), key=lambda x: -x[1])
u = 3 + len(linhas)
for i, (s, v) in enumerate(linhas, 4):
    ws.cell(i, 1, s)
    ws.cell(i, 2, round(v, 2)).number_format = "#,##0.00"
    ws.cell(i, 3, f"=IF($B${u + 1}=0,0,B{i}/$B${u + 1})").number_format = "0.0%"
if linhas:
    ws.cell(u + 1, 1, "Total").font = Font(name=a.FONTE, bold=True)
    ws.cell(u + 1, 2, f"=SUM(B4:B{u})").number_format = "#,##0.00"
    g = BarChart()
    g.type, g.title, g.legend, g.roundedCorners = "bar", "Consumo por setor (R$)", None, False
    g.add_data(Reference(ws, min_col=2, min_row=4, max_row=u))
    g.set_categories(Reference(ws, min_col=1, min_row=4, max_row=u))
    g.title.overlay = False
    g.x_axis.delete = g.y_axis.delete = False
    g.x_axis.scaling.orientation = "maxMin"
    g.y_axis.number_format = "#,##0"
    g.y_axis.majorGridlines = None
    g.gapWidth, g.width, g.height = 60, 18, 8
    g.series[0].graphicalProperties.solidFill = "1F4E78"
    ws.add_chart(g, "E3")
else:
    ws["A4"] = "Sem saídas no mês."

ws = rel.create_sheet("Curva ABC")
a.cabecalho(ws, 1, ["Código", "Descrição", "Consumo 12 meses", "Custo unit. (R$)", "Valor (R$)", "% acumulado", "Classe"],
            [12, 38, 14, 14, 14, 14, 10])
ordem = sorted(prods, key=lambda c: -consumo[c] * prods[c]["custo"])
n = len(ordem) + 1
for i, c in enumerate(ordem, 2):
    vals = [c, prods[c]["descricao"], consumo[c], prods[c]["custo"], f"=C{i}*D{i}",
            f"=IF(SUM($E$2:$E${n})=0,0,SUM($E$2:E{i})/SUM($E$2:$E${n}))",
            # classifica pelo acumulado ANTES do item: o que cruza os 80% ainda é A
            f'=IF(E{i}=0,"C",IF(F{i}-E{i}/SUM($E$2:$E${n})<0.8,"A",IF(F{i}-E{i}/SUM($E$2:$E${n})<0.95,"B","C")))']
    for col, v in enumerate(vals, 1):
        ws.cell(i, col, v)
    ws.cell(i, 4).number_format = ws.cell(i, 5).number_format = "#,##0.00"
    ws.cell(i, 6).number_format = "0.0%"
ws.freeze_panes = "A2"

ws = rel.create_sheet("Itens parados")
a.cabecalho(ws, 1, ["Código", "Descrição", "Saldo", "Última saída", "Custo unit. (R$)", "Valor parado (R$)"],
            [12, 38, 12, 14, 16, 18])
base, i = min(fim, date.today()), 1
for c, p in prods.items():
    if saldo[c] > 0 and (c not in ultima or (base - ultima[c]).days > 90):
        i += 1
        for col, v in enumerate([c, p["descricao"], saldo[c], ultima.get(c, "Nunca"), p["custo"], f"=C{i}*E{i}"], 1):
            ws.cell(i, col, v)
        ws.cell(i, 4).number_format = "dd/mm/yyyy"
        ws.cell(i, 5).number_format = ws.cell(i, 6).number_format = "#,##0.00"
parados = i - 1
ws.cell(i + 2, 1, "Critério: com saldo e sem saída há mais de 90 dias.")

ws = rel.create_sheet("Resumo", 0)
ws["A1"] = f"Resumo de {ini:%m/%Y}"
ws["A1"].font = Font(name=a.FONTE, size=14, bold=True)
a.cabecalho(ws, 3, ["Indicador", "Valor"], [44, 18])
resumo = [("Consumo do mês (R$)", round(sum(setor.values()), 2), "#,##0.00"),
          ("Consumo do mês anterior (R$)", round(anterior, 2), "#,##0.00"),
          ("Variação", '=IF(B5=0,"-",B4/B5-1)', "+0.0%;-0.0%;0.0%"),
          ("Valor em estoque no fim do período (R$)", round(sum(saldo[c] * p["custo"] for c, p in prods.items()), 2), "#,##0.00"),
          ("Itens no mínimo ou abaixo", sum(saldo[c] <= p["minimo"] for c, p in prods.items()), "0"),
          ("Itens parados há mais de 90 dias", parados, "0")]
for i, (nome, valor, fmt) in enumerate(resumo, 4):
    ws.cell(i, 1, nome)
    ws.cell(i, 2, valor).number_format = fmt
a.fonte_padrao(rel)
arq = a.SAIDA / f"relatorio_{ini:%Y-%m}.xlsx"
a.salvar(rel, arq)
print(f"Relatório criado: {arq.name}. Consumo do mês: R$ {sum(setor.values()):.2f}; itens parados: {parados}")
