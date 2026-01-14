import yfinance as yf
import sqlite3
import time
import atexit
import csv
import threading
import pandas as pd
from flask import Flask, render_template, request, jsonify
from apscheduler.schedulers.background import BackgroundScheduler
import os

app = Flask(__name__)
DB_NAME = "stocks.db"
CSV_FILE = "all_stocks.csv"

# --- GLOBAL LOCK VARIABLE ---
SYNC_LOCK = False

# --- UNIFIED DATABASE SETUP ---
def initialize_database():
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    
    # Standardized Schema
    c.execute('''
        CREATE TABLE IF NOT EXISTS stocks (
            symbol TEXT PRIMARY KEY,
            name TEXT,
            current_price REAL,
            high_52 REAL,
            low_52 REAL,
            last_updated TEXT
        )
    ''')
    
    # Seed data from CSV if empty
    c.execute('SELECT count(*) FROM stocks')
    if c.fetchone()[0] == 0:
        print("Database is empty. Loading data from all_stocks.csv...")
        try:
            with open(CSV_FILE, 'r') as f:
                reader = csv.DictReader(f)
                to_db = []
                for row in reader:
                    # columns must match the INSERT statement below
                    to_db.append((
                        row.get('Symbol'),
                        row.get('Name'),
                        row.get('Current Price'),
                        row.get('High 52'),
                        0.0,  # Default low_52 since CSV might not have it
                        '2025-01-14'
                    ))
                
                c.executemany('''
                    INSERT OR IGNORE INTO stocks 
                    (symbol, name, current_price, high_52, low_52, last_updated) 
                    VALUES (?, ?, ?, ?, ?, ?)
                ''', to_db)
                conn.commit()
                print("✅ Successfully loaded stocks from CSV.")
        except FileNotFoundError:
            print("⚠️ Warning: all_stocks.csv not found. Database will be empty.")
            
    conn.close()

# --- SAFE BATCH DOWNLOADER ---
def sync_stock_data():
    global SYNC_LOCK
    
    if SYNC_LOCK:
        print("⚠️ Sync attempt blocked: A sync is already in progress.")
        return

    try:
        SYNC_LOCK = True
        print(f"[{time.strftime('%H:%M:%S')}] 🚀 Starting Daily Sync...")
        
        if not os.path.exists(CSV_FILE):
            print("❌ Error: 'all_stocks.csv' not found.")
            return

        df = pd.read_csv(CSV_FILE)
        # Ensure we are using the correct column name for symbols
        all_symbols = df['Symbol'].tolist()
        # Add .NS suffix if your CSV doesn't have it (yfinance needs it for Indian stocks)
        # If your CSV already has ".NS", remove the line below.
        all_symbols = [s + ".NS" if not s.endswith(".NS") else s for s in all_symbols]
        
        total_stocks = len(all_symbols)
        
        conn = sqlite3.connect(DB_NAME)
        c = conn.cursor()
        
        CHUNK_SIZE = 50 
        
        for i in range(0, total_stocks, CHUNK_SIZE):
            chunk = all_symbols[i:i + CHUNK_SIZE]
            print(f"🔄 Processing Batch {i}/{total_stocks}...")
            
            try:
                data = yf.download(tickers=" ".join(chunk), period="1y", progress=False, threads=False)
                timestamp = time.strftime('%Y-%m-%d %H:%M:%S')
                
                if 'Close' in data.columns:
                    for symbol in chunk:
                        try:
                            # Handle yfinance data structure
                            if symbol in data['Close'].columns:
                                series = data['Close'][symbol].dropna()
                                
                                if not series.empty:
                                    current_price = series.iloc[-1]
                                    high_52 = series.max()
                                    low_52 = series.min()
                                    
                                    # Strip .NS for display in database if desired
                                    display_symbol = symbol.replace(".NS", "")
                                    
                                    c.execute('''UPDATE stocks 
                                                 SET current_price=?, high_52=?, low_52=?, last_updated=?
                                                 WHERE symbol=?''', 
                                                 (float(current_price), float(high_52), float(low_52), timestamp, display_symbol))
                                    
                                    # If update affected 0 rows (new stock), insert it
                                    if c.rowcount == 0:
                                         c.execute('''INSERT INTO stocks 
                                                 (symbol, name, current_price, high_52, low_52, last_updated) 
                                                 VALUES (?, ?, ?, ?, ?, ?)''', 
                                                 (display_symbol, display_symbol, float(current_price), float(high_52), float(low_52), timestamp))

                        except Exception:
                            continue

                conn.commit()
                
            except Exception as e:
                print(f"⚠️ Batch {i} error: {e}")

            time.sleep(1)

        conn.close()
        print(f"[{time.strftime('%H:%M:%S')}] ✅ Sync Complete.")
        
    except Exception as e:
        print(f"❌ Critical Sync Error: {e}")
    finally:
        SYNC_LOCK = False

# --- ROUTES ---
@app.route('/')
def index():
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    c.execute("SELECT * FROM stocks ORDER BY symbol")
    stocks = c.fetchall()
    conn.close()
    return render_template('index.html', stocks=stocks)

@app.route('/search')
def search():
    query = request.args.get('q', '').upper()
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    sql_query = f"%{query}%"
    c.execute("SELECT * FROM stocks WHERE symbol LIKE ?", (sql_query,))
    results = c.fetchall()
    conn.close()
    return jsonify(results)

@app.route('/sync', methods=['POST'])
def trigger_sync():
    global SYNC_LOCK
    if SYNC_LOCK:
        return jsonify({"status": "⚠️ Sync already running. Please wait."})
    
    thread = threading.Thread(target=sync_stock_data)
    thread.start()
    return jsonify({"status": "Started safely."})

# --- SCHEDULER ---
scheduler = BackgroundScheduler()
scheduler.add_job(func=sync_stock_data, trigger="cron", hour=7, minute=0)
scheduler.start()
atexit.register(lambda: scheduler.shutdown())

if __name__ == '__main__':
    initialize_database() 
    port = int(os.environ.get("PORT", 10000))
    app.run(host='0.0.0.0', port=port)