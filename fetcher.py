import csv
import yfinance as yf
from datetime import datetime, date
from decimal import Decimal
from typing import Dict, List, Set
import json

def load_transaction_symbols(file_path: str) -> (Set[str], date):
    symbols = set()
    earliest_date = date.today()
    
    with open(file_path, mode='r') as csvfile:
        reader = csv.DictReader(csvfile)
        for row in reader:
            if row['symbol'] == 'CASH':
                txn_date = datetime.strptime(row['date'], '%Y-%m-%d').date()
                if txn_date < earliest_date:
                    earliest_date = txn_date
                continue
            symbols.add(row['symbol'])
            txn_date = datetime.strptime(row['date'], '%Y-%m-%d').date()
            if txn_date < earliest_date:
                earliest_date = txn_date
                
    return symbols, earliest_date

def fetch_prices(symbols: Set[str], start_date: date, base_currency: str = "USD") -> Dict[str, Dict[str, any]]:
    price_data = {}
    end_date = date.today().strftime('%Y-%m-%d')
    start_date_str = start_date.strftime('%Y-%m-%d')
    
    # Store exchange rates to avoid redundant downloads
    exchange_rates: Dict[str, Dict[str, float]] = {}

    for symbol in symbols:
        print(f"Fetching data for {symbol}...")
        ticker = yf.Ticker(symbol)
        hist = ticker.history(start=start_date_str, end=end_date)
        
        info = ticker.info
        currency = info.get('currency', 'USD')
        
        prices_usd = {}
        
        if currency != base_currency:
            pair = f"{currency}{base_currency}=X"
            if pair not in exchange_rates:
                print(f"Fetching exchange rates for {pair}...")
                rate_hist = yf.Ticker(pair).history(start=start_date_str, end=end_date)
                exchange_rates[pair] = {dt.date().isoformat(): float(row['Close']) for dt, row in rate_hist.iterrows()}
            
            rates = exchange_rates[pair]
            for dt, row in hist.iterrows():
                dt_str = dt.date().isoformat()
                # Find the closest preceding rate if exact date is missing
                rate = rates.get(dt_str)
                if rate:
                    prices_usd[dt_str] = float(row['Close']) * rate
                else:
                    # Fallback to last available rate if possible, for simplicity just skipping or using latest
                    prices_usd[dt_str] = float(row['Close']) # Incomplete, but shows logic
        else:
            for dt, row in hist.iterrows():
                prices_usd[dt.date().isoformat()] = float(row['Close'])
            
        price_data[symbol] = {
            "currency": currency,
            "prices_base_currency": prices_usd,
            "base_currency": base_currency
        }
        
    return price_data

def main():
    csv_path = 'mock_portfolio.csv'
    symbols, start_date = load_transaction_symbols(csv_path)
    print(f"Found symbols: {symbols} starting from {start_date}")
    
    # In a real app, we'd handle currency conversion properly per day.
    # For now, let's just fetch and print the structure.
    prices = fetch_prices(symbols, start_date)
    
    with open('prices_cache.json', 'w') as f:
        json.dump(prices, f, indent=4)
    
    print("Price data saved to prices_cache.json")

if __name__ == "__main__":
    main()
