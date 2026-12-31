"""PROJETO 2 - Ponto de pedido: quando e quanto comprar para não faltar.

Estoque de segurança = z x raiz(prazo x variância do consumo + consumo² x variância do prazo).
Usa o prazo real dos fornecedores (do pedido ao recebimento), não o prometido.
"""
import math
from statistics import NormalDist, mean, pstdev

import comum


def classes(itens, consumo):
    """Curva ABC pelo consumo em R$ de 12 meses: A até 80%, B até 95%, C o resto."""
    valor = {c: sum(consumo[c][-12:]) * itens[c]["custo"] for c in itens}
    total, ac, res = sum(valor.values()), 0, {}
    for c in sorted(valor, key=lambda c: -valor[c]):
        res[c] = "C" if not valor[c] else "A" if ac < 0.8 * total else "B" if ac < 0.95 * total else "C"
        ac += valor[c]
    return res


def prazos(pedidos, codigo):
    """Média e desvio do prazo real, em meses."""
    dias = [(p["recebida"] - p["data"]).days for p in pedidos if p["codigo"] == codigo and p["recebida"]]
    return (mean(dias) / 30, pstdev(dias) / 30) if dias else (None, None)


def calcular(itens, consumo, pedidos):
    abc, res = classes(itens, consumo), {}
    for c, it in itens.items():
        ult = consumo[c][-12:]
        d, sd = mean(ult), pstdev(ult)
        lt, slt = prazos(pedidos, c)
        parado = not any(consumo[c][-comum.MESES_PARADO:])
        if parado or lt is None:
            seg = ponto = lote = 0
        else:
            z = NormalDist().inv_cdf(comum.NIVEL_SERVICO[abc[c]])
            seg = math.ceil(z * math.sqrt(lt * sd**2 + d**2 * slt**2))
            ponto = math.ceil(d * lt) + seg
            lote = math.ceil(math.sqrt(2 * d * 12 * comum.CUSTO_POR_PEDIDO / (comum.CUSTO_DE_MANTER * it["custo"])))
        if parado:
            sit = "Parado, não comprar"
        elif lt is None:
            sit = "Sem histórico de compra"
        elif it["estoque"] <= ponto:
            sit = "Comprar agora"
        elif it["minimo"] < ponto:
            sit = "Aumentar o mínimo"
        else:
            sit = "Adequado"
        res[c] = dict(classe=abc[c], d=d, sd=sd, lt=lt or 0, slt=slt or 0, seguranca=seg, ponto=ponto, lote=lote, situacao=sit, parado=parado)
    return res


def main():
    itens, _, consumo, pedidos = comum.ler()
    res = calcular(itens, consumo, pedidos)
    cab = ["Código", "Descrição", "Classe", "Consumo médio/mês", "Prazo real (dias)", "Estoque de segurança", "Ponto de pedido", "Mínimo atual", "Estoque atual", "Lote econômico", "Situação"]
    linhas = [[c, itens[c]["descricao"], r["classe"], r["d"], r["lt"] * 30, r["seguranca"], r["ponto"], itens[c]["minimo"], itens[c]["estoque"], r["lote"], r["situacao"]]
              for c, r in sorted(res.items(), key=lambda x: (x[1]["situacao"] != "Comprar agora", x[0]))]
    comum.gravar("2_ponto_de_pedido", {"Ponto de pedido": (cab, linhas, {"Consumo médio/mês": "0.0", "Prazo real (dias)": "0.0"}, [])},
                 ["Nível de serviço: " + ", ".join(f"classe {k} {v:.0%}" for k, v in comum.NIVEL_SERVICO.items()) + ".",
                  f"Lote econômico: custo por pedido de {comum.reais(comum.CUSTO_POR_PEDIDO)} e custo de manter estoque de {comum.CUSTO_DE_MANTER:.0%} ao ano (premissas em comum.py).",
                  "O cálculo supõe consumo próximo da curva normal. Para item irregular, trate o resultado como ponto de partida.",
                  "Pedidos em aberto não são descontados: confira antes de comprar."])
    print(f"{sum(r['situacao'] == 'Comprar agora' for r in res.values())} item(ns) para comprar agora, "
          f"{sum(itens[c]['minimo'] < r['ponto'] for c, r in res.items())} com mínimo abaixo do ponto de pedido.")


if __name__ == "__main__":
    main()
