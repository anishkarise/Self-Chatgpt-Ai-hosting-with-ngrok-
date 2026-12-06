
================================================================================
🔗 HOW TO CONNECT YOUR CHATBOT (3 EASY STEPS)
================================================================================

STEP 1: DOWNLOAD NGROK (2 minutes)
───────────────────────────────────────────────────────────────────────────────
1. Open your browser and go to: https://ngrok.com/download
2. Click "Download for Windows"
3. A ZIP file will download (about 12 MB)

STEP 2: EXTRACT AND MOVE NGROK.EXE
───────────────────────────────────────────────────────────────────────────────
1. Open the downloaded ZIP file
2. Find ngrok.exe inside it
3. Copy ngrok.exe to this folder: D:\pesonal_ai_goat\

Now you should see ngrok.exe in your project folder alongside app.py

STEP 3: START THE TUNNEL
───────────────────────────────────────────────────────────────────────────────
Open a NEW terminal window and run these commands:

    cd D:\pesonal_ai_goat
    ngrok http 8080 --authtoken 3LYUfGWeIo8YKA8PIVK127au6tt_5JHguysaV97yZqwy9JfaM

You'll see output like this:

    Session Status    online
    Account            Your Name (Plan: Free)
    Update             Version 3.14.2
    Region             United States (us)
    Latency            20ms
    Web Interface      http://127.0.0.1:4040
    Forwarding         https://abc123def456.ngrok.io -> http://localhost:8080

⚠️  COPY THIS URL: https://abc123def456.ngrok.io
    Share it with anyone in the world!

================================================================================
✅ YOUR SERVER IS ALREADY RUNNING AT: http://localhost:8080
================================================================================

TROUBLESHOOTING:
───────────────────────────────────────────────────────────────────────────────
• If you get "ngrok not found" after step 3, make sure ngrok.exe is in
  D:\pesonal_ai_goat\ folder

• If port 8080 is already in use, stop the server and restart it:
    cd D:\pesonal_ai_goat
    python app.py

• Your ngrok token is already saved in .env file - no need to add it again

================================================================================
