"""Rode com: py -m pytest testes.py"""
from datetime import date, timedelta

import pytest

import comum
import economia
import excesso
import fornecedores
import ponto_de_pedido
import previsao

D = date(2026, 1, 1)


def pedido(f="A", c="X", atraso=0, qtd=10, recebido=None, rejeitado=0, preco=10.0, aberto=False, dia=0, prazo=30):
    d = D + timedelta(dia)
    return dict(pedido="P", fornecedor=f, codigo=c, data=d, prometida=d + timedelta(prazo), rejeitado=rejeitado, preco=preco, qtd=qtd,
                recebida=None if aberto else d + timedelta(prazo + atraso), recebido=0 if aberto else qtd if recebido is None else recebido)


def item(custo=10, estoque=0, minimo=0):
    return dict(codigo="X", descricao="X", custo=custo, estoque=estoque, minimo=minimo)


def test_previsao_reconhece_sazonalidade_e_tendencia():
    saz = previsao.prever([10, 20, 30, 40, 50, 60, 70, 60, 50, 40, 30, 20] * 2)
    assert saz["metodo"] == "Mesmo mês do ano anterior" and saz["erro"] == 0 and saz["proximo"] == 10
    ten = previsao.prever(list(range(1, 25)))
    assert ten["metodo"] == "Tendência de 6 meses" and ten["proximo"] == pytest.approx(25)


def test_previsao_nao_usa_o_futuro():
    h = [10.0] * 24
    antes = previsao.prever(h)["metodo"]
    assert previsao.prever(h[:-6] + [99.0] * 6)["metodo"] == antes


def test_previsao_sem_consumo():
    r = previsao.prever([5] * 6 + [0] * 18)
    assert r["proximo"] == 0 and r["erro"] is None


def test_ponto_de_pedido_conferido_na_mao():
    # consumo alterna 80 e 120: média 100, desvio 20; prazo fixo de 30 dias = 1 mês; classe A = 98%, z = 2,0537
    r = ponto_de_pedido.calcular({"X": item()}, {"X": [80, 120] * 12}, [pedido(), pedido(dia=30)])["X"]
    assert r["seguranca"] == 42 and r["ponto"] == 142        # 2,0537 x 20 = 41,07
    assert r["lote"] == 310                                  # raiz(2 x 1200 x 80 / 2) = 309,8
    assert r["situacao"] == "Comprar agora"


def test_excesso_e_parado():
    itens = {"X": item(estoque=500), "Y": item(estoque=7)}
    consumo = {"X": [80, 120] * 12, "Y": [5] * 18 + [0] * 6}
    pontos = ponto_de_pedido.calcular(itens, consumo, [pedido(), pedido(c="Y")])
    r = excesso.calcular(itens, consumo, pontos)
    assert r["X"]["sobra"] == 500 - 142 - 310
    assert r["Y"]["sobra"] == 7 and pontos["Y"]["situacao"].startswith("Parado")


def test_otif():
    ps = [pedido(), pedido(atraso=1), pedido(recebido=9), pedido(aberto=True)]
    r = fornecedores.calcular(ps, D + timedelta(60))["A"]
    assert (r["otif"], r["prazo"], r["completo"]) == (0.25, 0.5, 0.5)
    assert fornecedores.calcular(ps, D + timedelta(10))["A"]["pedidos"] == 3   # aberto ainda no prazo não conta


def test_economia_ignora_fornecedor_que_nao_entrega():
    ps = [pedido("A", preco=12), pedido("B", preco=10), pedido("C", preco=5, atraso=9)]
    r, gasto = economia.calcular(ps, 0.8)
    assert r["X"]["melhor"] == "B" and r["X"]["ganho"] == 20 and gasto == 270
    assert economia.calcular(ps, 0)[0]["X"]["melhor"] == "C"


def test_exemplo_completo(tmp_path, monkeypatch):
    dados = comum.PASTA / "dados.xlsx"
    (tmp_path / "dados.xlsx").write_bytes(dados.read_bytes())
    monkeypatch.setattr(comum, "PASTA", tmp_path)
    for p in (previsao, ponto_de_pedido, excesso, fornecedores, economia):
        p.main()
    assert len(list((tmp_path / "saida").glob("*.xlsx"))) == 5
