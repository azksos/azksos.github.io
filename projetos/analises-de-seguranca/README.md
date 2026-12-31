# Análises de segurança

Cinco análises defensivas em Python que transformam registros comuns de TI em uma lista do que corrigir primeiro.

[Testar a demonstração no navegador](https://azksos.github.io/demos/seguranca/index.html)

| Projeto | Arquivo | Pergunta que responde |
|---|---|---|
| 1. Logins suspeitos | `logins.py` | Alguém está tentando, ou conseguiu, entrar com a senha de outro? |
| 2. Prioridade de correção | `vulnerabilidades.py` | Qual falha corrigir primeiro? |
| 3. Revisão de acessos | `acessos.py` | Quem tem acesso que não deveria ter? |
| 4. E-mails falsos | `phishing.py` | Quais e-mails parecem golpe, e por quê? |
| 5. Backups contra ransomware | `backups.py` | O que voltaria a funcionar se um ataque fosse hoje? |

## Como usar

1. `py -m pip install -r requirements.txt`
2. Substitua os dados de `dados.xlsx`, mantendo os cabeçalhos. Apague a data da aba Referência para usar o momento atual.
3. Ajuste as regras no começo de `comum.py`.
4. `py rodar_tudo.py`, ou rode um arquivo por vez. Os relatórios ficam em `saida`.

## Limites

- São regras simples e explicáveis. Ajudam a priorizar, mas não substituem antivírus, SIEM ou filtro de e-mail.
- Ataque de senha lento ou vindo de muitos endereços pode não ser detectado.
- Golpe sem link, anexo ou domínio parecido passa pela análise de e-mail. No exemplo, isso acontece com 1 dos 4 golpes, e 1 e-mail legítimo é retido por engano.
- Registros de acesso são dados pessoais. Use com autorização e não publique dados reais.

Cada relatório tem uma aba "Como ler" com as regras usadas.

Testes: `py -m pip install pytest` e `py -m pytest testes.py`. Todos os dados são fictícios, com endereços IP e domínios reservados para exemplo. `criar_exemplo.py` recria a planilha e apaga a atual.
