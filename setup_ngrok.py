import os
import zipfile
import urllib.request
import sys

print("=" * 60)
print("  Self ChatGPT - Ngrok Auto-Setup")
print("=" * 60)
print()

BASE_DIR = r"D:\pesonal_ai_goat"
NGROK_ZIP = os.path.join(BASE_DIR, "ngrok-download.zip")
NGROK_EXE = os.path.join(BASE_DIR, "ngrok.exe")

# Check if already installed
if os.path.exists(NGROK_EXE):
    print("[OK] ngrok.exe already installed!")
    print()
else:
    # Download
    print("[DOWNLOAD] Downloading ngrok...")
    try:
        urllib.request.urlretrieve(
            "https://bin.equinox.io/c/bNyj1mQVY4c/ngrok-3.14.2-windows-amd64.zip",
            NGROK_ZIP
        )
        print("[OK] Download complete!")
    except Exception as e:
        print("[ERROR] Download failed: " + str(e))
        sys.exit(1)
    
    # Extract
    print("[EXTRACT] Extracting ngrok...")
    try:
        with zipfile.ZipFile(NGROK_ZIP, 'r') as z:
            for name in z.namelist():
                if name == "ngrok.exe":
                    z.extract(name, BASE_DIR)
                    print("[OK] Extracted " + name)
        os.remove(NGROK_ZIP)
        print("[OK] Cleaned up zip file")
    except Exception as e:
        print("[ERROR] Extraction failed: " + str(e))
        sys.exit(1)

# Verify
if os.path.exists(NGROK_EXE):
    size = os.path.getsize(NGROK_EXE)
    print()
    print("[SUCCESS] ngrok.exe installed!")
    print("  Location: " + NGROK_EXE)
    print("  Size: {:,} bytes".format(size))
else:
    print()
    print("[ERROR] ngrok.exe not found after extraction!")
    sys.exit(1)

print()
print("=" * 60)
print("  Next step: Run auto_connect_ngrok.bat")
print("=" * 60)
