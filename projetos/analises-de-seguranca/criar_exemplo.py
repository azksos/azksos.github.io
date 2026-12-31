"""Recria dados.xlsx com dados fictícios. APAGA o atual.

IPs das faixas reservadas para documentação e domínios .example: não pertencem a ninguém.
"""
import random
from datetime import datetime, timedelta
from pathlib import Path

from openpyxl import Workbook

from comum import enfeitar

random.seed(5)
HOJE = datetime(2026, 12, 31, 8, 0)
USUARIOS = ["ana.lima", "bruno.reis", "carla.nunes", "davi.rocha", "elisa.melo", "fabio.costa", "gisele.pinto", "hugo.alves"]
wb = Workbook()
wb.active.title = "Referência"
wb.active.append(["Item", "Valor"])
wb.active.append(["Data de referência (vazio = agora)", HOJE])


def aba(nome, cab, linhas):
    ws = wb.create_sheet(nome)
    ws.append(cab)
    for linha in linhas:
        ws.append(linha)
    for coluna in ws.iter_cols(min_row=2):
        for c in coluna:
            if isinstance(c.value, datetime):
                c.number_format = "dd/mm/yyyy hh:mm:ss" if nome == "Logins" else "dd/mm/yyyy hh:mm" if nome == "Backups" else "dd/mm/yyyy"


log = []
for d in range(3):   # três dias de uso normal, com erros de digitação
    for i, u in enumerate(USUARIOS):
        for _ in range(random.randint(2, 4)):
            t = datetime(2026, 12, 28 + d, random.randint(7, 17), random.randint(0, 59), random.randint(0, 59))
            ip = f"192.0.2.{10 + i}"
            if random.random() < 0.25:
                log.append((t - timedelta(seconds=20), u, ip, "Falha"))
            log.append((t, u, ip, "Sucesso"))
t = datetime(2026, 12, 29, 2, 14)
for k in range(26):   # força bruta que termina em acesso
    log.append((t + timedelta(seconds=17 * k), "fabio.costa", "203.0.113.45", "Falha"))
log.append((t + timedelta(minutes=9), "fabio.costa", "203.0.113.45", "Sucesso"))
t = datetime(2026, 12, 30, 3, 40)
for k, u in enumerate(USUARIOS[:7]):   # mesma senha testada em vários usuários
    log.append((t + timedelta(minutes=2 * k), u, "198.51.100.77", "Falha"))
t = datetime(2026, 12, 30, 10, 5)
for k in range(5):   # pessoa que esqueceu a senha: não deve virar alerta
    log.append((t + timedelta(seconds=40 * k), "carla.nunes", "192.0.2.12", "Falha"))
log.append((t + timedelta(minutes=4), "carla.nunes", "192.0.2.12", "Sucesso"))
aba("Logins", ["Data e hora", "Usuário", "IP", "Resultado"], sorted(log))

aba("Vulnerabilidades", ["Código", "Sistema", "Falha", "CVSS", "Explorada", "Exposta na internet", "Criticidade", "Encontrada em"], [
    [f"VUL-{i:03}", s, f, c, e, x, k, HOJE - timedelta(d)] for i, (s, f, c, e, x, k, d) in enumerate([
        ("Servidor de testes", "Execução remota em biblioteca antiga", 9.8, "Não", "Não", 1, 20),
        ("Portal de fornecedores", "Falha de autenticação", 8.1, "Sim", "Sim", 3, 12),
        ("VPN", "Versão sem correção", 7.5, "Sim", "Sim", 3, 34),
        ("ERP", "Permissão excessiva em serviço", 7.8, "Não", "Não", 3, 75),
        ("Site institucional", "Componente desatualizado", 6.1, "Sim", "Sim", 1, 41),
        ("Impressora do escritório", "Senha padrão", 9.1, "Não", "Não", 1, 60),
        ("Servidor de arquivos", "Protocolo antigo ativo", 8.8, "Sim", "Não", 3, 28),
        ("Coletor de dados", "Sistema sem suporte", 7.0, "Não", "Não", 2, 110),
        ("E-mail", "Configuração fraca de criptografia", 5.3, "Não", "Sim", 3, 18),
        ("Notebook da recepção", "Navegador desatualizado", 8.8, "Não", "Não", 1, 9)], 1)])

