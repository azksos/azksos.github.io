"""PROJETO 5 - Economia em compras: quanto dá para negociar, item por item.

Compara o preço médio de cada fornecedor com o do mais barato que entrega bem (OTIF mínimo).
"""
from collections import defaultdict
from datetime import timedelta

import comum
import fornecedores


def calcular(pedidos, otif_minimo=None):
    corte = comum.OTIF_MINIMO if otif_minimo is None else otif_minimo
    hoje = fornecedores.referencia(pedidos)
    otif = {f: r["otif"] for f, r in fornecedores.calcular(pedidos, hoje).items()}
    ano = [p for p in pedidos if p["data"] > hoje - timedelta(365)]
    qtd, medias = defaultdict(float), fornecedores.precos(ano)
    for p in ano:
        qtd[p["codigo"], p["fornecedor"]] += p["qtd"]
    res = {}
    for c, m in medias.items():
        bons = {f: v for f, v in m.items() if otif.get(f, 0) >= corte}
        if not bons:
            continue
        melhor = min(bons, key=bons.get)
        ganho = sum(max(0, m[f] - m[melhor]) * qtd[c, f] for f in m if f != melhor)
        gasto = sum(m[f] * qtd[c, f] for f in m)
        if ganho > 0:
            res[c] = dict(gasto=gasto, melhor=melhor, preco=m[melhor], maior=max(m.values()), ganho=ganho)
    return dict(sorted(res.items(), key=lambda x: -x[1]["ganho"])), sum(p["qtd"] * p["preco"] for p in ano)


def main():
    itens, *_, pedidos = comum.ler()
    res, gasto = calcular(pedidos)
    cab = ["Código", "Descrição", "Gasto em 12 meses (R$)", "Fornecedor de referência", "Preço de referência (R$)", "Maior preço médio (R$)", "Economia possível (R$)"]
    linhas = [[c, itens[c]["descricao"], r["gasto"], r["melhor"], r["preco"], r["maior"], r["ganho"]] for c, r in res.items()]
    comum.gravar("5_economia", {"Economia": (cab, linhas, {k: "#,##0.00" for k in cab if "R$" in k}, ["Economia possível (R$)"])},
                 [f"Referência: o menor preço médio entre fornecedores com OTIF de pelo menos {comum.OTIF_MINIMO:.0%}.",
                  "É um potencial para negociar, não uma economia garantida. Frete, prazo de pagamento e volume mínimo não entram na conta.",
                  "Antes de concentrar compras em um fornecedor, avalie o risco de depender só dele."],
                 ("Economia", "Descrição", "Economia possível (R$)", "Economia possível (R$)"))
    total = sum(r["ganho"] for r in res.values())
    print(f"Economia possível: {comum.reais(total)}, {total / gasto:.1%} do gasto de 12 meses ({comum.reais(gasto)}).")


if __name__ == "__main__":
    main()
