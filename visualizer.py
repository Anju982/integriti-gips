import pandas as pd
import matplotlib.pyplot as plt
import yfinance as yf
from datetime import datetime

def generate_plots():
    try:
        # 1. Load Data
        df_emv = pd.read_csv('daily_emv.csv')
        df_emv['date'] = pd.to_datetime(df_emv['date'])
        df_emv.set_index('date', inplace=True)
        
        df_sec = pd.read_csv('daily_security_returns.csv')
        df_sec['date'] = pd.to_datetime(df_sec['date'])
        
        # 2. Fetch Benchmark (SPY) for comparison
        start_date = df_emv.index.min()
        end_date = df_emv.index.max()
        spy = yf.download('SPY', start=start_date, end=end_date)['Adj Close']
        spy_returns = spy.pct_change().dropna()
        spy_cum = (1 + spy_returns).cumprod()
        
        # 3. Plot 1: Cumulative Returns (Portfolio vs Benchmark)
        plt.figure(figsize=(12, 6))
        
        # Portfolio Cumulative (Net)
        port_cum = (1 + df_emv['net_return']).cumprod()
        plt.plot(port_cum, label='Portfolio (Net)', linewidth=2, color='#1f77b4')
        
        # Portfolio Cumulative (Gross)
        port_gross_cum = (1 + df_emv['gross_return']).cumprod()
        plt.plot(port_gross_cum, label='Portfolio (Gross)', linewidth=1.5, linestyle='--', color='#ff7f0e')
        
        # Benchmark
        # Reindex spy_cum to match portfolio dates
        spy_cum = spy_cum.reindex(df_emv.index).ffill()
        spy_cum = spy_cum / spy_cum.iloc[0] # Normalize to 1 at start
        plt.plot(spy_cum, label='Benchmark (SPY)', linewidth=2, color='#2ca02c')
        
        plt.title('Integriti-GIPS: Cumulative Performance vs Benchmark', fontsize=14)
        plt.xlabel('Date')
        plt.ylabel('Growth of $1')
        plt.legend()
        plt.grid(True, alpha=0.3)
        plt.savefig('cumulative_performance.png')
        print("✓ Created cumulative_performance.png")
        
        # Plot 2: Asset Allocation over time
        plt.figure(figsize=(12, 6))
        plt.stackplot(df_emv.index, 
                      df_emv['equity'], 
                      df_emv['cash'], 
                      df_emv['accrued_income'],
                      labels=['Equity', 'Cash', 'Accrued Income'],
                      alpha=0.8)
        plt.title('Portfolio Composition Over Time', fontsize=14)
        plt.ylabel('Value ($)')
        plt.legend(loc='upper left')
        plt.grid(True, alpha=0.3)
        plt.savefig('portfolio_composition.png')
        print("✓ Created portfolio_composition.png")

        # Plot 3: Security-wise Performance (Growth of $1)
        plt.figure(figsize=(12, 6))
        for symbol in df_sec['symbol'].unique():
            s_data = df_sec[df_sec['symbol'] == symbol].sort_values('date')
            s_cum = (1 + s_data['return']).cumprod()
            plt.plot(s_data['date'], s_cum, label=symbol)
            
        plt.title('Security-Level Performance (Growth of $1)', fontsize=14)
        plt.xlabel('Date')
        plt.ylabel('Cumulative Return')
        plt.legend()
        plt.grid(True, alpha=0.3)
        plt.savefig('security_performance.png')
        print("✓ Created security_performance.png")
        
    except Exception as e:
        print(f"Error generating plots: {e}")

if __name__ == "__main__":
    generate_plots()
