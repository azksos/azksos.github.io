"""PROJETO 4 - Inventário.

  python 4_inventario.py gerar      cria a folha de contagem (sem mostrar o saldo)
  python 4_inventario.py comparar   gera o relatório de divergências
  python 4_inventario.py ajustar    lança os ajustes na planilha
Pare as movimentações entre gerar a folha e terminar a contagem.
"""
import sys
from datetime import date, datetime

from openpyxl import Workbook, load_workbook
from openpyxl.styles import PatternFill

import almox as a

PASTA_INV = a.SAIDA / "inventario"


def gerar():
    wb = a.abrir()
    prods = a.produtos(wb)
    saldo = a.saldos(prods, a.movimentos(wb))
    novo = Workbook()
    ws = novo.active
    ws.title = "Contagem"
    a.cabecalho(ws, 1, ["Local", "Código", "Descrição", "Un.", "Contagem", "Observação"],
                [12, 12, 38, 8, 12, 30])
    sis = novo.create_sheet("Sistema")
    sis.sheet_state = "hidden"
    sis.append(["Código", "Saldo na geração"])
    for i, p in enumerate(sorted(prods.values(), key=lambda p: (p["local"], p["codigo"])), 2):
        for col, v in enumerate([p["local"], p["codigo"], p["descricao"], p["unidade"]], 1):
            ws.cell(i, col, v)
        ws.cell(i, 5).fill = PatternFill("solid", fgColor="FFFF00")
        sis.append([p["codigo"], saldo[p["codigo"]]])
    ws.freeze_panes = "A2"
    ws.print_title_rows = "1:1"
    ws.page_setup.fitToWidth, ws.page_setup.fitToHeight = 1, 0
    ws.sheet_properties.pageSetUpPr.fitToPage = True
    a.fonte_padrao(novo)
    arq = PASTA_INV / f"contagem_{datetime.now():%Y-%m-%d_%H%M%S}.xlsx"
    a.salvar(novo, arq)
    print(f"Folha criada: {arq.name}. Preencha a coluna amarela e salve.")


def divergencias():
    folhas = sorted(PASTA_INV.glob("contagem_*.xlsx"))
    if not folhas:
        sys.exit("ERRO: rode antes 'gerar'.")
    arq = folhas[-1]
    f = load_workbook(arq, data_only=True)
    sistema = {a.texto(r[0]): r[1] for r in f["Sistema"].iter_rows(min_row=2, values_only=True)}
    wb = a.abrir()
    prods = a.produtos(wb)
    difs, vazios, contados = [], 0, 0
    for n, r in enumerate(f["Contagem"].iter_rows(min_row=2, max_col=5, values_only=True), 2):
        cod = a.texto(r[1])
        if not cod:
            continue
        if r[4] in (None, ""):   # vazio = não contado, diferente de zero
            vazios += 1
            continue
        cont = a.numero(r[4], f"{arq.name}, linha {n}")
        if cont < 0 or cod not in prods:
            sys.exit(f"ERRO: contagem negativa ou código desconhecido na linha {n}")
        contados += 1
        if abs(cont - sistema[cod]) > 1e-6:
            difs.append((prods[cod], sistema[cod], cont))
    print(f"Folha {arq.name}: {len(difs)} divergência(s), {vazios} item(ns) sem contagem.")
    if contados:
        print(f"Acuracidade: {(contados - len(difs)) / contados:.1%} dos itens contados bateram com o sistema.")
    return arq, wb, difs


def comparar():
    arq, _, difs = divergencias()
    if not difs:
        return
    rel = Workbook()
    ws = rel.active
    ws.title = "Divergências"
    a.cabecalho(ws, 1, ["Código", "Descrição", "Sistema", "Contado", "Diferença", "Custo unit. (R$)", "Impacto (R$)"],
                [12, 38, 12, 12, 12, 16, 16])
    for i, (p, s, c) in enumerate(difs, 2):
        for col, v in enumerate([p["codigo"], p["descricao"], s, c, f"=D{i}-C{i}", p["custo"], f"=E{i}*F{i}"], 1):
            ws.cell(i, col, v)
        ws.cell(i, 6).number_format = ws.cell(i, 7).number_format = "#,##0.00"
        print(f"  {p['codigo']} {p['descricao']}: sistema {s:g}, contado {c:g}, diferença {c - s:+g}")
    fim = len(difs) + 1
    ws.cell(fim + 1, 6, "Total")
    ws.cell(fim + 1, 7, f"=SUM(G2:G{fim})").number_format = "#,##0.00"
    a.fonte_padrao(rel)
    a.salvar(rel, PASTA_INV / arq.name.replace("contagem", "divergencias"))


def ajustar():
    arq, wb, difs = divergencias()
    doc = arq.stem.replace("contagem", "INV").upper()
    if doc in {m["documento"] for m in a.movimentos(wb)}:
        sys.exit("Este inventário já foi ajustado.")
    if not difs:
        return
    if input("Lançar os ajustes na planilha? (S/N) ").strip().upper() != "S":
        sys.exit("Cancelado.")
    a.gravar_movimentos(wb, [(date.today(), "Ajuste", p["codigo"], round(c - s, 4), "Inventário", doc, "Inventário")
                             for p, s, c in difs])
    a.salvar_planilha(wb)
    print("Ajustes lançados.")


acoes = {"gerar": gerar, "comparar": comparar, "ajustar": ajustar}
if len(sys.argv) != 2 or sys.argv[1] not in acoes:
    sys.exit(__doc__)
acoes[sys.argv[1]]()
