"""PROJETO 5 - Backups contra ransomware: o que voltaria a funcionar se um ataque fosse hoje.

Um sistema está protegido quando a cópia é recente, existe uma cópia offline e a restauração foi testada.
"""
import comum


def analisar(b, agora, limite=comum.DIAS_TESTE_BACKUP):
    horas = (agora - b["ultimo"]).total_seconds() / 3600
    teste, falta = comum.dias(agora, b["teste"]), []
    if horas > b["aceitavel"]:
        falta.append("backup atrasado")
    if not b["offline"]:
        falta.append("sem cópia offline")
    if teste is None:
        falta.append("restauração nunca testada")
    elif teste > limite:
        falta.append(f"teste há {teste} dias")
    grave = not b["offline"]   # um ransomware pode apagar toda cópia que alcança pela rede
    situacao = "Protegido" if not falta else "Pode perder tudo" if grave else "Em risco"
    if not b["fora"]:
        falta.append("sem cópia fora do local")
    return dict(horas=horas, falta=falta, situacao=situacao)


def calcular(backups, agora, limite=comum.DIAS_TESTE_BACKUP):
    ordem = ["Pode perder tudo", "Em risco", "Protegido"]
    res = [{**b, **analisar(b, agora, limite)} for b in backups]
    return sorted(res, key=lambda r: (ordem.index(r["situacao"]), -r["criticidade"], r["sistema"]))


def carregar():
    res = []
    for r in comum.ler("Backups", ["Sistema", "Criticidade", "Último backup", "Perda aceitável (horas)", "Cópia fora do local", "Cópia offline", "Último teste de restauração"]):
        if not hasattr(r["Último backup"], "hour"):
            raise SystemExit(f"ERRO: data do último backup inválida em {r['Sistema']}")
        res.append(dict(sistema=r["Sistema"], criticidade=r["Criticidade"], ultimo=r["Último backup"], aceitavel=r["Perda aceitável (horas)"],
                        fora=comum.sim(r["Cópia fora do local"]), offline=comum.sim(r["Cópia offline"]), teste=r["Último teste de restauração"]))
    return res


def main():
    res = calcular(carregar(), comum.agora())
    linhas = [[r["sistema"], r["criticidade"], r["situacao"], r["horas"], r["aceitavel"], "; ".join(r["falta"]) or "nada"] for r in res]
    comum.gravar("5_backups", {"Backups": (["Sistema", "Criticidade", "Situação", "Trabalho perdido (horas)", "Perda aceitável (horas)", "O que falta"], linhas, {"Trabalho perdido (horas)": "0"}, [])},
                 [f"Teste de restauração vale por {comum.DIAS_TESTE_BACKUP} dias (regra em comum.py).",
                  "Cópia offline é a que o atacante não alcança pela rede: mídia desconectada ou armazenamento que não permite apagar.",
                  "Trabalho perdido: horas entre o último backup e o momento da análise.",
                  "O estado depende do que foi informado na planilha. Só um teste de restauração prova que o backup funciona."])
    print(f"{sum(r['situacao'] == 'Protegido' for r in res)} de {len(res)} sistemas protegidos contra ransomware.")


if __name__ == "__main__":
    main()
