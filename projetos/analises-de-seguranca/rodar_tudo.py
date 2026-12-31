"""Gera os cinco relatórios de uma vez."""
import acessos
import backups
import logins
import phishing
import vulnerabilidades

for projeto in (logins, vulnerabilidades, acessos, phishing, backups):
    print(f"\n{projeto.__doc__.splitlines()[0]}")
    projeto.main()
