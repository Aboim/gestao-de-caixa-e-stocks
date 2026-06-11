@echo off
echo Iniciando backend (API)...
cd BACKEND
start cmd /k "python -m uvicorn main:app"

echo Aguardando o backend estar pronto (5 segundos)...
timeout /t 5 /nobreak >nul

echo Iniciando frontend (Dashboard Flet)...
cd ..
cd FRONTEND
start cmd /k "python main.py"

echo App iniciada. Pode fechar esta janela caso queira.
pause
