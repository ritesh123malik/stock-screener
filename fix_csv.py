import csv

# We will manually create the file with the top 50 Nifty stocks 
# (This guarantees it works. You can add more later if needed.)
stocks = [
    "RELIANCE", "TCS", "HDFCBANK", "INFY", "ICICIBANK", "HINDUNILVR", "ITC", 
    "SBIN", "BHARTIARTL", "LICI", "KOTAKBANK", "LT", "AXISBANK", "HCLTECH", 
    "ASIANPAINT", "BAJFINANCE", "MARUTI", "ULTRACEMCO", "SUNPHARMA", "TITAN",
    "TATASTEEL", "NTPC", "POWERGRID", "M&M", "ADANIENT", "BAJAJFINSV", 
    "JSWSTEEL", "COALINDIA", "TATASTAM", "ADANIPORTS", "ONGC", "BPCL", 
    "WIPRO", "HDFCLIFE", "SBILIFE", "DRREDDY", "GRASIM", "BRITANNIA", 
    "TECHM", "HINDALCO", "CIPLA", "EICHERMOT", "INDUSINDBK", "NESTLEIND", 
    "TATAMOTORS", "DIVISLAB", "HEROMOTOCO", "APOLLOHOSP", "TATACONSUM", "UPL"
]

print("🛠️ Fixing your CSV file...")

try:
    with open("nifty500.csv", "w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["Symbol"]) # Header
        for stock in stocks:
            writer.writerow([stock]) # Data
            
    print("✅ Success! Created 'nifty500.csv' with top 50 stocks.")
    print("👉 Now restart your 'app.py' server.")
    
except Exception as e:
    print(f"❌ Failed to create file: {e}")