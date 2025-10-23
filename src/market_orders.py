"""
Market order implementation for Binance Futures
"""
import argparse
from binance.exceptions import BinanceAPIException
from client_wrapper import BinanceFuturesClient
from validators import OrderValidator
from logger_setup import setup_logger

logger = setup_logger(__name__)


def place_market_order(symbol, side, quantity):
    """
    Place a market order on Binance Futures
    
    Args:
        symbol: Trading pair (e.g., 'BTCUSDT')
        side: Order side ('BUY' or 'SELL')
        quantity: Order quantity
    
    Returns:
        Order response dictionary
    """
    try:
        # Initialize client and validator
        client = BinanceFuturesClient()
        validator = OrderValidator(client)
        
        # Validate inputs
        symbol = symbol.upper()
        side = validator.validate_side(side)
        validator.validate_symbol(symbol)
        quantity = validator.validate_quantity(symbol, quantity)
        
        logger.info(f"Placing market {side} order for {quantity} {symbol}",
                   extra={"symbol": symbol, "api_endpoint": "futures_create_order"})
        
        # Place order
        order = client.client.futures_create_order(
            symbol=symbol,
            side=side,
            type='MARKET',
            quantity=quantity
        )
        
        logger.info(f"Market order executed successfully",
                   extra={"symbol": symbol, 
                         "order_id": order['orderId'],
                         "api_endpoint": "futures_create_order"})
        
        # Display order details
        print("\n=== Market Order Executed ===")
        print(f"Symbol: {order['symbol']}")
        print(f"Order ID: {order['orderId']}")
        print(f"Side: {order['side']}")
        print(f"Quantity: {order['origQty']}")
        print(f"Status: {order['status']}")
        print(f"Executed Qty: {order.get('executedQty', 'N/A')}")
        print(f"Avg Price: {order.get('avgPrice', 'N/A')}")
        print("============================\n")
        
        return order
        
    except BinanceAPIException as e:
        logger.error(f"Binance API error: {e.message} (Code: {e.code})",
                    extra={"symbol": symbol})
        print(f"\nError: {e.message}")
        raise
    except ValueError as e:
        logger.error(f"Validation error: {str(e)}",
                    extra={"symbol": symbol})
        print(f"\nValidation Error: {str(e)}")
        raise
    except Exception as e:
        logger.error(f"Unexpected error: {str(e)}",
                    extra={"symbol": symbol})
        print(f"\nUnexpected Error: {str(e)}")
        raise


def main():
    """CLI interface for market orders"""
    parser = argparse.ArgumentParser(
        description='Place market orders on Binance Futures Testnet'
    )
    parser.add_argument('symbol', type=str, 
                       help='Trading symbol (e.g., BTCUSDT)')
    parser.add_argument('side', type=str, choices=['BUY', 'SELL'],
                       help='Order side: BUY or SELL')
    parser.add_argument('quantity', type=float,
                       help='Order quantity')
    
    args = parser.parse_args()
    
    try:
        place_market_order(args.symbol, args.side, args.quantity)
    except Exception:
        exit(1)


if __name__ == "__main__":
    main()
