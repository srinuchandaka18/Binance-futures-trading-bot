##Binance Futures Trading Bot

A Python-based command-line trading bot for Binance USDT-M Futures Testnet.
Supports market and limit orders with input validation, structured logging, and advanced order types (stop-limit, OCO, TWAP).

##Features

Place Market Orders (BUY/SELL)
Place Limit Orders (BUY/SELL)
Input validation for symbol, quantity, price precision, and minimum order sizes
Structured JSON logging of API requests, responses, and errors
Command-line interface for interactive order placement
Advanced order types planned or implemented: Stop-Limit, OCO, TWAP
Tested on Binance Futures Testnet with virtual funds

###Prerequisites

Python 3.8+
Binance Futures Testnet Account (https://testnet.binancefuture.com)
API Key and Secret from Binance Futures Testnet
Installed dependencies (see requirements.txt)

##Installation
Clone the repository:

bash
git clone [repo_url]
cd [repo_folder]
Install required Python packages:

bash
pip install -r requirements.txt
Configure API keys in src/config.py:

python
API_KEY = "testnet_api_key"
API_SECRET = "testnet_api_secret"

###Usage
Place Market Order
python src/market_orders.py BTCUSDT BUY 0.001

##Place Limit Order
python src/limit_orders.py BTCUSDT SELL 0.002 40000

##Check Order Status
python src/check_order_status.py BTCUSDT 6751496779

Logging
All actions are logged in bot.log as structured JSON entries including timestamps, API endpoints, orders, and error traces for audit and debugging.