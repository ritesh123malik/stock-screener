import pandas as pd
import requests
import io

def generate_master_list():
    print("🚀 Starting Master List Download...")
    all_symbols = []
    
    # --- 1. GET ALL NSE STOCKS (Official & Reliable) ---
    try:
        print("⬇️  Downloading Official NSE List...")
        
        # This is the official NSE archive link (Stable)
        url_nse = "https://archives.nseindia.com/content/equities/EQUITY_L.csv"
        
        # Headers are required to mimic a real browser
        headers = {
            "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
        }
        
        response = requests.get(url_nse, headers=headers, timeout=10)
        
        if response.status_code == 200:
            csv_data = response.content.decode('utf-8')
            df_nse = pd.read_csv(io.StringIO(csv_data))
            
            # The column is named 'SYMBOL' in the official file
            if 'SYMBOL' in df_nse.columns:
                nse_symbols = [f"{x}.NS" for x in df_nse['SYMBOL'].tolist()]
                all_symbols.extend(nse_symbols)
                print(f"✅ Successfully added {len(nse_symbols)} NSE stocks.")
            else:
                print("⚠️ Warning: 'SYMBOL' column not found in NSE file.")
        else:
            print(f"❌ NSE Download Failed. Status: {response.status_code}")
            
    except Exception as e:
        print(f"❌ Error downloading NSE: {e}")

    # --- 2. BSE FALLBACK (Manual Additions) ---
    # Since there is no stable "All BSE" link, we add major BSE-only stocks here manually.
    # You can add more codes here (e.g., '500002.BO') if you need them.
    bse_manual_list = [
        "500002.BO", # ABB India (BSE)
        "500325.BO", # Reliance (BSE version)
        "500180.BO", # HDFC Bank (BSE version)
        "500182.BO"  # Hero MotoCorp (BSE version)
    ]
    all_symbols.extend(bse_manual_list)
    print(f"ℹ️  Added {len(bse_manual_list)} BSE stocks (Manual List).")

    # --- 3. SAVE TO FILE ---
    # Remove duplicates and save
    final_list = sorted(list(set(all_symbols)))
    
    if len(final_list) > 0:
        with open("all_stocks.csv", "w") as f:
            f.write("Symbol\n")
            for s in final_list:
                f.write(f"{s}\n")
        print(f"🎉 Success! Saved {len(final_list)} stocks to 'all_stocks.csv'")
        print("👉 You can now run 'python3.12 app.py'")
    else:
        print("❌ Error: No stocks were found. Check your internet.")

if __name__ == "__main__":
    generate_master_list()