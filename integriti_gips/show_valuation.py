import pandas as pd
import json
from decimal import Decimal
from datetime import date

def show_valuation_breakdown():
    try:
        # Load daily EMV results
        df_emv = pd.read_csv('daily_emv.csv')
        if df_emv.empty:
            print("No valuation data found. Please run calculator.py first.")
            return
            
        latest_summary = df_emv.iloc[-1]
        total_emv = Decimal(str(latest_summary['emv']))
        
        # We need the holdings at the latest date to show breakdown
        # For simplicity, we can reload prices_cache and daily_emv logic
        with open('prices_cache.json', 'r') as f:
            prices_cache = json.load(f)
            
        # Instead of recalculating everything, let's just use the latest values
        # We'll need the current quantities. We can get these from the calculator's state
        # Or just re-run the logic once for the latest day.
        
        # A more robust show_valuation would read a more detailed daily_breakdown.json
        # But for now, let's just print the high-level and then security details
        
        print("\n" + "="*50)
        print(f" PORTFOLIO VALUATION REPORT - {latest_summary['date']}")
        print("="*50)
        
        print(f"{'Asset Class':<20} {'Value':>15} {'Weight':>10}")
        print("-" * 50)
        equity_val = Decimal(str(latest_summary['equity']))
        cash_val = Decimal(str(latest_summary['cash']))
        
        print(f"{'Equity':<20} ${equity_val:>14,.2f} {float(equity_val/total_emv*100):>9.1f}%")
        print(f"{'Cash':<20} ${cash_val:>14,.2f} {float(cash_val/total_emv*100):>9.1f}%")
        print("-" * 50)
        print(f"{'TOTAL EMV':<20} ${total_emv:>14,.2f} {'100.0%':>10}")
        print("="*50 + "\n")

        # Security Breakdown
        # To get this, we'll actually need to re-scan transactions for latest quantities
        df_txns = pd.read_csv('mock_portfolio.csv')
        holdings = {}
        for _, row in df_txns.iterrows():
            sym = row['symbol']
            qty = Decimal(str(row['quantity']))
            typ = row['type']
            
            if sym not in holdings: holdings[sym] = Decimal("0.0")
            
            if typ in ['Buy', 'Scrip', 'Transfer_In']:
                if sym == 'CASH': continue
                holdings[sym] += qty
            elif typ in ['Sell', 'Transfer_Out']:
                if sym == 'CASH': continue
                holdings[sym] -= qty
        
        print(" SECURITY BREAKDOWN")
        print("-" * 50)
        print(f"{'Symbol':<10} {'Qty':>10} {'Price':>12} {'Value':>15}")
        
        for sym, qty in holdings.items():
            if qty == 0 or sym == 'CASH': continue
            
            # Get latest price
            prices = prices_cache.get(sym, {}).get('prices_base_currency', {})
            latest_date = max(prices.keys())
            price = Decimal(str(prices[latest_date]))
            val = qty * price
            
            print(f"{sym:<10} {float(qty):>10,.2f} ${float(price):>11,.2f} ${float(val):>14,.2f}")
        
        print("-" * 50 + "\n")

    except Exception as e:
        print(f"Error generating report: {e}")

if __name__ == "__main__":
    show_valuation_breakdown()
