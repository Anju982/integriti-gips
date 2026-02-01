from enum import Enum
from datetime import date
from decimal import Decimal
from pydantic import BaseModel, Field, field_validator

class TransactionType(str, Enum):
    BUY = "Buy"
    SELL = "Sell"
    DIVIDEND = "Dividend"
    EX_DIVIDEND = "Ex_Dividend"
    SCRIP = "Scrip"
    TRANSFER_IN = "Transfer_In"
    TRANSFER_OUT = "Transfer_Out"
    MANAGEMENT_FEE = "Management_Fee"

class Transaction(BaseModel):
    date: date
    symbol: str
    type: TransactionType
    quantity: Decimal = Field(..., description="Number of shares. Positive for Buy/Transfer_In, can be negative for Sell/Transfer_Out depending on convention, but typically quantity is absolute and type dictates direction. Let's use absolute quantity here.")
    price: Decimal = Field(..., description="Price per share", ge=0)
    fees: Decimal = Field(default=Decimal("0.0"), description="Total transaction fees", ge=0)
    payment_date: date | None = Field(default=None, description="Payment date for dividends/accruals")

    @field_validator('quantity')
    @classmethod
    def quantity_must_be_positive(cls, v: Decimal) -> Decimal:
        if v < 0:
            raise ValueError('Quantity must be non-negative')
        return v
