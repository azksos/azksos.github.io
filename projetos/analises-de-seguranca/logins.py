"""PROJETO 1 - Logins suspeitos: encontra ataques de senha no registro de acessos.

Força bruta: muitas falhas no mesmo usuário. Varredura: a mesma origem falha em vários usuários.
Provável invasão: a origem do ataque consegue entrar logo depois.
"""
from collections import defaultdict
from datetime import datetime, timedelta

import comum


def calcular(log, falhas=comum.FALHAS_FORCA_BRUTA, usuarios=comum.USUARIOS_VARREDURA):
    """log: lista de (data e hora, usuário, IP, sucesso). Devolve os alertas, do mais grave ao menos."""
    log = sorted(log)
    por_par, por_ip, ataques, alertas = defaultdict(list), defaultdict(list), {}, []
    for t, u, ip, ok in log:
        if ok:
            if ip in ataques and t - ataques[ip] <= timedelta(minutes=comum.JANELA_INVASAO):
                alertas.append(("Crítico", "Provável invasão", ip, u, t, "entrou logo depois do ataque"))
            continue
        par, orig = por_par[u, ip], por_ip[ip]
        par.append(t)
        orig.append((t, u))
        if sum(t - x <= timedelta(minutes=comum.JANELA_FORCA_BRUTA) for x in par) >= falhas:
            ataques[ip] = t
            if not any(a[1:4] == ("Força bruta", ip, u) for a in alertas):
                alertas.append(("Alto", "Força bruta", ip, u, t, ""))
        alvos = {x for h, x in orig if t - h <= timedelta(minutes=comum.JANELA_VARREDURA)}
        if len(alvos) >= usuarios:
            ataques[ip] = t
            if not any(a[1:3] == ("Varredura de usuários", ip) for a in alertas):
                alertas.append(("Alto", "Varredura de usuários", ip, "vários", t, ""))
    final = []
    for g, tipo, ip, u, t, ev in alertas:
        if tipo == "Força bruta":
            ev = f"{len(por_par[u, ip])} falhas"
        elif tipo == "Varredura de usuários":
            ev = f"{len({x for _, x in por_ip[ip]})} usuários testados"
        final.append((g, tipo, ip, u, t, ev))
    return sorted(final, key=lambda a: (a[0] != "Crítico", a[4]))


def carregar():
    linhas = comum.ler("Logins", ["Data e hora", "Usuário", "IP", "Resultado"])
    res = []
    for n, r in enumerate(linhas, 2):
        if not isinstance(r["Data e hora"], datetime) or r["Resultado"] not in ("Sucesso", "Falha"):
            raise SystemExit(f"ERRO: data ou resultado inválido na aba Logins, registro {n}")
        res.append((r["Data e hora"], r["Usuário"], r["IP"], r["Resultado"] == "Sucesso"))
    return res


ACAO = {"Provável invasão": "Encerrar as sessões, trocar a senha e verificar o que foi acessado",
        "Força bruta": "Bloquear a origem e exigir duas etapas do usuário", "Varredura de usuários": "Bloquear a origem e avisar os usuários testados"}


def main():
    log = carregar()
    res = calcular(log)
    comum.gravar("1_logins_suspeitos", {"Alertas": (["Gravidade", "Tipo", "IP", "Usuário", "Quando", "Evidência", "O que fazer"],
                                                    [[*a, ACAO[a[1]]] for a in res], {"Quando": "dd/mm/yyyy hh:mm"}, [])},
                 [f"Força bruta: {comum.FALHAS_FORCA_BRUTA} falhas no mesmo usuário em {comum.JANELA_FORCA_BRUTA} minutos. Varredura: {comum.USUARIOS_VARREDURA} usuários em {comum.JANELA_VARREDURA} minutos.",
                  "Ataque lento ou vindo de muitos IPs diferentes pode passar por estas regras.",
                  "Vários funcionários podem sair pelo mesmo IP da empresa: confirme antes de bloquear."])
    print(f"{len(log)} acessos analisados, {len(res)} alerta(s), {sum(a[0] == 'Crítico' for a in res)} crítico(s).")


if __name__ == "__main__":
    main()
