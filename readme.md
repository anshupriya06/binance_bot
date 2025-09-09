# 🚀 Crypto Trading Bot (Binance Futures Testnet)

This project is a simplified **crypto trading bot** built in **Python** for the Binance **USDT-M Futures Testnet**.  
It allows placing **Market, Limit, and TWAP orders** with logging, error handling, and a command-line interface (CLI).

---

## 📂 Features

- ✅ Place **Market** and **Limit** orders (BUY/SELL)  
- ✅ Support for **TWAP (Time-Weighted Average Price)** orders (Bonus)  
- ✅ Secure API key handling via `.env` file  
- ✅ Detailed **logging** of requests, responses, and errors (`binance_bot.log`)  
- ✅ Flexible CLI input for reusability  

---

## ⚙️ Installation

1. Clone the repository:

   ```bash
   git clone https://github.com/anshupriya06/binance_bot
   cd binance_bot

Create a virtual environment (optional but recommended):

python -m venv venv
source venv/bin/activate   # Linux/Mac
venv\Scripts\activate      # Windows


Install dependencies:

pip install -r requirements.txt

---

## 🔑 Setup

- Register a Binance Futures Testnet account:
   👉 [Binance Futures Testnet](https://testnet.binancefuture.com)

- Generate your API Key & Secret from the testnet dashboard.

- Create a .env file in the project root and add your keys:

- API_KEY=your_testnet_api_key_here
- API_SECRET=your_testnet_secret_here


-⚠️ Important: Never share your API keys or commit .env to GitHub.

---

## ▶️ Usage

Run the bot with the following command:

```bash
python binance_bot.py --symbol BTCUSDT --side BUY --type MARKET --quantity 0.001
```
---

## Arguments

--symbol → Trading pair (e.g., BTCUSDT, ETHUSDT)

--side → Order side (BUY or SELL)

--type → Order type (MARKET, LIMIT, TWAP)

--quantity → Amount to trade

--price → (Required for LIMIT orders)

--slices & --interval → (For TWAP orders)

---

## Examples

- Market Buy:

   - python binance_bot.py --symbol BTCUSDT --side BUY --type MARKET --quantity 0.001


- Limit Sell:

   - python binance_bot.py --symbol BTCUSDT --side SELL --type LIMIT --quantity 0.001 --price 30000


- TWAP Buy:

   - python binance_bot.py --symbol BTCUSDT --side BUY --type TWAP --quantity 0.01 
   --slices 5 --interval 10
 
---

## 📊 Logs

- All requests, responses, and errors are logged in:

- binance_bot.log


- Example:

- INFO    | Placing order: BTCUSDT BUY MARKET qty=0.001
- INFO    | Response: {"symbol":"BTCUSDT","orderId":12345,"status":"FILLED"}

---
 
## 📌 Notes

- This bot is for educational and testing purposes only.

- It works only on the Binance Testnet (not mainnet).

- Do not use real funds.

---

\n## 👤 Author
**Anshu Priya**  

📧 [anshupriyadnr06@gmail.com](mailto:anshupriyadnr06@gmail.com)  
🔗 [LinkedIn](https://www.linkedin.com/in/anshu-priya06/)  
