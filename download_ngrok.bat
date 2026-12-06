@echo off
chcp 65001 >nul
title Self ChatGPT - Download ngrok
cls

echo ========================================
echo   📥 Downloading ngrok...
echo ========================================
echo.

powershell -Command "Invoke-WebRequest -Uri 'https://bin.equinox.io/c/bNyj1mQVY4c/ngrok-3.14.2-windows-amd64.zip' -OutFile 'ngrok-temp.zip'" 2>nul

if exist "ngrok-temp.zip" (
    echo [OK] Download complete!
    echo [EXTRACT] Extracting...
    
    powershell -Command "$zip='ngrok-temp.zip'; $dest='.'; Add-Type -AssemblyName System.IO.Compression.FileSystem; [System.IO.Compression.ZipFile]::ExtractToDirectory($zip, $dest); Remove-Item $zip" 2>nul
    
    if exist "ngrok.exe" (
        echo.
        echo ========================================
        echo   ✅ ngrok.exe installed successfully!
        echo ========================================
        echo.
        echo To start the tunnel, run:
        echo   auto_connect_ngrok.bat
        echo.
    ) else (
        echo.
        echo [ERROR] Extraction failed!
        echo Please download manually from: https://ngrok.com/download
        echo And extract ngrok.exe to this folder.
        echo.
    )
) else (
    echo.
    echo [ERROR] Download failed!
    echo Please download manually from: https://ngrok.com/download
    echo And extract ngrok.exe to this folder.
    echo.
)

pause
