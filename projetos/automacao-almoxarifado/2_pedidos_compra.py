"""PROJETO 2 - Estoque mínimo: gera um pedido de compra por fornecedor.

Pede o que falta para chegar ao máximo quando saldo + já pedido <= mínimo.
Mostra para quantos dias o saldo dura, pelo consumo dos últimos 90 dias.
No fim, pergunta se deve marcar os itens como pedidos, para não pedir de novo.
"""
import re
import unicodedata
from collections import defaultdict
from datetime import date, timedelta

from openpyxl import Workbook
from openpyxl.styles import Font

import almox as a

wb = a.abrir()
prods = a.produtos(wb)
movs = a.movimentos(wb)
saldo = a.saldos(prods, movs)
saidas = defaultdict(float)
for m in movs:
    if m["tipo"] == "SAÍDA" and date.today() - timedelta(90) <= m["data"] <= date.today():
        saidas[m["codigo"]] += m["qtd"]


def duracao(c):
    return f"{max(0, saldo[c]) / (saidas[c] / 90):.0f} dia(s)" if saidas[c] else "sem consumo recente"


por_forn = defaultdict(list)
for c, p in prods.items():
    disponivel = saldo[c] + p["pedido"]
    if disponivel <= p["minimo"] and p["maximo"] > disponivel:
        por_forn[p["fornecedor"]].append((p, saldo[c], p["maximo"] - disponivel))

pasta = a.SAIDA / "pedidos"
fila = []
for forn, itens in sorted(por_forn.items()):
    ped = Workbook()
    ws = ped.active
    ws.title = "Pedido"
    ws["A1"] = f"Pedido de compra: {forn}"
    ws["A1"].font = Font(name=a.FONTE, size=14, bold=True)
    ws["A2"] = f"Data: {date.today():%d/%m/%Y}. Custos conforme cadastro; confirmar com o fornecedor."
    a.cabecalho(ws, 4, ["Código", "Descrição", "Un.", "Quantidade", "Custo unit. (R$)", "Total (R$)"],
                [12, 38, 8, 13, 16, 16])
    for i, (p, _, q) in enumerate(itens, 5):
        for col, v in enumerate([p["codigo"], p["descricao"], p["unidade"], q, p["custo"], f"=D{i}*E{i}"], 1):
            ws.cell(i, col, v)
        ws.cell(i, 5).number_format = ws.cell(i, 6).number_format = "#,##0.00"
    fim = 4 + len(itens)
    ws.cell(fim + 1, 5, "Total").font = Font(name=a.FONTE, bold=True)
    t = ws.cell(fim + 1, 6, f"=SUM(F5:F{fim})")
    t.font, t.number_format = Font(name=a.FONTE, bold=True), "#,##0.00"
    a.fonte_padrao(ped)
    limpo = unicodedata.normalize("NFKD", forn).encode("ascii", "ignore").decode()
    limpo = re.sub(r"\W+", "_", limpo).strip("_")
    arq = pasta / f"pedido_{limpo}_{date.today():%Y-%m-%d}.xlsx"
    a.salvar(ped, arq)
    total = sum(q * p["custo"] for p, _, q in itens)
    print(f"\n{forn}: {len(itens)} item(ns), R$ {total:.2f} -> {arq.name}")
    for p, s, q in itens:
        print(f"  {p['codigo']} {p['descricao']}: saldo {s:g}, mínimo {p['minimo']:g}, dura {duracao(p['codigo'])}, pedir {q:g}")
    email = next((p["email"] for p, _, _ in itens if p["email"]), "")
    fila.append(f"{email}\t{forn}\t{arq}")

pasta.mkdir(parents=True, exist_ok=True)
# UTF-16 para o VBS ler acentos corretamente
(pasta / "fila_emails.txt").write_text("\n".join(fila), encoding="utf-16")
if not fila:
    print("Nenhum item abaixo do mínimo.")
else:
    if input("\nMarcar estes itens como já pedidos na planilha? (S/N) ").strip().upper() == "S":
        for itens in por_forn.values():
            for p, _, q in itens:
                a.somar_pedido(wb, p["codigo"], q)
        a.salvar_planilha(wb)
        print("Itens marcados. A quantidade é baixada quando a entrada for lançada.")
    print("Para criar os e-mails como rascunho: 2b_rascunhos_outlook.vbs")
