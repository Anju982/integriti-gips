# Integriti-GIPS

A Python library for GIPS-compliant equity return performance calculations and reporting.

## Features

- **Accrual Accounting**: Dividend recognition on ex-dates.
- **Fair Value Valuation**: $V_t = (P_t \times Q_t) + A_t$.
- **TWR Calculation**: Daily Time-Weighted Returns with geometric linking.
- **Gross & Net Returns**: Precise tracking of transaction costs and management fees.
- **Security-Level Perf**: Individual stock performance tracking.
- **Visualization**: Built-in charts using Matplotlib.

## Installation

```bash
pip install integriti-gips
```

## Quick Start

1. Create a `mock_portfolio.csv` in your directory.
2. Run the pipeline:

```bash
integriti-gips
```

## GIPS Compliance

This library is designed to follow Global Investment Performance Standards (GIPS) principles for equity return calculations.
