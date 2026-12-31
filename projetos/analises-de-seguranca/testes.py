"""Rode com: py -m pytest testes.py"""
from datetime import datetime, timedelta

import pytest

import acessos
import backups
import comum
import logins
import phishing
import vulnerabilidades

T = datetime(2026, 1, 10, 12)


def falhas(n, seg=10, u="ana", ip="203.0.113.1", ini=T):
    return [(ini + timedelta(seconds=seg * k), u, ip, False) for k in range(n)]


def tipos(log):
    return [a[1] for a in logins.calcular(log)]


def test_forca_bruta_no_limite():
    assert tipos(falhas(7)) == []
    assert tipos(falhas(8)) == ["Força bruta"]
    assert tipos(falhas(8, seg=120)) == []   # espalhadas em 14 minutos


def test_varredura_e_invasao():
    log = [(T + timedelta(minutes=k), f"u{k}", "203.0.113.1", False) for k in range(5)]
    assert tipos(log) == ["Varredura de usuários"]
    assert tipos([*log, (T + timedelta(minutes=20), "u9", "203.0.113.1", True)])[0] == "Provável invasão"
    assert "Provável invasão" not in tipos([*log, (T + timedelta(minutes=20), "u9", "192.0.2.9", True)])
    assert "Provável invasão" not in tipos([(T - timedelta(minutes=5), "u9", "203.0.113.1", True), *log])


def test_prioridade_considera_o_risco_real():
    base = dict(codigo="X", sistema="S", falha="F", data=T)
    grave = {**base, "cvss": 9.8, "explorada": False, "exposta": False, "criticidade": 1}
    real = {**base, "cvss": 7.5, "explorada": True, "exposta": True, "criticidade": 3}
    assert vulnerabilidades.prioridade(real) == 90 and vulnerabilidades.prioridade(grave) == 44.2
    r = vulnerabilidades.calcular([grave, real], T + timedelta(10))
    assert [v["atraso"] for v in r] == [3, 0]


def test_acessos():
    c = dict(usuario="a", setor="s", desligado=False, ultimo=T, mfa=True, admin=False, permissoes=["Criar pedido"])
    assert acessos.analisar(c, T) == []
    assert acessos.analisar({**c, "permissoes": ["Aprovar pedido", "Criar pedido"]}, T)[0][0] == "Alto"
    assert acessos.analisar({**c, "desligado": True}, T)[0][0] == "Crítico"
    assert acessos.analisar(c, T + timedelta(90)) == [] and acessos.analisar(c, T + timedelta(91))[0][0] == "Médio"
    assert acessos.analisar({**c, "ultimo": None}, T)[0][1] == "Nunca acessou"


@pytest.mark.parametrize("d, alvo", [("ernpresa.example", "empresa.example"), ("banc0.example", "banco.example"), ("empresas.example", "empresa.example"),
                                     ("empresa.example", None), ("mail.empresa.example", None), ("parceiro.example", None)])
def test_dominio_parecido(d, alvo):
    assert phishing.imita(d) == alvo


def test_link_que_engana():
    m = dict(remetente="a@parceiro.example", responder=None, assunto="Oi", texto="", link="https://banco.example/entrar", destino="http://banco.example.golpe.example", anexo=None)
    assert phishing.avaliar(m)[0] == 30
    assert phishing.avaliar({**m, "destino": "https://www.banco.example/x"})[0] == 0
    assert phishing.avaliar({**m, "link": "clique aqui"})[0] == 0


def test_backups():
    b = dict(sistema="S", criticidade=3, ultimo=T - timedelta(hours=5), aceitavel=5, fora=True, offline=True, teste=T)
    assert backups.analisar(b, T)["situacao"] == "Protegido"
    assert backups.analisar({**b, "aceitavel": 4}, T)["situacao"] == "Em risco"
    assert backups.analisar({**b, "teste": None}, T)["situacao"] == "Em risco"
    assert backups.analisar({**b, "offline": False}, T)["situacao"] == "Pode perder tudo"


def test_exemplo_completo(tmp_path, monkeypatch):
    dados = comum.PASTA / "dados.xlsx"
    (tmp_path / "dados.xlsx").write_bytes(dados.read_bytes())
    monkeypatch.setattr(comum, "PASTA", tmp_path)
    alertas = logins.calcular(logins.carregar())
    assert [a[3] for a in alertas] == ["fabio.costa", "fabio.costa", "vários"]   # quem errou 5 vezes não vira alerta
    for p in (logins, vulnerabilidades, acessos, phishing, backups):
        p.main()
    assert len(list((tmp_path / "saida").glob("*.xlsx"))) == 5
