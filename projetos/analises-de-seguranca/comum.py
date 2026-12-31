"""Leitura dos dados, regras e gravação dos relatórios."""
import os
import sys
from datetime import date, datetime
from pathlib import Path

from openpyxl import Workbook, load_workbook
from openpyxl.chart import BarChart, Reference
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter

PASTA = Path(os.environ.get("SEGURANCA_PASTA") or Path(__file__).resolve().parent)

# Regras: ajuste para a realidade da sua empresa
FALHAS_FORCA_BRUTA, JANELA_FORCA_BRUTA = 8, 10     # falhas do mesmo IP no mesmo usuário, em minutos
USUARIOS_VARREDURA, JANELA_VARREDURA = 5, 30       # usuários diferentes com falha a partir do mesmo IP, em minutos
JANELA_INVASAO = 60                                # login certo do IP atacante até tantos minutos depois
PESOS = {"cvss": 0.40, "explorada": 0.25, "exposta": 0.20, "criticidade": 0.15}
PRAZOS = [(80, 7), (60, 30), (40, 60), (0, 90)]    # prioridade mínima, dias para corrigir
DIAS_INATIVO = 90
CONFLITOS = [("Cadastrar fornecedor", "Pagar fornecedor"), ("Criar pedido", "Aprovar pedido"), ("Movimentar estoque", "Ajustar inventário")]
DOMINIOS_CONFIAVEIS = ["empresa.example", "banco.example", "transportes.example"]
CORTE_BLOQUEAR, CORTE_REVISAR = 50, 25
DIAS_TESTE_BACKUP = 180


def ler(aba, colunas):
    """Lê uma aba como lista de dicionários e confere se as colunas existem."""
    arq = PASTA / "dados.xlsx"
    if not arq.exists():
        sys.exit(f"ERRO: não encontrei {arq}")
    linhas = list(load_workbook(arq, data_only=True)[aba].iter_rows(values_only=True))
    faltam = [c for c in colunas if c not in linhas[0]]
    if faltam:
        sys.exit(f"ERRO: faltam colunas na aba {aba}: {', '.join(faltam)}")
    return [dict(zip(linhas[0], r)) for r in linhas[1:] if r[0] not in (None, "")]


def agora():
    """Data de referência: a da aba Referência ou, se estiver vazia, o momento atual."""
    v = ler("Referência", ["Item", "Valor"])[0]["Valor"]
    if v in (None, ""):
        return datetime.now()
    if not isinstance(v, datetime):
        sys.exit(f"ERRO: data de referência inválida: {v!r}")
    return v


def dias(ate, desde):
    """Dias entre duas datas; None se a primeira data não existir (nunca aconteceu)."""
    if desde in (None, ""):
        return None
    if not isinstance(desde, (date, datetime)):
        sys.exit(f"ERRO: data inválida: {desde!r}")
    return (ate.date() - (desde.date() if isinstance(desde, datetime) else desde)).days


def sim(v):
    """Só 'Sim' conta como sim. Vazio ou outra resposta conta como não, que é o lado seguro."""
    return str(v or "").strip().lower() in ("sim", "s")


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
