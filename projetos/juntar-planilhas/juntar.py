"""Junta planilhas de formatos diferentes em uma só e mostra o que precisa de correção.

Lê todos os .xlsx e .csv da pasta entrada e grava saida/consolidado.xlsx com as abas:
Resumo (por origem e mês), Dados (linhas válidas) e Problemas (o que ficou de fora e por quê).
Os nomes de coluna aceitos ficam em colunas.json. Os arquivos originais não são alterados.
"""
import csv
import json
import os
import re
import sys
import unicodedata
from datetime import date, datetime
from pathlib import Path

from openpyxl import Workbook, load_workbook
from openpyxl.styles import Font, PatternFill
from openpyxl.utils import get_column_letter

AQUI = Path(__file__).resolve().parent
PASTA = Path(os.environ.get("JUNTAR_PASTA") or AQUI)


def simples(v):
    """'  Nº da Nota ' vira 'no da nota': compara textos sem acento, caixa ou pontuação."""
    t = unicodedata.normalize("NFKD", str(v if v is not None else "")).encode("ascii", "ignore").decode()
    return re.sub(r"[^a-z0-9]+", " ", t.lower()).strip()


def ler_valor(v):
    """Aceita 1234.5, '1.234,50', 'R$ 1.234,50' e '1234.50'. '1.234' é lido como mil duzentos e trinta e quatro."""
    if isinstance(v, (int, float)) and not isinstance(v, bool):
        return round(float(v), 2)
    t = re.sub(r"R\$|\s", "", str(v or ""))
    if re.fullmatch(r"-?\d{1,3}(\.\d{3})+(,\d+)?|-?\d+(,\d+)?", t):
        t = t.replace(".", "").replace(",", ".")
    elif not re.fullmatch(r"-?\d+\.\d+", t):
        raise ValueError(f"valor inválido: {v!r}" if t else "valor vazio")
    return round(float(t), 2)


def ler_data(v):
    if isinstance(v, datetime):
        return v.date()
    if isinstance(v, date):
        return v
    t = str(v or "").strip()
    for formato in ("%d/%m/%Y", "%Y-%m-%d", "%d/%m/%y", "%d-%m-%Y", "%d.%m.%Y"):
        try:
            return datetime.strptime(t, formato).date()
        except ValueError:
            pass
    raise ValueError(f"data inválida: {v!r}" if t else "data vazia")


def ler_texto(v):
    if isinstance(v, float) and v.is_integer():
        v = int(v)
    t = " ".join(str(v if v is not None else "").split())
    if not t:
        raise ValueError("campo vazio")
    return t


LEITORES = {"data": ler_data, "valor": ler_valor, "texto": ler_texto}


def linhas_do_arquivo(arq):
    """Devolve [(número da linha, [células])]."""
    if arq.suffix.lower() == ".xlsx":
        wb = load_workbook(arq, data_only=True, read_only=True)
        linhas = [(n, list(r)) for n, r in enumerate(wb.worksheets[0].iter_rows(values_only=True), 1)]
        wb.close()
        return linhas
    bruto = arq.read_bytes()
    try:
        texto = bruto.decode("utf-8-sig")
    except UnicodeDecodeError:
        texto = bruto.decode("cp1252")   # CSV salvo pelo Excel em português
    sep = ";" if texto.count(";") >= texto.count(",") else ","
    leitor = csv.reader(texto.splitlines(), delimiter=sep)
    return [(leitor.line_num, r) for r in leitor]


def achar_cabecalho(linhas, colunas):
    """Procura, nas 15 primeiras linhas, a que contém todas as colunas."""
    melhor = []
    for pos, (_, celulas) in enumerate(linhas[:15]):
        nomes = [simples(c) for c in celulas]
        mapa = {}
        for campo, regra in colunas.items():
            aceitos = {simples(campo), *map(simples, regra["nomes"])}
            achou = next((i for i, nome in enumerate(nomes) if nome in aceitos), None)
            if achou is not None:
                mapa[campo] = achou
        if len(mapa) == len(colunas):
            return pos, mapa, []
        if len(mapa) > len(melhor):
            melhor = list(mapa)
    return None, None, [c for c in colunas if c not in melhor]


def juntar(arquivos, config):
    colunas, chave = config["colunas"], config["identifica_duplicado"]
    dados, problemas, vistos = [], [], {}
    for arq in arquivos:
        try:
            linhas = linhas_do_arquivo(arq)
        except Exception as e:   # arquivo corrompido não pode parar os outros
            problemas.append((arq.name, "", f"não consegui abrir: {e}", ""))
            continue
        pos, mapa, faltam = achar_cabecalho(linhas, colunas)
        if mapa is None:
            problemas.append((arq.name, "", "arquivo ignorado, falta a coluna: " + ", ".join(faltam), ""))
            continue
        for num, celulas in linhas[pos + 1:]:
            if not any(str(c).strip() for c in celulas if c is not None):
                continue
            original = " | ".join(str(c) for c in celulas if c is not None)
            pega = {c: celulas[i] if i < len(celulas) else None for c, i in mapa.items()}
            if any(simples(v) in ("total", "total geral") for v in pega.values()):
                continue   # linha de total do próprio arquivo
            registro, erros = {}, []
            for campo, regra in colunas.items():
                try:
                    registro[campo] = LEITORES[regra["tipo"]](pega[campo])
                except ValueError as e:
                    erros.append(f"{campo}: {e}")
            if erros:
                problemas.append((arq.name, num, "; ".join(erros), original))
                continue
            k = tuple(simples(registro[c]) for c in chave)
            if k in vistos:
                problemas.append((arq.name, num, "duplicado de " + vistos[k], original))
                continue
            vistos[k] = f"{arq.name}, linha {num}"
            dados.append((arq.stem, registro))
    return dados, problemas


