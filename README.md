# Market Microstructure Simulator

An educational limit order book (LOB) simulator for exploring price-time priority, market orders, limit orders, spread, depth and execution.

## Features
- Single-instrument price-time-priority order book
- Limit orders with partial fills
- Market orders that sweep available liquidity
- Best bid/ask, mid-price and displayed depth
- Deterministic tests for matching and order cancellation

## Run
```bash
pip install -r requirements.txt
python -m unittest discover -s tests -v
python example.py
```

## Simplifications
This is a single-threaded, in-memory teaching simulator. It omits exchange-specific rules, hidden/iceberg liquidity, latency, queue-position uncertainty, fees, auctions, self-trade prevention and market impact beyond displayed depth. It is not a production matching engine.
