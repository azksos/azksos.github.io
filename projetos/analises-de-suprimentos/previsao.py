"""PROJETO 1 - Previsão de demanda: escolhe o melhor método para cada item e mede o erro.

O método é escolhido nos meses 12 a 7 antes do fim e avaliado nos 6 últimos,
que não participaram da escolha. Assim o erro mostrado não é otimista.
"""
import comum

METODOS = {
    "Repetir o último mês": lambda h: h[-1],
    "Média de 3 meses": lambda h: sum(h[-3:]) / 3,
    "Média de 6 meses": lambda h: sum(h[-6:]) / 6,
    "Tendência de 6 meses": lambda h: tendencia(h[-6:]),
    "Mesmo mês do ano anterior": lambda h: h[-12],
}
BASE = "Repetir o último mês"


def tendencia(h):
    """Reta por mínimos quadrados, projetada um mês à frente."""
    n = len(h)
    mx, my = (n - 1) / 2, sum(h) / n
    incl = sum((x - mx) * (y - my) for x, y in enumerate(h)) / sum((x - mx) ** 2 for x in range(n))
    return max(0, my + incl * (n - mx))


def erro(hist, metodo, meses):
    """WAPE: soma dos erros dividida pela soma do consumo. None se não houve consumo."""
    real = sum(hist[i] for i in meses)
    return sum(abs(hist[i] - METODOS[metodo](hist[:i])) for i in meses) / real if real else None


def prever(hist):
    n = len(hist)
    if n < 24:
        raise SystemExit("ERRO: a previsão precisa de pelo menos 24 meses de consumo.")
    escolha, prova = range(n - 12, n - 6), range(n - 6, n)
    erros = {m: erro(hist, m, escolha) for m in METODOS}
    metodo = min(erros, key=lambda m: erros[m]) if erros[BASE] is not None else "Média de 3 meses"
    return dict(metodo=metodo, erro=erro(hist, metodo, prova), erro_base=erro(hist, BASE, prova), proximo=METODOS[metodo](hist))


def calcular(consumo):
    return {c: prever(h) for c, h in consumo.items()}


def erro_total(consumo, itens, metodos):
    """Erro de todos os itens nos 6 últimos meses, ponderado pelo custo."""
    e = r = 0
    for c, h in consumo.items():
        for i in range(len(h) - 6, len(h)):
            e += abs(h[i] - METODOS[metodos[c]](h[:i])) * itens[c]["custo"]
            r += h[i] * itens[c]["custo"]
    return e / r if r else 0


def main():
    itens, _, consumo, _ = comum.ler()
    res = calcular(consumo)
    linhas = [[c, itens[c]["descricao"], r["metodo"], round(r["proximo"]), r["erro"] if r["erro"] is not None else "sem consumo",
               r["erro_base"] if r["erro_base"] is not None else "sem consumo"] for c, r in res.items()]
    comum.gravar("1_previsao", {"Previsão": (["Código", "Descrição", "Método escolhido", "Previsão do próximo mês", "Erro do método", "Erro ao repetir o último mês"],
                                             linhas, {"Erro do método": "0.0%", "Erro ao repetir o último mês": "0.0%"}, [])},
                 ["Erro: diferença absoluta entre previsto e real nos últimos 6 meses, dividida pelo consumo. Quanto menor, melhor.",
                  "O método foi escolhido nos 6 meses anteriores a esses. Em alguns itens, ele pode perder para a comparação simples.",
                  "Item irregular tem erro alto em qualquer método: use estoque de segurança, não só a previsão."])
    antes, depois = erro_total(consumo, itens, dict.fromkeys(itens, BASE)), erro_total(consumo, itens, {c: r["metodo"] for c, r in res.items()})
    print(f"Erro geral: {antes:.1%} repetindo o último mês, {depois:.1%} com o método escolhido.")


if __name__ == "__main__":
    main()