def gravar(dados, problemas, colunas, destino):
    wb = Workbook()
    res, wsd, wsp = wb.active, wb.create_sheet("Dados"), wb.create_sheet("Problemas")
    res.title = "Resumo"
    campos = list(colunas)
    wsd.append(["Origem", *campos])
    for origem, r in dados:
        wsd.append([origem, *(r[c] for c in campos)])
    wsp.append(["Arquivo", "Linha", "Motivo", "Conteúdo original"])
    for p in problemas:
        # grava como texto: conteúdo que começa com = não vira fórmula
        wsp.append(p)
        wsp.cell(wsp.max_row, 4).data_type = "s"
    c_data = next(c for c in campos if colunas[c]["tipo"] == "data")
    c_valor = next(c for c in campos if colunas[c]["tipo"] == "valor")
    ld, lv = (get_column_letter(campos.index(c) + 2) for c in (c_data, c_valor))
    for lin in range(2, len(dados) + 2):
        wsd[f"{ld}{lin}"].number_format = "dd/mm/yyyy"
        wsd[f"{lv}{lin}"].number_format = "#,##0.00"
        for i, campo in enumerate(campos, 2):
            if colunas[campo]["tipo"] == "texto":
                wsd.cell(lin, i).data_type = "s"

    meses = sorted({r[c_data].replace(day=1) for _, r in dados})
    origens = sorted({o for o, _ in dados})
    res.append(["Origem", *meses, "Total"])
    ult = get_column_letter(len(meses) + 1)
    for i, origem in enumerate(origens, 2):
        res.cell(i, 1, origem)
        for j in range(2, len(meses) + 2):
            m = f"{get_column_letter(j)}$1"
            res.cell(i, j, f'=SUMIFS(Dados!${lv}:${lv},Dados!$A:$A,$A{i},Dados!${ld}:${ld},">="&{m},Dados!${ld}:${ld},"<"&EDATE({m},1))')
        res.cell(i, len(meses) + 2, f"=SUM(B{i}:{ult}{i})")
    fim = len(origens) + 2
    res.cell(fim, 1, "Total")
    for j in range(2, len(meses) + 3):
        col = get_column_letter(j)
        res.cell(fim, j, f"=SUM({col}2:{col}{fim - 1})")
    for linha in res.iter_rows(min_row=2, min_col=2):
        for c in linha:
            c.number_format = "#,##0.00"
    for c in res[1][1:-1]:
        c.number_format = "mm/yyyy"

    for ws in wb:
        for linha in ws.iter_rows():
            for c in linha:
                c.font = Font(name="Arial", size=10)
        for c in ws[1]:
            c.font = Font(name="Arial", size=10, bold=True, color="FFFFFF")
            c.fill = PatternFill("solid", fgColor="1F4E78")
        for i in range(1, ws.max_column + 1):
            ws.column_dimensions[get_column_letter(i)].width = 18
        ws.freeze_panes = "A2"
    for c in res[fim]:
        c.font = Font(name="Arial", size=10, bold=True)
    wsd.auto_filter.ref = wsd.dimensions
    wsp.column_dimensions["A"].width, wsp.column_dimensions["C"].width, wsp.column_dimensions["D"].width = 24, 52, 70
    destino.parent.mkdir(parents=True, exist_ok=True)
    try:
        wb.save(destino)
    except PermissionError:
        sys.exit(f"ERRO: feche o arquivo {destino.name} no Excel e rode de novo.")


def main():
    config = json.loads((AQUI / "colunas.json").read_text(encoding="utf-8"))
    entrada = PASTA / "entrada"
    arquivos = [a for a in sorted(entrada.glob("*"))
                if a.suffix.lower() in (".xlsx", ".csv") and not a.name.startswith("~$")]
    if not arquivos:
        sys.exit(f"Nenhum .xlsx ou .csv em {entrada}")
    dados, problemas = juntar(arquivos, config)
    for p in problemas:
        print(f"  {p[0]}{f', linha {p[1]}' if p[1] else ''}: {p[2]}")
    if not dados:
        sys.exit("Nenhuma linha válida; nada foi gravado.")
    destino = PASTA / "saida" / "consolidado.xlsx"
    gravar(dados, problemas, config["colunas"], destino)
    print(f"{len(arquivos)} arquivo(s), {len(dados)} linha(s) juntada(s), {len(problemas)} problema(s). Criado: {destino.name}")


if __name__ == "__main__":
    main()
