"""Rode com: py -m pytest testes.py"""
import json
from datetime import date

import pytest
from openpyxl import load_workbook

import juntar as j

CONFIG = json.loads((j.AQUI / "colunas.json").read_text(encoding="utf-8"))


@pytest.mark.parametrize("entra, sai", [("R$ 1.234,50", 1234.5), ("1234.50", 1234.5), ("1.234", 1234), ("-10,5", -10.5), (7, 7)])
def test_valores(entra, sai):
    assert j.ler_valor(entra) == sai


@pytest.mark.parametrize("ruim", ["", None, "a confirmar", "1,2,3", "12.34.5"])
def test_valor_ruim_nao_e_adivinhado(ruim):
    with pytest.raises(ValueError):
        j.ler_valor(ruim)


def test_datas():
    assert j.ler_data("03/12/2026") == j.ler_data("2026-12-03") == date(2026, 12, 3)
    with pytest.raises(ValueError):
        j.ler_data("31/02/2026")


def test_exemplo_completo(tmp_path):
    arquivos = sorted((j.AQUI / "entrada").glob("filial_*"))
    dados, problemas = j.juntar(arquivos, CONFIG)
    assert len(dados) == 9
    assert round(sum(r["Valor"] for _, r in dados), 2) == 11873.85
    motivos = " / ".join(p[2] for p in problemas)
    assert len(problemas) == 3
    assert "duplicado de filial_norte.xlsx, linha 4" in motivos
    assert "data inválida" in motivos and "valor inválido" in motivos
    j.gravar(dados, problemas, CONFIG["colunas"], tmp_path / "c.xlsx")
    wb = load_workbook(tmp_path / "c.xlsx")
    assert wb.sheetnames == ["Resumo", "Dados", "Problemas"]
    assert wb["Dados"].max_row == 10


def test_arquivo_sem_coluna_ou_corrompido_nao_para_os_outros(tmp_path):
    (tmp_path / "a.csv").write_text("Data;Nota;Valor\n01/12/2026;1;10", encoding="utf-8")
    (tmp_path / "b.xlsx").write_text("isto não é Excel", encoding="utf-8")
    (tmp_path / "c.csv").write_text("Data;Nota;Fornecedor;Valor\n01/12/2026;1;=1+1;10", encoding="utf-8")
    dados, problemas = j.juntar(sorted(tmp_path.iterdir()), CONFIG)
    assert len(dados) == 1 and len(problemas) == 2
    assert "Fornecedor" in problemas[0][2]
    j.gravar(dados, problemas, CONFIG["colunas"], tmp_path / "s.xlsx")
    assert load_workbook(tmp_path / "s.xlsx")["Dados"]["D2"].data_type == "s"


def test_fornecedor_com_total_no_nome_nao_some(tmp_path):
    (tmp_path / "a.csv").write_text("Data;Nota;Fornecedor;Valor\n01/12/2026;1;Total Distribuidora;10\nTotal;;;10", encoding="utf-8")
    dados, problemas = j.juntar([tmp_path / "a.csv"], CONFIG)
    assert len(dados) == 1 and not problemas
