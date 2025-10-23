"""
Stop-Limit order implementation for Binance Futures
"""
import argparse
from binance.exceptions import BinanceAPIException
from client_wrapper import BinanceFuturesClient
from validators import OrderValidator
from logger_setup import setup_logger

logger = setup_logger(__name__)


def place_stop_limit_order(symbol, side, quantity, stop_price, limit_price):
    """
    Place a stop-limit order on Binance Futures
    
    Args:
        symbol: Trading pair
        side: Order side ('BUY' or 'SELL')
        quantity: Order quantity
        stop_price: Trigger price
        limit_price: Limit price after trigger
    
    Returns:
        Order response dictionary
    """
    try:
        client = BinanceFuturesClient()
        validator = OrderValidator(client)
        
        # Validate inputs
        symbol = symbol.upper()
        side = validator.validate_side(side)
        validator.validate_symbol(symbol)
        quantity = validator.validate_quantity(symbol, quantity)
        stop_price = validator.validate_price(symbol, stop_price)
        limit_price = validator.validate_price(symbol, limit_price)
        
        # Validate price relationship
        current_price = client.get_symbol_price(symbol)
        
        if side == 'BUY':
            if stop_price <= current_price:
                raise ValueError(
                    f"For BUY stop-limit, stop price ({stop_price}) must be "
                    f"above current price ({current_price})"
                )
        else:  # SELL
            if stop_price >= current_price:
                raise ValueError(
                    f"For SELL stop-limit, stop price ({stop_price}) must be "
                    f"below current price ({current_price})"
                )
        
        logger.info(
            f"Placing stop-limit {side} order: {quantity} {symbol} "
            f"stop@{stop_price} limit@{limit_price}",
            extra={"symbol": symbol, "api_endpoint": "futures_create_order"}
        )
        
        # Place order
        order = client.client.futures_create_order(
            symbol=symbol,
            side=side,
            type='STOP',
            timeInForce='GTC',
            quantity=quantity,
            price=limit_price,
            stopPrice=stop_price
        )
        
        logger.info(f"Stop-limit order placed successfully",
                   extra={"symbol": symbol, "order_id": order['orderId']})
        
        print("\n=== Stop-Limit Order Placed ===")
        print(f"Symbol: {order['symbol']}")
        print(f"Order ID: {order['orderId']}")
        print(f"Side: {order['side']}")
        print(f"Quantity: {order['origQty']}")
        print(f"Stop Price: {order['stopPrice']}")
        print(f"Limit Price: {order['price']}")
        print(f"Status: {order['status']}")
        print("================================\n")
        
        return order
        
    except Exception as e:
        logger.error(f"Stop-limit order error: {str(e)}",
                    extra={"symbol": symbol})
        print(f"\nError: {str(e)}")
        raise


def main():
    parser = argparse.ArgumentParser(
        description='Place stop-limit orders on Binance Futures'
    )
    parser.add_argument('symbol', type=str, help='Trading symbol')
    parser.add_argument('side', type=str, choices=['BUY', 'SELL'])
    parser.add_argument('quantity', type=float, help='Order quantity')
    parser.add_argument('stop_price', type=float, help='Stop trigger price')
    parser.add_argument('limit_price', type=float, help='Limit price')
    
    args = parser.parse_args()
    
    try:
        place_stop_limit_order(
            args.symbol, args.side, args.quantity,
            args.stop_price, args.limit_price
        )
    except Exception:
        exit(1)


if __name__ == "__main__":
    main()
