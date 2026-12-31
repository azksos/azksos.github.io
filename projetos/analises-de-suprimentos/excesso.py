"""PROJETO 3 - Capital parado: quanto dinheiro está em estoque que não precisava estar.

Excesso = estoque acima de (ponto de pedido + lote econômico). Item sem consumo recente é todo parado.
"""
import comum
import ponto_de_pedido


def calcular(itens, consumo, pontos):
    res = {}
    for c, it in itens.items():
        p = pontos[c]
        if p["situacao"] == "Sem histórico de compra":
            continue   # sem prazo real não dá para dizer o que é excesso
        teto = 0 if p["parado"] else p["ponto"] + p["lote"]
        sobra = max(0, it["estoque"] - teto)
        if sobra:
            acao = "Transferir, devolver ou vender" if p["parado"] else "Suspender compras até consumir"
            res[c] = dict(teto=teto, sobra=sobra, valor=sobra * it["custo"], custo_ano=sobra * it["custo"] * comum.CUSTO_DE_MANTER,
                          cobertura=it["estoque"] / p["d"] if p["d"] and not p["parado"] else None, acao=acao)
    return dict(sorted(res.items(), key=lambda x: -x[1]["valor"]))


def main():
    itens, _, consumo, pedidos = comum.ler()
    res = calcular(itens, consumo, ponto_de_pedido.calcular(itens, consumo, pedidos))
    cab = ["Código", "Descrição", "Estoque atual", "Estoque máximo sugerido", "Excesso", "Valor em excesso (R$)", "Custo de manter/ano (R$)", "Dura (meses)", "Ação sugerida"]
    linhas = [[c, itens[c]["descricao"], itens[c]["estoque"], r["teto"], r["sobra"], r["valor"], r["custo_ano"],
               r["cobertura"] if r["cobertura"] is not None else "sem consumo", r["acao"]] for c, r in res.items()]
    comum.gravar("3_capital_parado", {"Excesso": (cab, linhas, {"Valor em excesso (R$)": "#,##0.00", "Custo de manter/ano (R$)": "#,##0.00", "Dura (meses)": "0.0"},
                                                  ["Valor em excesso (R$)", "Custo de manter/ano (R$)"])},
                 [f"Item parado: sem consumo nos últimos {comum.MESES_PARADO} meses.",
                  f"Custo de manter: {comum.CUSTO_DE_MANTER:.0%} ao ano sobre o valor (premissa em comum.py).",
                  "Confira antes de se desfazer: peça crítica de reposição pode ficar parada de propósito."],
                 ("Excesso", "Descrição", "Valor em excesso (R$)", "Valor em excesso (R$)"))
    total, estoque = sum(r["valor"] for r in res.values()), sum(i["estoque"] * i["custo"] for i in itens.values())
    print(f"Em excesso: {comum.reais(total)}, {total / estoque:.0%} do valor em estoque ({comum.reais(estoque)}).")


if __name__ == "__main__":
    main()
