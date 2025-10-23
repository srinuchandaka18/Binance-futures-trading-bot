"""
Configuration file for Binance Futures Trading Bot
"""

# Binance Testnet Configuration
TESTNET_BASE_URL = "https://testnet.binancefuture.com"
TESTNET = True

# API Configuration (Replace with your actual keys from testnet)
API_KEY = "bwsxN69khTQNcDlxWZmeNZBVkQo4OIziDh47yAcugWWOwYw9E6XAKy3zV34vBaZZ"
API_SECRET = "dGHRnrgM0lwXliS7LPjouuBNn04TWVgXUuZzg1OWq0vOYNexqTmc1BhTXWlmDGQE"

# Logging Configuration
LOG_FILE = "bot.log"
LOG_FORMAT = "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
LOG_LEVEL = "INFO"

# Order Configuration
DEFAULT_RECV_WINDOW = 5000  # milliseconds
MIN_NOTIONAL = 10  # Minimum order value in USDT

# TWAP Configuration
TWAP_MIN_DURATION = 300  # 5 minutes
TWAP_MAX_DURATION = 86400  # 24 hours
TWAP_MIN_NOTIONAL = 10000  # 10,000 USDT equivalent

# Grid Configuration
GRID_MIN_GRIDS = 3
GRID_MAX_GRIDS = 50
