@echo off
title Self ChatGPT - Ngrok Tunnel
cls

echo ========================================
echo   🔗 Connecting to ngrok...
echo ========================================
echo.

REM Set your auth token
set NGROK_AUTH_TOKEN=3LYUfGWeIo8YKA8PIVK127au6tt_5JHguysaV97yZqwy9JfaM

REM Start ngrok tunnel on port 8080
ngrok http 8080 --authtoken %NGROK_AUTH_TOKEN%

pause
