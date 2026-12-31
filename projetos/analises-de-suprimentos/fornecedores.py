"""PROJETO 4 - Avaliação de fornecedores: prazo, quantidade, qualidade e preço em uma nota.

OTIF: pedidos entregues no prazo E completos, sobre o total de pedidos.
"""
from collections import defaultdict

import comum


def precos(pedidos):
    """Preço médio ponderado: {codigo: {fornecedor: preço}}."""
    s = defaultdict(lambda: defaultdict(lambda: [0, 0]))
    for p in pedidos:
        a = s[p["codigo"]][p["fornecedor"]]
        a[0] += p["qtd"] * p["preco"]
        a[1] += p["qtd"]
    return {c: {f: v / q for f, (v, q) in fs.items() if q} for c, fs in s.items()}


def calcular(pedidos, hoje):
    """hoje: data de referência. Pedido em aberto só conta se já passou da data prometida."""
    por = defaultdict(list)
    for p in pedidos:
        if p["recebida"] or p["prometida"] < hoje:
            por[p["fornecedor"]].append(p)
    medias, res = precos(pedidos), {}
    for f, ps in por.items():
        prazo = [bool(p["recebida"]) and p["recebida"] <= p["prometida"] for p in ps]
        cheio = [p["recebido"] >= p["qtd"] for p in ps]
        atrasos = [((p["recebida"] or hoje) - p["prometida"]).days for p, ok in zip(ps, prazo) if not ok]
        rec = sum(p["recebido"] for p in ps)
        # preço: 100% quando é o mais barato em todos os itens que vende com concorrência
        rel = [min(m.values()) / m[f] for m in medias.values() if f in m and len(m) > 1]
        r = dict(pedidos=len(ps), prazo=sum(prazo) / len(ps), completo=sum(cheio) / len(ps),
                 otif=sum(a and b for a, b in zip(prazo, cheio)) / len(ps),
                 qualidade=1 - sum(p["rejeitado"] for p in ps) / rec if rec else 0,
                 preco=sum(rel) / len(rel) if rel else 1, atraso=sum(atrasos) / len(atrasos) if atrasos else 0,
                 gasto=sum(p["qtd"] * p["preco"] for p in ps))
        r["nota"] = 100 * sum(r[k] * peso for k, peso in comum.PESOS.items())
        res[f] = r
    return dict(sorted(res.items(), key=lambda x: -x[1]["nota"]))


def referencia(pedidos):
    return max(max(p["recebida"] or p["data"], p["data"]) for p in pedidos)


def main():
    *_, pedidos = comum.ler()
    res = calcular(pedidos, referencia(pedidos))
    cab = ["Fornecedor", "Nota", "OTIF", "No prazo", "Completo", "Qualidade", "Preço competitivo", "Atraso médio (dias)", "Pedidos", "Gasto (R$)"]
    linhas = [[f, r["nota"], r["otif"], r["prazo"], r["completo"], r["qualidade"], r["preco"], r["atraso"], r["pedidos"], r["gasto"]] for f, r in res.items()]
    pct = dict.fromkeys(["OTIF", "No prazo", "Completo", "Qualidade", "Preço competitivo"], "0.0%")
    comum.gravar("4_fornecedores", {"Notas": (cab, linhas, {**pct, "Nota": "0.0", "Atraso médio (dias)": "0.0", "Gasto (R$)": "#,##0.00"}, ["Pedidos", "Gasto (R$)"])},
                 ["Nota de 0 a 100, com pesos: " + ", ".join(f"{k} {v:.0%}" for k, v in comum.PESOS.items()) + " (premissa em comum.py).",
                  "OTIF: entregue no prazo e completo ao mesmo tempo. Atraso médio considera só os pedidos atrasados.",
                  "Preço competitivo: 100% quando o fornecedor é o mais barato em todos os itens que também são comprados de outros."],
                 ("Notas", "Fornecedor", "Nota", "Nota por fornecedor"))
    for f, r in res.items():
        print(f"  {f}: nota {r['nota']:.1f}, OTIF {r['otif']:.0%}")


if __name__ == "__main__":
    main()
