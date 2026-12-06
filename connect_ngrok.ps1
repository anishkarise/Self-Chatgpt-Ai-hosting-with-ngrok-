
# ============================================
# Self ChatGPT - Complete Ngrok Setup & Connect
# Run this as Administrator in PowerShell
# ============================================

$ErrorActionPreference = "Stop"
$ngrokZip = "$env:TEMP\ngrok.zip"
$ngrokExe = "D:\pesonal_ai_goat\ngrok.exe"
$token = "3LYUfGWeIo8YKA8PIVK127au6tt_5JHguysaV97yZqwy9JfaM"

Write-Host "`n========================================" -ForegroundColor Cyan
Write-Host "  Self ChatGPT - Ngrok Auto-Setup" -ForegroundColor Cyan
Write-Host "========================================`n" -ForegroundColor Cyan

# Step 1: Check if ngrok.exe already exists
if (Test-Path $ngrokExe) {
    Write-Host "[OK] ngrok.exe already installed!" -ForegroundColor Green
} else {
    # Step 2: Download ngrok
    Write-Host "[DOWNLOAD] Downloading ngrok..." -ForegroundColor Yellow
    
    try {
        Invoke-WebRequest -Uri "https://bin.equinox.io/c/bNyj1mQVY4c/ngrok-3.14.2-windows-amd64.zip" -OutFile $ngrokZip -UseBasicParsing
        Write-Host "[OK] Download complete!`n" -ForegroundColor Green
        
        # Step 3: Extract using .NET (bypasses Defender issues)
        Write-Host "[EXTRACT] Extracting ngrok..." -ForegroundColor Yellow
        
        Add-Type -AssemblyName System.IO.Compression.FileSystem
        $zip = [System.IO.Compression.ZipFile]::OpenRead($ngrokZip)
        $zip.Entries | Where-Object { $_.Name -eq "ngrok.exe" } | ForEach-Object {
            [System.IO.Compression.ZipFileExtensions]::ExtractToFile($_, $ngrokExe, $true)
        }
        $zip.Dispose()
        Remove-Item $ngrokZip -Force
        
        if (Test-Path $ngrokExe) {
            Write-Host "[OK] ngrok.exe installed!`n" -ForegroundColor Green
        } else {
            throw "Extraction failed - ngrok.exe not found"
        }
    } catch {
        Write-Host "`n[ERROR] Setup failed: $_" -ForegroundColor Red
        Write-Host "`nPlease download manually:" -ForegroundColor Yellow
        Write-Host "  1. Go to https://ngrok.com/download" -ForegroundColor White
        Write-Host "  2. Download for Windows" -ForegroundColor White
        Write-Host "  3. Extract ngrok.exe to D:\pesonal_ai_goat\" -ForegroundColor White
        Read-Host "`nPress Enter to exit"
        exit 1
    }
}

# Step 4: Verify server is running
Write-Host "[CHECK] Verifying chatbot server..." -ForegroundColor Yellow
try {
    $response = Invoke-WebRequest -Uri "http://localhost:8080/api/health" -UseBasicParsing -TimeoutSec 3
    Write-Host "[OK] Chatbot server is running!`n" -ForegroundColor Green
} catch {
    Write-Host "[WARN] Chatbot server not responding!" -ForegroundColor Red
    Write-Host "   Start it first: cd D:\pesonal_ai_goat && python app.py`n" -ForegroundColor Yellow
    Read-Host "Press Enter to continue anyway"
}

# Step 5: Start ngrok tunnel
Write-Host "`n========================================" -ForegroundColor Cyan
Write-Host "  🚀 Starting ngrok tunnel..." -ForegroundColor Cyan
Write-Host "========================================`n" -ForegroundColor Cyan
Write-Host "Your public URL will appear below!`n" -ForegroundColor Green

cd D:\pesonal_ai_goat
.\ngrok http 8080 --authtoken $token
