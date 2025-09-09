# Binance Futures Testnet Trading Bot

## Features

- Place **MARKET** and **LIMIT** orders on Binance **Futures Testnet (USDT-M)**
- Support **BUY** and **SELL**
- Input via **CLI** (`argparse`)
- Logging (safe: no secrets/signatures logged)
- Error handling
- **Dry-run mode** using `/order/test`
- Bonus: **TWAP order type** (splits quantity into slices)

---

## Setup

1. Clone repo or copy files.
2. Install dependencies:

   ```bash
   pip install -r requirements.txt
