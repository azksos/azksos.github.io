"""Testes: py -m pip install pytest  e depois  py -m pytest testes.py"""
import os
import shutil
import subprocess
import sys
from pathlib import Path

import pytest
from openpyxl import load_workbook

AQUI = Path(__file__).resolve().parent


@pytest.fixture
def rodar(tmp_path):
    """Copia os dados de exemplo para uma pasta temporária e roda os scripts nela."""
    shutil.copy(AQUI / "almoxarifado.xlsx", tmp_path)
    shutil.copytree(AQUI / "xml_nfe", tmp_path / "xml_nfe")

    def _rodar(script, *args, entrada=""):
        env = {**os.environ, "ALMOX_PASTA": str(tmp_path), "PYTHONIOENCODING": "utf-8"}
        r = subprocess.run([sys.executable, AQUI / script, *args], input=entrada, env=env,
                           capture_output=True, text=True, encoding="utf-8")
        assert "Traceback" not in r.stderr, r.stderr
        return r.stdout + r.stderr

    _rodar.pasta = tmp_path
    return _rodar


def abrir(rodar):
    return load_workbook(rodar.pasta / "almoxarifado.xlsx")


def produto(rodar, codigo, coluna):
    return next(r[coluna].value for r in abrir(rodar)["Produtos"].iter_rows(min_row=2) if r[0].value == codigo)


def ligar_oculos(rodar):
    wb = abrir(rodar)
    lin = next(r[0].row for r in wb["De-Para"].iter_rows(min_row=2) if r[1].value == "OCP-01")
    wb["De-Para"].cell(lin, 4).value = "EPI002"
    wb.save(rodar.pasta / "almoxarifado.xlsx")


def test_pedido_nao_repete_depois_de_marcado(rodar):
    assert "Marcar" in rodar("2_pedidos_compra.py", entrada="S\n")
    assert produto(rodar, "EPI001", 10) == 926
    assert len(list((rodar.pasta / "saida/pedidos").glob("*.xlsx"))) == 3
    assert "Nenhum item" in rodar("2_pedidos_compra.py")


def test_pedido_sem_marcar_nao_altera_planilha(rodar):
    rodar("2_pedidos_compra.py", entrada="N\n")
    assert produto(rodar, "EPI001", 10) == 0


def test_nfe_so_entra_completa_e_uma_vez(rodar):
    antes = abrir(rodar)["Movimentos"].max_row
    assert "NÃO lançada" in rodar("3_importar_nfe.py")
    assert abrir(rodar)["Movimentos"].max_row == antes
    ligar_oculos(rodar)
    saida = rodar("3_importar_nfe.py")
    assert "2 item(ns) lançado(s)" in saida and "+15%" in saida
    assert abrir(rodar)["Movimentos"].max_row == antes + 2
    lancado = rodar.pasta / "xml_nfe/lancadas/exemplo_nfe.xml"
    shutil.copy(lancado, rodar.pasta / "xml_nfe")
    assert "já lançada" in rodar("3_importar_nfe.py")
    assert abrir(rodar)["Movimentos"].max_row == antes + 2


def test_nfe_baixa_o_que_estava_pedido(rodar):
    rodar("2_pedidos_compra.py", entrada="S\n")
    rodar("3_importar_nfe.py")
    ligar_oculos(rodar)
    rodar("3_importar_nfe.py")
    assert produto(rodar, "EPI001", 10) == 926 - 300


def test_inventario_ajusta_uma_vez(rodar):
    rodar("4_inventario.py", "gerar")
    folha = next((rodar.pasta / "saida/inventario").glob("contagem_*.xlsx"))
    wb = load_workbook(folha)
    sistema = {r[0].value: r[1].value for r in wb["Sistema"].iter_rows(min_row=2)}
    for r in wb["Contagem"].iter_rows(min_row=2):
        r[4].value = sistema[r[1].value] - (2 if r[1].value == "EPI003" else 0)
    wb.save(folha)
    saida = rodar("4_inventario.py", "comparar")
    assert "diferença -2" in saida and "91.7%" in saida
    assert "Ajustes lançados" in rodar("4_inventario.py", "ajustar", entrada="S\n")
    assert "já foi ajustado" in rodar("4_inventario.py", "ajustar", entrada="S\n")
    assert [c.value for c in list(abrir(rodar)["Movimentos"].rows)[-1]][1:4] == ["Ajuste", "EPI003", -2]


@pytest.mark.parametrize("mes, consumo", [("2026-12", "1721.00"), ("2026-11", "2108.80"), ("2025-01", "0.00")])
def test_relatorio(rodar, mes, consumo):
    assert f"R$ {consumo}" in rodar("5_relatorio_mensal.py", mes)
    wb = load_workbook(rodar.pasta / f"saida/relatorio_{mes}.xlsx")
    assert wb.sheetnames == ["Resumo", "Consumo por setor", "Curva ABC", "Itens parados"]


def test_tipo_invalido_mostra_a_linha(rodar):
    wb = abrir(rodar)
    wb["Movimentos"]["B5"] = "Devolução"
    wb.save(rodar.pasta / "almoxarifado.xlsx")
    assert "tipo inválido em Movimentos, linha 5" in rodar("2_pedidos_compra.py")
