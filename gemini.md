# Integriti-GIPS Project Rules

- **Objective:** Calculate Daily GIPS-compliant TWR for Equity.
- **Data Flow:** 1. Load Transactions (JSON/CSV). 2. Enrich with yfinance (Prices & Corporate Actions). 3. Calculate Daily EMV (Ending Market Value). 4. Compute Daily Returns (Handling Cash Flows).
- **Libraries:** Pandas, yfinance, QuantStats.
- **Coding Style:** Modular, Type-hinted (Pydantic models).
