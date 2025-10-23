"""
OCO (One-Cancels-Other) order implementation
Note: OCO orders are not directly supported in Futures API.
This implementation simulates OCO behavior by managing two conditional orders.
"""
import argparse
from binance.exceptions import BinanceAPIException
from client_wrapper import BinanceFuturesClient
from validators import OrderValidator
from logger_setup import setup_logger

logger = setup_logger(__name__)


def place_oco_order(symbol, side, quantity, take_profit_price, stop_loss_price):
    """
    Simulate OCO order using take-profit and stop-loss orders
    
    Args:
        symbol: Trading pair
        side: Position side ('LONG' or 'SHORT')
        quantity: Order quantity
        take_profit_price: Take profit trigger price
        stop_loss_price: Stop loss trigger price
    
    Returns:
        Dictionary with both order responses
    """
    try:
        client = BinanceFuturesClient()
        validator = OrderValidator(client)
        
        # Validate inputs
        symbol = symbol.upper()
        validator.validate_symbol(symbol)
        quantity = validator.validate_quantity(symbol, quantity)
        take_profit_price = validator.validate_price(symbol, take_profit_price)
        stop_loss_price = validator.validate_price(symbol, stop_loss_price)
        
        # Determine order sides based on position
        if side.upper() == 'LONG':
            tp_side = 'SELL'
            sl_side = 'SELL'
        else:
            tp_side = 'BUY'
            sl_side = 'BUY'
        
        logger.info(
            f"Placing OCO orders for {side} position: {quantity} {symbol} "
            f"TP@{take_profit_price} SL@{stop_loss_price}",
            extra={"symbol": symbol}
        )
        
        # Place take profit order
        tp_order = client.client.futures_create_order(
            symbol=symbol,
            side=tp_side,
            type='TAKE_PROFIT_MARKET',
            stopPrice=take_profit_price,
            closePosition=True
        )
        
        logger.info(f"Take profit order placed: {tp_order['orderId']}",
                   extra={"symbol": symbol, "order_id": tp_order['orderId']})
        
        # Place stop loss order
        sl_order = client.client.futures_create_order(
            symbol=symbol,
            side=sl_side,
            type='STOP_MARKET',
            stopPrice=stop_loss_price,
            closePosition=True
        )
        
        logger.info(f"Stop loss order placed: {sl_order['orderId']}",
                   extra={"symbol": symbol, "order_id": sl_order['orderId']})
        
        print("\n=== OCO Orders Placed ===")
        print(f"Symbol: {symbol}")
        print(f"Position Side: {side}")
        print(f"\nTake Profit Order:")
        print(f"  Order ID: {tp_order['orderId']}")
        print(f"  Trigger Price: {tp_order['stopPrice']}")
        print(f"\nStop Loss Order:")
        print(f"  Order ID: {sl_order['orderId']}")
        print(f"  Trigger Price: {sl_order['stopPrice']}")
        print("=========================\n")
        
        return {
            'take_profit': tp_order,
            'stop_loss': sl_order
        }
        
    except Exception as e:
        logger.error(f"OCO order error: {str(e)}",
                    extra={"symbol": symbol})
        print(f"\nError: {str(e)}")
        raise


def main():
    parser = argparse.ArgumentParser(
        description='Place OCO orders on Binance Futures'
    )
    parser.add_argument('symbol', type=str, help='Trading symbol')
    parser.add_argument('side', type=str, choices=['LONG', 'SHORT'])
    parser.add_argument('quantity', type=float, help='Order quantity')
    parser.add_argument('take_profit', type=float, help='Take profit price')
    parser.add_argument('stop_loss', type=float, help='Stop loss price')
    
    args = parser.parse_args()
    
    try:
        place_oco_order(
            args.symbol, args.side, args.quantity,
            args.take_profit, args.stop_loss
        )
    except Exception:
        exit(1)


if __name__ == "__main__":
    main()