aba("Contas", ["Usuário", "Setor", "Situação no RH", "Último acesso", "Duas etapas", "Administrador", "Permissões"], [
    [u, s, r, HOJE - timedelta(d) if d is not None else None, m, a, p] for u, s, r, d, m, a, p in [
        ("ana.lima", "Compras", "Ativo", 1, "Sim", "Não", "Criar pedido"),
        ("bruno.reis", "Financeiro", "Ativo", 2, "Sim", "Não", "Cadastrar fornecedor; Pagar fornecedor"),
        ("carla.nunes", "Almoxarifado", "Ativo", 1, "Não", "Não", "Movimentar estoque; Ajustar inventário"),
        ("davi.rocha", "TI", "Ativo", 1, "Sim", "Sim", "Administração"),
        ("elisa.melo", "Compras", "Ativo", 3, "Sim", "Não", "Aprovar pedido"),
        ("fabio.costa", "TI", "Ativo", 2, "Não", "Sim", "Administração"),
        ("gisele.pinto", "Vendas", "Ativo", 5, "Não", "Não", "Consultar estoque"),
        ("hugo.alves", "Logística", "Ativo", 134, "Sim", "Não", "Movimentar estoque"),
        ("igor.maia", "Financeiro", "Desligado", 47, "Não", "Não", "Pagar fornecedor"),
        ("julia.dias", "TI", "Desligado", 6, "Sim", "Sim", "Administração"),
        ("integra.sap", "Serviço", "Ativo", 210, "Não", "Sim", "Integração"),
        ("karen.luz", "RH", "Ativo", None, "Não", "Não", "Consultar folha")]])

aba("E-mails", ["Código", "Remetente", "Responder para", "Assunto", "Texto", "Texto do link", "Destino do link", "Anexo", "Era golpe"], [
    [f"M-{i:02}", *m] for i, m in enumerate([
        ("financeiro@empresa.example", None, "Relatório de dezembro", "Segue o relatório do mês.", None, None, "relatorio.pdf", "Não"),
        ("suporte@ernpresa.example", None, "Urgente: sua conta será bloqueada", "Confirme sua senha hoje.", "empresa.example", "login.acesso.example", None, "Sim"),
        ("cobranca@banco.example", "atendimento@pagar.example", "Boleto vencido", "Pague imediatamente para evitar bloqueio.", None, None, "boleto.html", "Sim"),
        ("contato@transportes.example", None, "Agendamento de entrega", "A entrega será na terça.", "transportes.example/agenda", "transportes.example", None, "Não"),
        ("diretor@correio.example", None, "Preciso de um favor", "Está ocupado? Me responda por aqui.", None, None, None, "Sim"),
        ("rh@empresa.example", None, "Atualize sua senha", "O prazo para trocar a senha termina hoje.", "empresa.example/senha", "empresa.example", None, "Não"),
        ("nota@banc0.example", None, "Nota fiscal em atraso", "Abra o arquivo em anexo.", None, None, "nota.exe", "Sim"),
        ("vendas@parceiro.example", None, "Proposta comercial", "Conforme conversamos, segue a proposta.", None, None, "proposta.pdf", "Não"),
        ("newsletter@noticias.example", "contato@envios.example", "Novidades da semana", "Veja as principais notícias.", "noticias.example", "envios.example", None, "Não"),
        ("ti@empresa.example", None, "Manutenção no sábado", "O sistema ficará fora do ar às 22h.", None, None, None, "Não")], 1)])

aba("Backups", ["Sistema", "Criticidade", "Último backup", "Perda aceitável (horas)", "Cópia fora do local", "Cópia offline", "Último teste de restauração"], [
    [s, c, HOJE - timedelta(hours=h), a, f, o, HOJE - timedelta(d) if d is not None else None] for s, c, h, a, f, o, d in [
        ("ERP", 3, 5, 12, "Sim", "Sim", 62), ("Servidor de arquivos", 3, 9, 24, "Sim", "Não", 240),
        ("Banco de dados do estoque", 3, 74, 24, "Sim", "Sim", 95), ("E-mail", 2, 20, 24, "Sim", "Sim", 150),
        ("Site institucional", 1, 30, 168, "Não", "Não", None), ("Ponto eletrônico", 2, 12, 24, "Não", "Sim", 410),
        ("Portal de fornecedores", 2, 26, 24, "Sim", "Sim", 30), ("Câmeras", 1, 40, 72, "Não", "Não", None)]])
enfeitar(wb)
wb.save(Path(__file__).resolve().parent / "dados.xlsx")
