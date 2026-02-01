import pandas as pd
import numpy as np

def generate_security_performance_report():
    try:
        # Load daily security returns
        df = pd.read_csv('daily_security_returns.csv')
        df['date'] = pd.to_datetime(df['date'])
        df['year'] = df['date'].dt.year
        
        print("\n" + "="*60)
        print(" SECURITY-LEVEL PERFORMANCE REPORT (GIPS TWR)")
        print("="*60)
        
        # Group by symbol and year
        def calc_annual_return(x):
            return ((1 + x['return']).prod() - 1) * 100

        summary = df.groupby(['symbol', 'year']).apply(lambda x: pd.Series({
            'Annual Return (%)': calc_annual_return(x),
            'Ending EMV': x['emv'].iloc[-1]
        }), include_groups=False).reset_index()
        
        # Pivot for better viewing
        pivot_table = summary.pivot(index='symbol', columns='year', values='Annual Return (%)')
        
        print("\n--- Annual Returns by Security (%) ---")
        print(pivot_table.to_string())
        
        summary.to_csv('security_annual_performance.csv', index=False)
        print(f"\nDetailed security performance saved to security_annual_performance.csv")
        
    except Exception as e:
        print(f"Error generating security report: {e}")

if __name__ == "__main__":
    generate_security_performance_report()
