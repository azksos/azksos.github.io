@echo off
cd /d "%~dp0"
:menu
cls
echo ===== ALMOXARIFADO =====
echo 1 - Registrar entrada ou saida
echo 2 - Gerar pedidos de compra
echo 3 - Criar rascunhos dos pedidos no Outlook
echo 4 - Importar NF-e (pasta xml_nfe)
echo 5 - Inventario: gerar folha de contagem
echo 6 - Inventario: ver divergencias
echo 7 - Inventario: lancar ajustes
echo 8 - Relatorio do mes atual
echo 0 - Sair
set "op="
set /p op=Opcao: 
if "%op%"=="1" wscript 1_registrar_movimento.vbs
if "%op%"=="2" py 2_pedidos_compra.py
if "%op%"=="3" wscript 2b_rascunhos_outlook.vbs
if "%op%"=="4" py 3_importar_nfe.py
if "%op%"=="5" py 4_inventario.py gerar
if "%op%"=="6" py 4_inventario.py comparar
if "%op%"=="7" py 4_inventario.py ajustar
if "%op%"=="8" py 5_relatorio_mensal.py
if "%op%"=="0" exit /b
pause
goto menu
