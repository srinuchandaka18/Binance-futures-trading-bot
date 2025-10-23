import math
from logger_setup import setup_logger

logger = setup_logger(__name__)

class OrderValidator:
    def __init__(self, client):
        self.client = client
    
    def _round_to_step(self, value, step):
        """
        Round value to nearest step size precision.
        Example: step=0.001 means 3 decimals, value=0.0025 becomes 0.003 or 0.002
        """
        precision = int(round(-math.log(step, 10), 0))
        rounded = round(value, precision)
        return rounded
    
    def validate_symbol(self, symbol):
        try:
            info = self.client.get_exchange_info(symbol)
            if not info:
                raise ValueError(f"Symbol {symbol} not found")
            if info['status'] != 'TRADING':
                raise ValueError(f"Symbol {symbol} not currently trading")
            logger.info(f"Symbol {symbol} validated successfully")
            return info
        except Exception as e:
            logger.error(f"Symbol validation error: {str(e)}")
            raise
    
    def validate_quantity(self, symbol, quantity):
        symbol_info = self.validate_symbol(symbol)
        
        lot_size_filter = next((f for f in symbol_info['filters'] if f['filterType']=='LOT_SIZE'), None)
        if not lot_size_filter:
            raise ValueError("LOT_SIZE filter missing for symbol")
        
        min_qty = float(lot_size_filter['minQty'])
        max_qty = float(lot_size_filter['maxQty'])
        step_size = float(lot_size_filter['stepSize'])
        
        rounded_qty = self._round_to_step(quantity, step_size)
        
        if rounded_qty < min_qty:
            raise ValueError(f"Quantity {rounded_qty} below minimum {min_qty}")
        if rounded_qty > max_qty:
            raise ValueError(f"Quantity {rounded_qty} above maximum {max_qty}")
        
        if rounded_qty != quantity:
            logger.warning(f"Quantity adjusted from {quantity} to {rounded_qty} per step size")
        
        logger.info(f"Quantity {rounded_qty} validated for {symbol}")
        return rounded_qty
    
    def validate_price(self, symbol, price):
        symbol_info = self.validate_symbol(symbol)
        
        price_filter = next((f for f in symbol_info['filters'] if f['filterType']=='PRICE_FILTER'), None)
        if not price_filter:
            raise ValueError("PRICE_FILTER missing for symbol")
        
        min_price = float(price_filter['minPrice'])
        max_price = float(price_filter['maxPrice'])
        tick_size = float(price_filter['tickSize'])
        
        rounded_price = self._round_to_step(price, tick_size)
        
        if rounded_price < min_price:
            raise ValueError(f"Price {rounded_price} below minimum {min_price}")
        if rounded_price > max_price:
            raise ValueError(f"Price {rounded_price} above maximum {max_price}")
        
        if rounded_price != price:
            logger.warning(f"Price adjusted from {price} to {rounded_price} per tick size")
        
        logger.info(f"Price {rounded_price} validated for {symbol}")
        return rounded_price
    
    def validate_side(self, side):
        side = side.upper()
        if side not in ['BUY', 'SELL']:
            raise ValueError(f"Invalid side: {side}. Must be BUY or SELL")
        return side
