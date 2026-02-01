import pandas as pd
import json
from datetime import datetime, date, timedelta
from decimal import Decimal
from .models import Transaction, TransactionType

def load_data():
    # Load transactions using Pandas for easier grouping/sorting
    df_txns = pd.read_csv('mock_portfolio.csv')
    df_txns['date'] = pd.to_datetime(df_txns['date']).dt.date
    
    # Load cached prices
    with open('prices_cache.json', 'r') as f:
        prices_cache = json.load(f)
        
    return df_txns, prices_cache

def calculate_daily_emv():
    df_txns, prices_cache = load_data()
    
    start_date = df_txns['date'].min()
    end_date = date.today()
    date_range = pd.date_range(start=start_date, end=end_date, freq='D').date
    
    daily_results = []
    
    # Trackers
    holdings = {} # symbol -> quantity (Decimal)
    cash_balance = Decimal("0.0")
    accrued_income = Decimal("0.0")
    prev_emv = Decimal("0.0")
    
    # Per-security trackers
    # symbol -> {prev_mv, accrued, prev_emv}
    security_meta = {} 
    daily_security_results = []
    
    # Last known prices for forward-filling
    last_prices = {} 

    for current_date in date_range:
        # 1. Process transactions for this day
        day_txns = df_txns[df_txns['date'] == current_date]
        
        daily_ecf = Decimal("0.0") # External Cash Flow (Contributions/Withdrawals)
        daily_mgmt_fees = Decimal("0.0") # Investment Management Fees
        
        # symbol -> {ecf, income_accrued, income_received}
        security_day_txns = {} 
        
        for _, row in day_txns.iterrows():
            txn = Transaction(**row.to_dict())
            symbol = txn.symbol
            qty = Decimal(str(txn.quantity))
            price = Decimal(str(txn.price))
            fees = Decimal(str(txn.fees))
            
            if symbol not in holdings:
                holdings[symbol] = Decimal("0.0")
            if symbol not in security_day_txns:
                security_day_txns[symbol] = {'ecf': Decimal("0.0"), 'income_accrued': Decimal("0.0"), 'income_received': Decimal("0.0")}
                
            if txn.type == TransactionType.BUY:
                holdings[symbol] += qty
                cash_balance -= (qty * price) + fees
                security_day_txns[symbol]['ecf'] += (qty * price) + fees
            elif txn.type == TransactionType.SELL:
                holdings[symbol] -= qty
                cash_balance += (qty * price) - fees
                security_day_txns[symbol]['ecf'] -= (qty * price) - fees
            elif txn.type == TransactionType.DIVIDEND:
                # GIPS: Dividends recognized on ex-date, so this is just cash settlement
                amount = qty * price
                cash_balance += amount
                accrued_income -= amount # Reduce accrual as it's now cash
                if symbol != 'CASH':
                    security_day_txns[symbol]['income_received'] += amount
            elif txn.type == TransactionType.EX_DIVIDEND:
                # Accrue dividend on ex-date
                amount = qty * price
                accrued_income += amount
                if symbol != 'CASH':
                    security_day_txns[symbol]['income_accrued'] += amount
            elif txn.type == TransactionType.MANAGEMENT_FEE:
                amount = (qty * price) + fees
                cash_balance -= amount
                daily_mgmt_fees += amount
            elif txn.type == TransactionType.SCRIP:
                holdings[symbol] += qty
            elif txn.type == TransactionType.TRANSFER_IN:
                if symbol == 'CASH':
                    cash_balance += qty
                    daily_ecf += qty
                else:
                    # Non-cash transfer in is also an ECF (asset-weighted)
                    holdings[symbol] += qty
                    daily_ecf += qty * price
                    security_day_txns[symbol]['ecf'] += qty * price
            elif txn.type == TransactionType.TRANSFER_OUT:
                if symbol == 'CASH':
                    cash_balance -= qty
                    daily_ecf -= qty
                else:
                    holdings[symbol] -= qty
                    daily_ecf -= qty * price
                    security_day_txns[symbol]['ecf'] -= qty * price
                
        # 2. Update Market Value
        equity_value = Decimal("0.0")
        current_date_iso = current_date.isoformat()
        
        for symbol, qty in holdings.items():
            if qty == 0: continue
            
            # Get price from cache
            symbol_prices = prices_cache.get(symbol, {}).get('prices_base_currency', {})
            price_val = symbol_prices.get(current_date_iso)
            
            if price_val is not None:
                current_price = Decimal(str(price_val))
                last_prices[symbol] = current_price
            else:
                # Forward-fill from last known price
                current_price = last_prices.get(symbol, Decimal("0.0"))
            
            equity_value += qty * current_price
            
            # --- Per-Security Return Logic ---
            if symbol not in security_meta:
                security_meta[symbol] = {'prev_emv': Decimal("0.0"), 'accrued': Decimal("0.0")}
            
            s_prev_emv = security_meta[symbol]['prev_emv']
            s_accrued = security_meta[symbol]['accrued']
            
            # Update accrual for this security
            s_day_data = security_day_txns.get(symbol, {'ecf': Decimal("0.0"), 'income_accrued': Decimal("0.0"), 'income_received': Decimal("0.0")})
            s_accrued += s_day_data['income_accrued'] - s_day_data['income_received']
            
            s_emv = (qty * current_price) + s_accrued
            
            s_return = 0.0
            if s_prev_emv > 0:
                s_return = float((s_emv - s_day_data['ecf']) / s_prev_emv - 1)
            
            daily_security_results.append({
                'date': current_date,
                'symbol': symbol,
                'emv': float(s_emv),
                'return': s_return
            })
            
            # Update meta for next day
            security_meta[symbol]['prev_emv'] = s_emv
            security_meta[symbol]['accrued'] = s_accrued
            
        # GIPS Formula: V_t = (P_t * Q_t) + A_t
        emv = equity_value + cash_balance + accrued_income
        
        # 3. Calculate Returns (TWR)
        # Net Return: after transaction costs and management fees
        # Gross Return: after transaction costs only
        
        net_return = 0.0
        gross_return = 0.0
        
        if prev_emv > 0:
            # Net return is based on the EMV (which has mgmt fees deducted)
            net_return = float((emv - daily_ecf) / prev_emv - 1)
            # Gross return adds back the management fees to the numerator
            gross_return = float((emv + daily_mgmt_fees - daily_ecf) / prev_emv - 1)
        elif daily_ecf > 0:
            net_return = 0.0
            gross_return = 0.0
            
        daily_results.append({
            'date': current_date,
            'cash': float(cash_balance),
            'equity': float(equity_value),
            'accrued_income': float(accrued_income),
            'emv': float(emv),
            'ecf': float(daily_ecf),
            'mgmt_fees': float(daily_mgmt_fees),
            'return': net_return, # default for existing code
            'net_return': net_return,
            'gross_return': gross_return
        })
        
        prev_emv = emv

    # Save to CSV
    df_emv = pd.DataFrame(daily_results)
    df_emv.to_csv('daily_emv.csv', index=False)
    
    df_sec = pd.DataFrame(daily_security_results)
    df_sec.to_csv('daily_security_returns.csv', index=False)
    
    print(f"Daily EMV & Returns calculated and saved to daily_emv.csv. Total rows: {len(df_emv)}")
    print(f"Daily Security Returns saved to daily_security_returns.csv. Total rows: {len(df_sec)}")
    return df_emv

if __name__ == "__main__":
    calculate_daily_emv()
