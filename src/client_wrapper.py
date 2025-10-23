"""
Binance Futures client wrapper with error handling
"""
from binance.client import Client
from binance.exceptions import BinanceAPIException, BinanceRequestException
from logger_setup import setup_logger
import config

logger = setup_logger(__name__)


class BinanceFuturesClient:
    """Wrapper for Binance Futures client with enhanced error handling"""
    
    def __init__(self, api_key=None, api_secret=None):
        """Initialize Binance Futures client"""
        self.api_key = api_key or config.API_KEY
        self.api_secret = api_secret or config.API_SECRET
        
        try:
            self.client = Client(
                self.api_key,
                self.api_secret,
                testnet=config.TESTNET
            )
            logger.info("Binance Futures client initialized successfully",
                       extra={"api_endpoint": "client_init"})
        except Exception as e:
            logger.error(f"Failed to initialize client: {str(e)}")
            raise
    
    def get_exchange_info(self, symbol=None):
        """Get exchange information for symbol validation"""
        try:
            info = self.client.futures_exchange_info()
            logger.info("Retrieved exchange info", 
                       extra={"api_endpoint": "futures_exchange_info"})
            
            if symbol:
                for s in info['symbols']:
                    if s['symbol'] == symbol:
                        return s
                return None
            return info
        except BinanceAPIException as e:
            logger.error(f"API error getting exchange info: {e.message}",
                        extra={"api_endpoint": "futures_exchange_info"})
            raise
        except Exception as e:
            logger.error(f"Error getting exchange info: {str(e)}")
            raise
    
    def get_symbol_price(self, symbol):
        """Get current price for a symbol"""
        try:
            ticker = self.client.futures_symbol_ticker(symbol=symbol)
            price = float(ticker['price'])
            logger.info(f"Retrieved price for {symbol}: {price}",
                       extra={"symbol": symbol, 
                             "api_endpoint": "futures_symbol_ticker"})
            return price
        except BinanceAPIException as e:
            logger.error(f"API error getting price: {e.message}",
                        extra={"symbol": symbol})
            raise
        except Exception as e:
            logger.error(f"Error getting price: {str(e)}",
                        extra={"symbol": symbol})
            raise
