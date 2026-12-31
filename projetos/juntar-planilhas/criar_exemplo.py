"""Recria os arquivos fictícios da pasta entrada, cada um com um formato diferente."""
from datetime import date
from pathlib import Path

from openpyxl import Workbook

entrada = Path(__file__).resolve().parent / "entrada"
entrada.mkdir(exist_ok=True)

wb = Workbook()
for linha in [["Data", "Nota", "Fornecedor", "Valor"], [date(2026, 11, 5), 1001, "Papelaria Exemplo", 1250.5],
              [date(2026, 11, 18), 1002, "Limpeza Modelo", 480], [date(2026, 12, 3), 1003, "Papelaria Exemplo", 936.9],
              [date(2026, 12, 9), 1004, "Peças Teste", 2310]]:
    wb.active.append(linha)
wb.save(entrada / "filial_norte.xlsx")

(entrada / "filial_sul.csv").write_bytes(
    ("NF;Razão social;Vlr. total;Dt. emissão\r\n2001;Peças Teste;R$ 3.120,00;07/11/2026\r\n"
     "2002;Limpeza Modelo;615,40;21/11/2026\r\n1003;PAPELARIA EXEMPLO;936,90;03/12/2026\r\n"
     "2003;Transporte Fictício;1.890,00;31/02/2026\r\n2004;Transporte Fictício;1.890,00;12/12/2026\r\n"
     ).encode("cp1252"))

wb = Workbook()
for linha in [["Despesas da filial Leste"], [], ["Empresa", "Emissão", "Número da nota", "Total (R$)", "Obs."],
              ["Transporte Fictício", "2026-11-11", "3001", "742.30", ""], ["Peças Teste", "2026-12-02", "3002", "a confirmar", ""],
              ["Limpeza Modelo", "2026-12-15", "3003", "528,75", "pago"], ["Total", None, None, "1.271,05", ""]]:
    wb.active.append(linha)
wb.save(entrada / "filial_leste.xlsx")
