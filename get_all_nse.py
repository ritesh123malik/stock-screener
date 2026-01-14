import requests
import csv
import pandas as pd
import io

# URL for ALL active NSE equity stocks
URL = "https://archives.nseindia.com/content/equities/EQUITY_L.csv"

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
}

print("⬇️  Downloading ALL NSE Stocks (approx 1900+)...")

try:
    response = requests.get(URL, headers=HEADERS, timeout=10)
    
    if response.status_code == 200:
        # NSE CSVs are sometimes messy, so we read it carefully
        csv_data = response.content.decode('utf-8')
        
        # Load into Pandas to clean it
        df = pd.read_csv(io.StringIO(csv_data))
        
        # The symbol column is usually 'SYMBOL'
        if 'SYMBOL' in df.columns:
            # Create a clean list with only the symbol column
            clean_df = df[['SYMBOL']].copy()
            
            # Save to the file your app reads
            clean_df.to_csv("nifty500.csv", index=False)
            
            print(f"✅ Success! Found {len(clean_df)} active stocks.")
            print("📄 Overwrote 'nifty500.csv' with the full list.")
            print("👉 Restart 'app.py' to load the full market.")
        else:
            print("❌ Error: Could not find 'SYMBOL' column in the downloaded data.")
    else:
        print(f"❌ Failed to download. Status: {response.status_code}")

except Exception as e:
    print(f"❌ Error: {e}")