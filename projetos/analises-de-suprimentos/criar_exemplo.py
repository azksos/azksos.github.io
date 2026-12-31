"""Recria dados.xlsx com dados fictícios. APAGA o atual."""
import random
from datetime import date, timedelta
from pathlib import Path

from openpyxl import Workbook

from comum import enfeitar

random.seed(11)
SAZONAL = [0.7, 0.7, 0.8, 0.9, 1.1, 1.4, 1.5, 1.3, 1.0, 0.9, 0.9, 0.8]
# código, descrição, custo, estoque, mínimo atual, consumo mensal, padrão, fornecedores
ITENS = [
    ("MRO-01", "Luva de proteção (par)", 6.8, 420, 150, 380, "estavel", "ABC"),
    ("MRO-02", "Filtro de óleo", 48.0, 60, 40, 55, "estavel", "AB"),
    ("MRO-03", "Rolamento 6204", 28.0, 95, 15, 34, "tendencia", "BD"),
    ("MRO-04", "Óleo lubrificante 20 L", 312.0, 21, 10, 18, "sazonal", "ACD"),
    ("MRO-05", "Correia em V", 37.5, 210, 60, 22, "estavel", "AB"),
    ("MRO-06", "Disco de corte", 5.4, 900, 200, 260, "sazonal", "BC"),
    ("MRO-07", "Sensor indutivo", 189.0, 7, 5, 8, "tendencia", "AD"),
    ("MRO-08", "Parafuso M10 (cento)", 41.0, 130, 30, 45, "estavel", "CD"),
    ("MRO-09", "Válvula solenoide", 265.0, 34, 8, 4, "irregular", "AB"),
    ("MRO-10", "Contator 25 A", 142.0, 48, 10, 6, "parou", "AD"),
    ("MRO-11", "Mangueira hidráulica (m)", 33.0, 75, 50, 70, "estavel", "BC"),
    ("MRO-12", "Graxa 1 kg", 29.9, 88, 25, 40, "tendencia", "CD"),
]
# preço relativo, prazo prometido, chance de atrasar, chance de vir incompleto, chance de rejeição
FORN = {"A": (1.10, 10, 0.06, 0.04, 0.01), "B": (1.00, 14, 0.14, 0.08, 0.03),
        "C": (0.93, 18, 0.42, 0.20, 0.07), "D": (1.04, 12, 0.10, 0.05, 0.02)}
meses = [date(2025 + m // 12, m % 12 + 1, 1) for m in range(24)]

wb = Workbook()
wi, wc, wp = wb.active, wb.create_sheet("Consumo"), wb.create_sheet("Pedidos")
wi.title = "Itens"
wi.append(["Código", "Descrição", "Custo (R$)", "Estoque atual", "Mínimo atual"])
wc.append(["Mês", "Código", "Quantidade"])
wp.append(["Pedido", "Fornecedor", "Código", "Data do pedido", "Data prometida", "Data recebida",
           "Qtd. pedida", "Qtd. recebida", "Qtd. rejeitada", "Preço unit. (R$)"])
num = 0
for cod, desc, custo, estoque, minimo, base, padrao, forns in ITENS:
    wi.append([cod, desc, custo, estoque, minimo])
    for i, mes in enumerate(meses):
        q = base * random.gauss(1, 0.09)
        if padrao == "sazonal":
            q *= SAZONAL[mes.month - 1]
        elif padrao == "tendencia":
            q *= 0.72 + 0.025 * i
        elif padrao == "irregular":
            q = random.choice([0, 0, 2, 4, 9, 12])
        elif padrao == "parou" and i >= 15:
            q = 0
        q = max(0, round(q))
        wc.append([mes, cod, q])
        if q == 0 or (custo > 100 and i % 2):
            continue
        f = random.choice(forns)
        fator, prazo, atrasa, falta, rejeita = FORN[f]
        num += 1
        pedido = mes + timedelta(random.randint(1, 9))
        prometida = pedido + timedelta(prazo)
        recebida = prometida + timedelta(random.randint(2, 15) if random.random() < atrasa else -random.randint(0, 3))
        qtd = q * (2 if custo > 100 else 1)
        rec = max(1, round(qtd * 0.8)) if random.random() < falta else qtd
        rej = max(1, round(rec * 0.1)) if random.random() < rejeita * 3 else 0
        if recebida > date(2026, 12, 31):   # ainda não chegou: pedido em aberto
            recebida, rec, rej = None, 0, 0
        preco = round(custo * fator * (0.94 + 0.0025 * i) * random.gauss(1, 0.015), 2)
        wp.append([f"PC-{num:04}", f"Fornecedor {f}", cod, pedido, prometida, recebida, qtd, rec, rej, preco])
enfeitar(wb)
for col in "DEF":
    for c in wp[col][1:]:
        c.number_format = "dd/mm/yyyy"
for c in wc["A"][1:]:
    c.number_format = "mm/yyyy"
wb.save(Path(__file__).resolve().parent / "dados.xlsx")
