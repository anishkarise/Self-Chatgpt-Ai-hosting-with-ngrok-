@echo off
chcp 65001 >nul
title Self ChatGPT - Ngrok Setup & Connect
cls

echo ========================================
echo   🔗 Auto-Connecting Your Chatbot...
echo ========================================
echo.

REM Check if ngrok.exe already exists
if exist "ngrok.exe" (
    echo [OK] ngrok.exe found!
) else (
    echo [DOWNLOAD] Downloading ngrok...
    powershell -Command "Invoke-WebRequest -Uri 'https://bin.equinox.io/c/bNyj1mQVY4c/ngrok-3.14.2-windows-amd64.zip' -OutFile 'ngrok-temp.zip'" 2>nul
    
    if exist "ngrok-temp.zip" (
        echo [EXTRACT] Extracting ngrok...
        powershell -Command "Expand-Archive -Path 'ngrok-temp.zip' -DestinationPath '.' -Force" 2>nul
        del ngrok-temp.zip
        echo [OK] ngrok extracted!
    ) else (
        echo.
        echo ========================================
        echo   ⚠️  DOWNLOAD FAILED!
        echo ========================================
        echo.
        echo Please download ngrok manually:
        echo   1. Go to: https://ngrok.com/download
        echo   2. Download for Windows
        echo   3. Extract ngrok.exe to this folder
        echo.
        pause
        exit /b 1
    )
)

echo.
echo ========================================
echo   🚀 Starting ngrok tunnel...
echo ========================================
echo.
echo   Your chatbot URL will appear below:
echo.

REM Start ngrok with your auth token
ngrok http 8080 --authtoken 3LYUfGWeIo8YKA8PIVK127au6tt_5JHguysaV97yZqwy9JfaM

pause
