from . import fetcher
from . import calculator
from . import performance
from . import security_performance
from . import visualizer
from . import show_valuation

def run_pipeline():
    print("=== STARTING INTEGRITI-GIPS PIPELINE ===\n")
    
    # 1. Fetch Prices
    print("STEP 1: Fetching Market Prices...")
    fetcher.main()
    print("✓ Market prices updated.\n")
    
    # 2. Calculate Daily Valuation & Returns
    print("STEP 2: Calculating Daily EMV & TWR...")
    calculator.calculate_daily_emv()
    print("✓ Valuation logic complete.\n")
    
    # 3. Generate Performance Reports
    print("STEP 3: Generating GIPS Performance Reports...")
    performance.main()
    security_performance.generate_security_performance_report()
    visualizer.generate_plots()
    print("✓ Performance reports and charts generated.\n")
    
    # 4. Show Latest Status
    print("STEP 4: Latest Portfolio Breakdown")
    show_valuation.show_valuation_breakdown()
    
    print("\n=== PIPELINE SUCCESSFUL ===")
    print("Final Report: gips_performance_report.html")
    print("Annual Table: gips_annual_table.csv")
    print("Disclosures: disclosures.md")

if __name__ == "__main__":
    run_pipeline()
