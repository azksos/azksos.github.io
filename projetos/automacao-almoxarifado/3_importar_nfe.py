"""PROJETO 3 - Lê os XML de NF-e da pasta xml_nfe e lança as entradas.

A aba De-Para liga o código do fornecedor ao seu código interno.
Fator = unidades de estoque por unidade da nota (1 caixa com 100 -> 100).
Uma nota só entra se TODOS os itens estiverem no De-Para.
Avisa quando o preço muda mais de 10% e guarda os XML lançados em xml_nfe/lancadas.
"""
import xml.etree.ElementTree as ET
from datetime import date

from openpyxl.styles import Font, PatternFill

import almox as a

NS = {"n": "http://www.portalfiscal.inf.br/nfe"}
wb = a.abrir()
prods = a.produtos(wb)
lancadas = {m["documento"] for m in a.movimentos(wb)}
wsd = wb["De-Para"]
depara, ultima = {}, 1
for i, r in enumerate(wsd.iter_rows(min_row=2, max_col=5, values_only=True), 2):
    if a.texto(r[1]):
        depara[(a.texto(r[0]), a.texto(r[1]))] = (a.texto(r[3]), r[4])
        ultima = i

novos, alterou, prontos = [], False, []
arquivos = [f for f in sorted((a.PASTA / "xml_nfe").glob("*")) if f.suffix.lower() == ".xml"]
if not arquivos:
    print("Nenhum XML na pasta xml_nfe.")
for arq in arquivos:
    try:
        inf = ET.parse(arq).getroot().find(".//n:infNFe", NS)
    except ET.ParseError as e:
        print(f"{arq.name}: XML inválido ({e})")
        continue
    if inf is None:
        print(f"{arq.name}: não é uma NF-e, ignorado")
        continue
    chave = a.texto(inf.get("Id")).removeprefix("NFE")
    if chave in lancadas:
        print(f"{arq.name}: já lançada, ignorada")
        prontos.append(arq)
        continue
    emit = inf.find("n:emit", NS)
    doc = a.texto(emit.findtext("n:CNPJ", None, NS) or emit.findtext("n:CPF", "", NS))
    nome = emit.findtext("n:xNome", "", NS)
    linhas, pendentes, precos = [], [], []
    for det in inf.findall("n:det", NS):
        pr = det.find("n:prod", NS)
        cod, desc = a.texto(pr.findtext("n:cProd", "", NS)), pr.findtext("n:xProd", "", NS)
        interno, fator = depara.get((doc, cod), ("", None))
        if interno not in prods or not isinstance(fator, (int, float)) or fator <= 0:
            pendentes.append(f"{cod} {desc}")
            if (doc, cod) not in depara:
                ultima += 1
                for col, v in enumerate([doc, cod, desc, None, 1], 1):
                    c = wsd.cell(ultima, col, v)
                    c.font = Font(name=a.FONTE, size=10)
                wsd.cell(ultima, 4).fill = PatternFill("solid", fgColor="FFFF00")
                depara[(doc, cod)] = ("", 1)
                alterou = True
            continue
        qtd = float(pr.findtext("n:qCom", "0", NS)) * fator
        custo, preco = prods[interno]["custo"], float(pr.findtext("n:vUnCom", "0", NS)) / fator
        if custo and preco and abs(preco / custo - 1) > 0.10:
            precos.append(f"  ATENÇÃO: {interno} veio a R$ {preco:.2f}, cadastro R$ {custo:.2f} ({preco / custo - 1:+.0%})")
        linhas.append((date.today(), "Entrada", interno, qtd, nome, chave, "Importação NF-e"))
    if pendentes:
        print(f"{arq.name}: NÃO lançada. Complete na aba De-Para: " + "; ".join(pendentes))
    else:
        novos += linhas
        lancadas.add(chave)
        print(f"{arq.name}: {nome}, {len(linhas)} item(ns) lançado(s)")
        prontos.append(arq)
        for aviso in precos:
            print(aviso)

if novos:
    a.gravar_movimentos(wb, novos)
    for mov in novos:
        a.somar_pedido(wb, mov[2], -mov[3])
if novos or alterou:
    a.salvar_planilha(wb)
# Só move os XML depois que a planilha foi salva
for arq in prontos:
    destino = arq.parent / "lancadas"
    destino.mkdir(exist_ok=True)
    arq.replace(destino / arq.name)
