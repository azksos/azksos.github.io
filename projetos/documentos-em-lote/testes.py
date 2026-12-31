"""Rode com: py -m pytest testes.py"""
import shutil

import pytest
from docx import Document
from openpyxl import load_workbook

import gerar


@pytest.fixture
def pasta(tmp_path, monkeypatch):
    for nome in ("modelo.docx", "dados.xlsx"):
        shutil.copy(gerar.PASTA / nome, tmp_path)
    monkeypatch.setattr(gerar, "PASTA", tmp_path)
    return tmp_path


def texto(arq):
    return "\n".join(p.text for p in gerar.todos(Document(arq)))


def test_gera_um_por_linha_e_avisa_o_incompleto(pasta, capsys):
    gerar.main()
    saida = capsys.readouterr().out
    assert "3 documento(s)" in saida and "linha 4: falta Patrimônio" in saida
    t = texto(pasta / "saida/Termo 1 - Ana Exemplo.docx")
    assert "{{" not in t and "3.890,90" in t and "01/12/2026" in t


def test_campo_partido_mantem_a_formatacao():
    p = Document().add_paragraph("Olá, ")
    for parte in ("{{", "No", "me}}"):
        p.add_run(parte).bold = True
    p.add_run("! {{Nome}} e {{Setor}}.")
    gerar.preencher(p, {"Nome": "Ana", "Setor": "Compras"})
    assert p.text == "Olá, Ana! Ana e Compras."
    assert p.runs[1].text == "Ana" and p.runs[1].bold


def test_campo_inexistente_para_antes_de_gerar(pasta):
    wb = load_workbook(pasta / "dados.xlsx")
    wb.active["C1"] = "Departamento"
    wb.save(pasta / "dados.xlsx")
    with pytest.raises(SystemExit, match="Setor"):
        gerar.main()
    assert not (pasta / "saida").exists()


def test_nome_de_arquivo_seguro(pasta):
    wb = load_workbook(pasta / "dados.xlsx")
    wb.active["B2"] = "../../Ana: teste?"
    wb.save(pasta / "dados.xlsx")
    gerar.main()
    assert len(list((pasta / "saida").glob("*.docx"))) == 3
