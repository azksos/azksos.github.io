' PROJETO 1 - Registro rapido de entradas e saidas
' Duplo clique para abrir. Funciona com leitor de codigo de barras (o leitor digita o codigo).
' Textos sem acento de proposito, para nao depender da codificacao do arquivo.
Option Explicit

Const xlUp = -4162
Dim fso, pasta, arquivo, xl, wb, wsP, wsM, total, ultTipo, ultSetor
ultTipo = "S"   ' repete o ultimo tipo e setor, para lancar varios itens seguidos
ultSetor = ""

Set fso = CreateObject("Scripting.FileSystemObject")
pasta = fso.GetParentFolderName(WScript.ScriptFullName)
arquivo = fso.BuildPath(pasta, "almoxarifado.xlsx")
If Not fso.FileExists(arquivo) Then
    MsgBox "Nao encontrei: " & arquivo, vbCritical, "Almoxarifado"
    WScript.Quit 1
End If

Set xl = CreateObject("Excel.Application")
xl.Visible = False
xl.DisplayAlerts = False

On Error Resume Next
Set wb = xl.Workbooks.Open(arquivo)
If Err.Number <> 0 Then
    MsgBox "Erro ao abrir a planilha: " & Err.Description, vbCritical, "Almoxarifado"
    xl.Quit
    WScript.Quit 1
End If
On Error GoTo 0

If wb.ReadOnly Then
    MsgBox "A planilha esta aberta em outro lugar. Feche e tente de novo.", vbExclamation, "Almoxarifado"
    wb.Close False
    xl.Quit
    WScript.Quit 1
End If

Set wsP = wb.Worksheets("Produtos")
Set wsM = wb.Worksheets("Movimentos")
total = 0

Do While RegistrarUm()
    total = total + 1
Loop

wb.Close False   ' cada movimento ja foi salvo
xl.Quit
MsgBox total & " movimento(s) registrado(s).", vbInformation, "Almoxarifado"

' Retorna True se gravou, False se o usuario quer sair
Function RegistrarUm()
    Dim tipo, codigo, linha, saldo, qtd, setor, doc, nova, falhou, msgErro, pendente
    RegistrarUm = False

    Do
        tipo = UCase(Trim(InputBox("E = Entrada" & vbCrLf & "S = Saida" & vbCrLf & vbCrLf & _
               "Deixe vazio para encerrar.", "Tipo de movimento", ultTipo)))
        If tipo = "" Then Exit Function
    Loop Until tipo = "E" Or tipo = "S"

    Do
        codigo = UCase(Trim(InputBox("Codigo do produto (digite ou leia o codigo de barras):", "Produto")))
        If codigo = "" Then Exit Function
        linha = AcharProduto(codigo)
        If linha = 0 Then MsgBox "Codigo nao cadastrado: " & codigo, vbExclamation, "Almoxarifado"
    Loop While linha = 0

    xl.Calculate
    saldo = wsP.Cells(linha, 12).Value
    Do
        qtd = Trim(InputBox(wsP.Cells(linha, 2).Value & vbCrLf & "Saldo atual: " & saldo & " " & _
              wsP.Cells(linha, 3).Value & vbCrLf & vbCrLf & "Quantidade:", "Quantidade"))
        If qtd = "" Then Exit Function
        If Not IsNumeric(qtd) Then
            MsgBox "Digite apenas numeros.", vbExclamation, "Almoxarifado"
            qtd = 0
        Else
            qtd = CDbl(qtd)
            If qtd <= 0 Then
                MsgBox "A quantidade deve ser maior que zero.", vbExclamation, "Almoxarifado"
            ElseIf tipo = "S" And qtd > saldo Then
                MsgBox "Saldo insuficiente. Disponivel: " & saldo, vbExclamation, "Almoxarifado"
                qtd = 0
            End If
        End If
    Loop While qtd <= 0

    If tipo = "E" Then
        setor = InputBox("Fornecedor ou origem:", "Origem", wsP.Cells(linha, 9).Value)
    Else
        setor = InputBox("Setor que esta retirando:", "Setor", ultSetor)
    End If
    doc = InputBox("Numero do documento ou requisicao (opcional):", "Documento")

    If MsgBox("Confirma?" & vbCrLf & vbCrLf & wsP.Cells(linha, 2).Value & vbCrLf & _
              "Quantidade: " & qtd & vbCrLf & "Setor/origem: " & setor, _
              vbYesNo + vbQuestion, "Almoxarifado") = vbNo Then
        RegistrarUm = RegistrarUm()   ' recomeca este movimento
        Exit Function
    End If

    nova = wsM.Cells(wsM.Rows.Count, 3).End(xlUp).Row + 1
    wsM.Cells(nova, 1).Value = Date
    wsM.Cells(nova, 1).NumberFormat = "dd/mm/yyyy"
    If tipo = "E" Then
        wsM.Cells(nova, 2).Value = "Entrada"
    Else
        wsM.Cells(nova, 2).Value = "Sa" & ChrW(237) & "da"
    End If
    wsM.Cells(nova, 3).Value = wsP.Cells(linha, 1).Value
    wsM.Cells(nova, 4).Value = qtd
    wsM.Cells(nova, 5).Value = setor
    wsM.Cells(nova, 6).NumberFormat = "@"
    wsM.Cells(nova, 6).Value = doc
    wsM.Cells(nova, 7).Value = CreateObject("WScript.Network").UserName

    ' Material que chegou deixa de contar como "ja pedido"
    If tipo = "E" And IsNumeric(wsP.Cells(linha, 11).Value) Then
        pendente = CDbl(wsP.Cells(linha, 11).Value) - qtd
        If pendente < 0 Then pendente = 0
        wsP.Cells(linha, 11).Value = pendente
    End If

    On Error Resume Next
    wb.Save
    falhou = (Err.Number <> 0)
    msgErro = Err.Description
    On Error GoTo 0
    If falhou Then
        MsgBox "NAO foi salvo: " & msgErro, vbCritical, "Almoxarifado"
        Exit Function
    End If

    xl.Calculate
    MsgBox "Registrado! Novo saldo: " & wsP.Cells(linha, 12).Value & vbCrLf & _
           "Situacao: " & wsP.Cells(linha, 13).Value, vbInformation, "Almoxarifado"
    ultTipo = tipo
    If tipo = "S" Then ultSetor = setor
    RegistrarUm = True
End Function

Function AcharProduto(codigo)
    Dim i, ultima
    AcharProduto = 0
    ultima = wsP.Cells(wsP.Rows.Count, 1).End(xlUp).Row
    For i = 2 To ultima
        If UCase(Trim(CStr(wsP.Cells(i, 1).Value))) = codigo Then
            AcharProduto = i
            Exit Function
        End If
    Next
End Function
