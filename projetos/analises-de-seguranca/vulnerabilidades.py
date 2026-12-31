"""PROJETO 2 - Prioridade de correção: qual falha corrigir primeiro.

A nota CVSS mede a gravidade técnica. Aqui ela é combinada com o risco real:
já é explorada por criminosos? está exposta na internet? o sistema é importante?
"""
import comum


def prioridade(v, pesos=comum.PESOS):
    fatores = {"cvss": v["cvss"] / 10, "explorada": v["explorada"], "exposta": v["exposta"], "criticidade": v["criticidade"] / 3}
    return round(100 * sum(fatores[k] * p for k, p in pesos.items()) / sum(pesos.values()), 1)


def calcular(vulns, hoje):
    res = []
    for v in vulns:
        p, idade = prioridade(v), comum.dias(hoje, v["data"])
        prazo = next(d for corte, d in comum.PRAZOS if p >= corte)
        res.append({**v, "prioridade": p, "idade": idade, "prazo": prazo, "atraso": max(0, idade - prazo)})
    return sorted(res, key=lambda v: -v["prioridade"])


def carregar():
    res = []
    for r in comum.ler("Vulnerabilidades", ["Código", "Sistema", "Falha", "CVSS", "Explorada", "Exposta na internet", "Criticidade", "Encontrada em"]):
        if not isinstance(r["CVSS"], (int, float)) or not 0 <= r["CVSS"] <= 10 or r["Criticidade"] not in (1, 2, 3):
            raise SystemExit(f"ERRO: CVSS (0 a 10) ou criticidade (1 a 3) inválido em {r['Código']}")
        res.append(dict(codigo=r["Código"], sistema=r["Sistema"], falha=r["Falha"], cvss=r["CVSS"], explorada=comum.sim(r["Explorada"]),
                        exposta=comum.sim(r["Exposta na internet"]), criticidade=r["Criticidade"], data=r["Encontrada em"]))
    return res


def main():
    res = calcular(carregar(), comum.agora())
    ordem = [v["codigo"] for v in sorted(res, key=lambda v: -v["cvss"])]
    linhas = [[v["codigo"], v["sistema"], v["falha"], v["prioridade"], v["cvss"], i, ordem.index(v["codigo"]) + 1, v["idade"], v["prazo"], v["atraso"]] for i, v in enumerate(res, 1)]
    comum.gravar("2_vulnerabilidades", {"Prioridade": (["Código", "Sistema", "Falha", "Prioridade", "CVSS", "Ordem sugerida", "Ordem só pelo CVSS", "Idade (dias)", "Prazo (dias)", "Atraso (dias)"], linhas, {"Prioridade": "0.0"}, [])},
                 ["Pesos: " + ", ".join(f"{k} {p:.0%}" for k, p in comum.PESOS.items()) + ". Prazos e pesos são regras internas, ajustáveis em comum.py.",
                  "Para saber se uma falha já é explorada, consulte uma lista pública, como o catálogo KEV da CISA.",
                  "Prioridade baixa não é ausência de risco: significa que outra falha vem antes."], ("Prioridade", "Sistema", "Prioridade", "Prioridade de correção"))
    print(f"{len(res)} falhas, {sum(v['atraso'] > 0 for v in res)} fora do prazo. Primeira: {res[0]['sistema']}.")


if __name__ == "__main__":
    main()
