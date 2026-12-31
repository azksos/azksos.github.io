"""Recria modelo.docx e dados.xlsx com dados fictícios. APAGA os atuais."""
from datetime import date
from pathlib import Path

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.shared import Pt
from openpyxl import Workbook
from openpyxl.styles import Font

AQUI = Path(__file__).resolve().parent
doc = Document()
doc.styles["Normal"].font.name, doc.styles["Normal"].font.size = "Arial", Pt(11)
doc.styles["Normal"].paragraph_format.space_after = Pt(10)
doc.core_properties.language = "pt-BR"
p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = p.add_run("Termo de entrega de equipamento nº {{Número}}")
r.bold, r.font.size = True, Pt(16)
p = doc.add_paragraph("Eu, ")
p.add_run("{{Nome}}").bold = True
p.add_run(", do setor {{Setor}}, declaro que recebi em {{Data}} o equipamento abaixo, em perfeito estado de uso.")
t = doc.add_table(rows=2, cols=3, style="Table Grid")
for i, (a, b) in enumerate([("Equipamento", "{{Equipamento}}"), ("Patrimônio", "{{Patrimônio}}"), ("Valor (R$)", "{{Valor}}")]):
    t.rows[0].cells[i].paragraphs[0].add_run(a).bold = True
    t.rows[1].cells[i].text = b
doc.add_paragraph()
doc.add_paragraph("Comprometo-me a cuidar do equipamento e a devolvê-lo quando for solicitado.")
doc.add_paragraph("\n\n_______________________________________\n{{Nome}}")
doc.save(AQUI / "modelo.docx")

wb = Workbook()
ws = wb.active
for linha in [["Número", "Nome", "Setor", "Data", "Equipamento", "Patrimônio", "Valor"],
              [1, "Ana Exemplo", "Compras", date(2026, 12, 1), "Notebook 14 pol.", "PAT-0101", 3890.9],
              [2, "Bruno Modelo", "Expedição", date(2026, 12, 3), "Coletor de dados", "PAT-0102", 2450],
              [3, "Carla Teste", "Manutenção", date(2026, 12, 3), "Furadeira", None, 529.9],
              [4, "Davi Fictício", "Portaria", date(2026, 12, 8), "Rádio comunicador", "PAT-0104", 640]]:
    ws.append(linha)
for linha in ws.iter_rows():
    for c in linha:
        c.font = Font(name="Arial", size=10, bold=c.row == 1)
for lin in range(2, ws.max_row + 1):
    ws.cell(lin, 4).number_format = "dd/mm/yyyy"
    ws.cell(lin, 7).number_format = "#,##0.00"
for col in "ABCDEFG":
    ws.column_dimensions[col].width = 20
wb.save(AQUI / "dados.xlsx")
