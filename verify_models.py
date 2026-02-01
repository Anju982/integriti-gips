import csv
from models import Transaction
from typing import List

def verify_models():
    try:
        transactions: List[Transaction] = []
        with open('mock_portfolio.csv', mode='r') as csvfile:
            reader = csv.DictReader(csvfile)
            print("Loaded rows from CSV.")
            
            for row in reader:
                # Convert types explicitly if needed, or rely on Pydantic's coercion
                # Pydantic handles string to float/decimal/date conversion well
                txn = Transaction(**row)
                transactions.append(txn)
                print(f"Validated transaction: {txn}")
            
        print(f"All {len(transactions)} transactions validated successfully!")
        
    except Exception as e:
        print(f"Verification failed: {e}")

if __name__ == "__main__":
    verify_models()
