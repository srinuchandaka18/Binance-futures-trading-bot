import argparse
from binance.exceptions import BinanceAPIException
from client_wrapper import BinanceFuturesClient
from validators import OrderValidator
from logger_setup import setup_logger

logger = setup_logger(__name__)

def place_limit_order(symbol, side, quantity, price):
    try:
        client = BinanceFuturesClient()
        validator = OrderValidator(client)
        
        symbol = symbol.upper()
        side = validator.validate_side(side)
        quantity = validator.validate_quantity(symbol, quantity)
        price = validator.validate_price(symbol, price)
        
        logger.info(f"Placing limit {side} order for {quantity} {symbol} @ {price}",
                    extra={"symbol": symbol})
        
        order = client.client.futures_create_order(
            symbol=symbol,
            side=side,
            type='LIMIT',
            timeInForce='GTC',  # Good Till Cancel
            quantity=quantity,
            price=price
        )
        
        logger.info("Limit order placed successfully",
                    extra={"order_id": order['orderId'], "symbol": symbol})
        
        print("\n=== Limit Order Placed ===")
        print(f"Symbol: {order['symbol']}")
        print(f"Order ID: {order['orderId']}")
        print(f"Side: {order['side']}")
        print(f"Quantity: {order['origQty']}")
        print(f"Price: {order['price']}")
        print(f"Status: {order['status']}")
        print(f"Time in Force: {order['timeInForce']}")
        print("==========================\n")
    except BinanceAPIException as e:
        logger.error(f"Binance API error: {e.message} (Code: {e.code})")
        print(f"Error: {e.message}")
    except Exception as e:
        logger.error(f"Unexpected error: {str(e)}")
        print(f"Unexpected error: {str(e)}")

def main():
    parser = argparse.ArgumentParser(description='Place limit orders on Binance Futures Testnet')
    parser.add_argument('symbol', type=str, help='Trading symbol (e.g., BTCUSDT)')
    parser.add_argument('side', type=str, choices=['BUY', 'SELL'], help='Order side')
    parser.add_argument('quantity', type=float, help='Order quantity')
    parser.add_argument('price', type=float, help='Limit price')
    
    args = parser.parse_args()
    place_limit_order(args.symbol, args.side, args.quantity, args.price)

if __name__ == "__main__":
    main()
