import pandas as pd
import quantstats as qs
import yfinance as yf
from datetime import date
import logging
logging.getLogger('matplotlib.font_manager').setLevel(logging.ERROR)

# Extend QuantStats for GIPS reporting
def generate_visual_report(daily_returns_series, benchmark_ticker="SPY"):
    print(f"Generating QuantStats report vs {benchmark_ticker}...")
    # QuantStats expects a datetime index
    daily_returns_series.index = pd.to_datetime(daily_returns_series.index)
    
    # Generate HTML report
    qs.reports.html(
        daily_returns_series, 
        benchmark=benchmark_ticker, 
        output='gips_performance_report.html',
        title="Integriti-GIPS Equity Strategy"
    )
    print("Report saved to gips_performance_report.html")

def generate_gips_table(daily_emv_df):
    """
    Groups daily returns into an annual GIPS-compliant table.
    """
    df = daily_emv_df.copy()
    df['date'] = pd.to_datetime(df['date'])
    df['year'] = df['date'].dt.year
    
    # 1. Fetch Benchmark Annual Returns
    # For a proper GIPS table, we need annual benchmark returns
    # But we can also calculate them from daily returns if we have them
    
    # 2. Group by year
    # Composite Return: Product of (1 + r) - 1
    annual_table = df.groupby('year').apply(lambda x: pd.Series({
        'Gross Return (%)': ((1 + x['gross_return']).prod() - 1) * 100,
        'Net Return (%)': ((1 + x['net_return']).prod() - 1) * 100,
        'Composite Assets (EMV)': x['emv'].iloc[-1],
        'External Cash Flows': x['ecf'].sum(),
        'Mgmt Fees': x['mgmt_fees'].sum()
    }), include_groups=False)
    
    # 3. Add 3-Year Annualized Standard Deviation (if 3 years of data exist)
    # This is rough as our mock data might be short
    window = 3 * 252
    if len(df) >= window:
        df['rolling_std'] = df['gross_return'].rolling(window=window).std() * (252**0.5) * 100
        annual_table['3yr Ex-Post StDev (%)'] = df.groupby('year')['rolling_std'].last()
    else:
        annual_table['3yr Ex-Post StDev (%)'] = "N/A (< 3Y)"

    return annual_table

def main():
    try:
        df_emv = pd.read_csv('daily_emv.csv')
        df_emv['date'] = pd.to_datetime(df_emv['date'])
        
        # Prepare series for QuantStats
        returns_series = df_emv.set_index('date')['return']
        
        # 1. Visual Report
        generate_visual_report(returns_series)
        
        # 2. GIPS Table
        gips_table = generate_gips_table(df_emv)
        print("\n--- GIPS-Compliant Annual Performance Table ---")
        print(gips_table)
        gips_table.to_csv('gips_annual_table.csv')
        
    except Exception as e:
        print(f"Error in performance reporting: {e}")

if __name__ == "__main__":
    main()
