"""PROJETO 3 - Revisão de acessos: contas que não deveriam existir ou podem demais.

Inclui conflito de funções: a mesma pessoa não deveria, por exemplo, cadastrar e pagar um fornecedor.
"""
import comum

ORDEM = ["Crítico", "Alto", "Médio"]


def analisar(c, hoje, limite=comum.DIAS_INATIVO):
    """Devolve [(gravidade, problema, ação)] de uma conta."""
    achados = []
    if c["desligado"]:
        achados.append(("Crítico", "Desligado com conta ativa", "Desativar hoje"))
    if c["admin"] and not c["mfa"]:
        achados.append(("Alto", "Administrador sem duas etapas", "Exigir duas etapas"))
    for a, b in comum.CONFLITOS:
        if a in c["permissoes"] and b in c["permissoes"]:
            achados.append(("Alto", f"Conflito: {a.lower()} e {b.lower()}", "Separar as funções"))
    parado = comum.dias(hoje, c["ultimo"])
    if parado is None:
        achados.append(("Médio", "Nunca acessou", "Confirmar se a conta é necessária"))
    elif parado > limite:
        achados.append(("Médio", f"Sem acesso há {parado} dias", "Confirmar se a conta é necessária"))
    if not c["mfa"] and not c["admin"]:
        achados.append(("Médio", "Sem duas etapas", "Exigir duas etapas"))
    return achados


def calcular(contas, hoje, limite=comum.DIAS_INATIVO):
    res = [(g, c["usuario"], c["setor"], p, a) for c in contas for g, p, a in analisar(c, hoje, limite)]
    return sorted(res, key=lambda r: (ORDEM.index(r[0]), r[1]))


def carregar():
    return [dict(usuario=r["Usuário"], setor=r["Setor"], desligado=str(r["Situação no RH"]).strip().lower() != "ativo", ultimo=r["Último acesso"],
                 mfa=comum.sim(r["Duas etapas"]), admin=comum.sim(r["Administrador"]), permissoes=[p.strip() for p in str(r["Permissões"] or "").split(";")])
            for r in comum.ler("Contas", ["Usuário", "Setor", "Situação no RH", "Último acesso", "Duas etapas", "Administrador", "Permissões"])]


def main():
    contas = carregar()
    res = calcular(contas, comum.agora())
    comum.gravar("3_acessos", {"Achados": (["Gravidade", "Usuário", "Setor", "Problema", "O que fazer"], [list(r) for r in res], {}, [])},
                 [f"Conta inativa: sem acesso há mais de {comum.DIAS_INATIVO} dias. Conflitos de função são definidos em comum.py.",
                  "Situação diferente de 'Ativo' no RH conta como desligado. Férias e afastamento precisam ser conferidos.",
                  "Conta de serviço não usa duas etapas como uma pessoa: proteja com senha longa, trocada, e acesso restrito."])
    print(f"{len({r[1] for r in res})} de {len(contas)} contas com problema, {sum(r[0] == 'Crítico' for r in res)} achado(s) crítico(s).")


if __name__ == "__main__":
    main()
