"""PROJETO 4 - E-mails falsos: soma sinais de golpe e explica o motivo de cada nota."""
import re
import unicodedata

import comum

URGENCIA = re.compile(r"urgente|imediat|bloquead|bloqueio|vencid|atraso|ultimo aviso|expira")
PEDIDO = re.compile(r"senha|codigo de acesso|cartao|pague|transferencia|pix")
ANEXO = re.compile(r"\.(exe|scr|js|vbs|bat|cmd|iso|img|lnk|html?|hta|xlsm|docm)$")


def simples(t):
    return unicodedata.normalize("NFKD", str(t or "")).encode("ascii", "ignore").decode().lower().strip()


def dominio(t):
    """Domínio de um e-mail ou link."""
    return re.split(r"[/?#:]", re.sub(r"^[a-z]+://", "", simples(t)).split("@")[-1])[0].removeprefix("www.")


def mesmo(a, b):
    """Mesmo domínio ou subdomínio."""
    return a == b or a.endswith("." + b) or b.endswith("." + a)


def distancia(a, b):
    """Quantas letras é preciso mudar para uma palavra virar a outra (Levenshtein)."""
    linha = list(range(len(b) + 1))
    for i, x in enumerate(a, 1):
        nova = [i]
        for j, y in enumerate(b, 1):
            nova.append(min(linha[j] + 1, nova[-1] + 1, linha[j - 1] + (x != y)))
        linha = nova
    return linha[-1]


def imita(d):
    """Domínio confiável que d tenta imitar, ou None."""
    if any(mesmo(d, c) for c in comum.DOMINIOS_CONFIAVEIS):
        return None
    limpo = d.replace("rn", "m").replace("0", "o").replace("1", "l").replace("vv", "w")
    return next((c for c in comum.DOMINIOS_CONFIAVEIS if limpo == c or distancia(d, c) == 1), None)


def avaliar(m):
    """m: remetente, responder, assunto, texto, link, destino, anexo. Devolve (nota de 0 a 100, sinais)."""
    d, sinais = dominio(m["remetente"]), []
    if alvo := imita(d):
        sinais.append((45, f"domínio {d} imita {alvo}"))
    if m["responder"] and not mesmo(dominio(m["responder"]), d):
        sinais.append((20, "resposta vai para outro domínio"))
    if m["link"] and m["destino"] and "." in str(m["link"]) and not mesmo(dominio(m["link"]), dominio(m["destino"])):
        sinais.append((30, f"link mostra {dominio(m['link'])}, mas abre {dominio(m['destino'])}"))
    if m["anexo"] and ANEXO.search(simples(m["anexo"])):
        sinais.append((35, "anexo de tipo perigoso"))
    corpo = simples(f"{m['assunto']} {m['texto']}")
    if URGENCIA.search(corpo):
        sinais.append((10, "tom de urgência"))
    if PEDIDO.search(corpo):
        sinais.append((10, "pede senha ou pagamento"))
    return min(100, sum(p for p, _ in sinais)), [s for _, s in sinais]


def decisao(nota):
    return "Bloquear" if nota >= comum.CORTE_BLOQUEAR else "Revisar" if nota >= comum.CORTE_REVISAR else "Entregar"


def carregar():
    return [dict(codigo=r["Código"], remetente=r["Remetente"], responder=r["Responder para"], assunto=r["Assunto"], texto=r["Texto"],
                 link=r["Texto do link"], destino=r["Destino do link"], anexo=r["Anexo"], golpe=comum.sim(r["Era golpe"]))
            for r in comum.ler("E-mails", ["Código", "Remetente", "Responder para", "Assunto", "Texto", "Texto do link", "Destino do link", "Anexo", "Era golpe"])]


def acerto(msgs):
    """(golpes bloqueados ou em revisão, golpes, legítimos retidos, legítimos)."""
    ret = [(m["golpe"], decisao(avaliar(m)[0]) != "Entregar") for m in msgs]
    return sum(g and r for g, r in ret), sum(g for g, _ in ret), sum(r and not g for g, r in ret), sum(not g for g, _ in ret)


def main():
    msgs = carregar()
    linhas = [[m["codigo"], m["remetente"], m["assunto"], n, decisao(n), "; ".join(s) or "nenhum", "Sim" if m["golpe"] else "Não"]
              for m, (n, s) in sorted(((m, avaliar(m)) for m in msgs), key=lambda x: -x[1][0])]
    comum.gravar("4_emails_falsos", {"E-mails": (["Código", "Remetente", "Assunto", "Nota de risco", "Decisão", "Sinais", "Era golpe"], linhas, {}, [])},
                 [f"Nota a partir de {comum.CORTE_BLOQUEAR}: bloquear. A partir de {comum.CORTE_REVISAR}: revisar. Os domínios confiáveis ficam em comum.py.",
                  "Golpe sem link, anexo ou domínio parecido (alguém se passando pelo diretor, por exemplo) passa por estas regras. Treinar as pessoas continua necessário.",
                  "Complementa, e não substitui, o filtro do provedor de e-mail e as proteções SPF, DKIM e DMARC."])
    a, g, f, leg = acerto(msgs)
    print(f"{a} de {g} golpes retidos; {f} de {leg} e-mails legítimos retidos por engano.")


if __name__ == "__main__":
    main()
