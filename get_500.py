import requests
import csv
import os

# Official NSE Archive URL for Nifty 500
URL = "https://archives.nseindia.com/content/indices/ind_nifty500list.csv"

# Headers are REQUIRED to pretend we are a real browser (Chrome)
HEADERS = {
    "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8"
}

print("⬇️  Attempting to download official Nifty 500 list...")

try:
    response = requests.get(URL, headers=HEADERS, timeout=10)
    
    if response.status_code == 200:
        # Save the content to nifty500.csv
        with open("nifty500.csv", "wb") as f:
            f.write(response.content)
            
        print("✅ Download Successful!")
        
        # Verify the file is not empty
        file_size = os.path.getsize("nifty500.csv")
        if file_size < 1000:
            print("⚠️ Warning: File seems too small. Check contents.")
        else:
            print(f"📄 Saved 'nifty500.csv' ({file_size} bytes).")
            print("👉 Now restart 'app.py' to load all 501 stocks.")
            
    else:
        print(f"❌ Failed to download. Status Code: {response.status_code}")

except Exception as e:
    print(f"❌ Error: {e}")