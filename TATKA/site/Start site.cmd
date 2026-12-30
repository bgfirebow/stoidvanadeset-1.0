@echo off
title Sto i 12 - server
cd /d "%~dp0"
echo Starting the site on http://127.0.0.1:5112  (close this window to stop it)
dotnet run --project "%~dp0Sto12.csproj" --urls http://127.0.0.1:5112
pause
