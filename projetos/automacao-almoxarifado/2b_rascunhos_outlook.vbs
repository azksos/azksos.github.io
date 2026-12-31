' PROJETO 2 (complemento) - Cria RASCUNHOS no Outlook com os pedidos anexados.
' Nada e enviado: revise e envie pela pasta Rascunhos. Exige o Outlook classico.
Option Explicit

Dim fso, fila, arq, ol, linha, partes, msg, total
Set fso = CreateObject("Scripting.FileSystemObject")
fila = fso.BuildPath(fso.GetParentFolderName(WScript.ScriptFullName), "saida\pedidos\fila_emails.txt")
If Not fso.FileExists(fila) Then
    MsgBox "Rode antes o 2_pedidos_compra.py", vbExclamation, "Pedidos"
    WScript.Quit 1
End If

On Error Resume Next
Set ol = CreateObject("Outlook.Application")
If Err.Number <> 0 Then
    MsgBox "Outlook classico nao encontrado neste computador.", vbCritical, "Pedidos"
    WScript.Quit 1
End If
On Error GoTo 0

total = 0
Set arq = fso.OpenTextFile(fila, 1, False, -1)   ' -1 = Unicode
Do Until arq.AtEndOfStream
    linha = arq.ReadLine
    partes = Split(linha, vbTab)
    If UBound(partes) = 2 Then
        If fso.FileExists(partes(2)) Then
            Set msg = ol.CreateItem(0)
            msg.To = partes(0)
            msg.Subject = "Pedido de compra - " & partes(1)
            msg.Body = "Bom dia," & vbCrLf & vbCrLf & _
                "Segue em anexo nosso pedido de compra. Por favor, confirme pre" & ChrW(231) & _
                "os e prazo de entrega." & vbCrLf & vbCrLf & "Obrigado," & vbCrLf & "Almoxarifado"
            msg.Attachments.Add partes(2)
            msg.Save
            total = total + 1
        End If
    End If
Loop
arq.Close
MsgBox total & " rascunho(s) criado(s) no Outlook.", vbInformation, "Pedidos"
