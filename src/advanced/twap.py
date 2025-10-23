"""
TWAP (Time-Weighted Average Price) implementation
"""
import argparse
import time
import math
from binance.exceptions import BinanceAPIException
from client_wrapper import BinanceFuturesClient
from validators import OrderValidator
from logger_setup import setup_logger
import config

logger = setup_logger(__name__)


def execute_twap_order(symbol, side, total_quantity, duration_seconds, num_orders=None):
    """
    Execute TWAP strategy by splitting order into time-based chunks
    
    Args:
        symbol: Trading pair
        side: Order side ('BUY' or 'SELL')
        total_quantity: Total quantity to trade
        duration_seconds: Time period to spread orders
        num_orders: Number of orders to split into (default: auto-calculate)
    
    Returns:
        List of executed order responses
    """
    try:
        client = BinanceFuturesClient()
        validator = OrderValidator(client)
        
        # Validate inputs
        symbol = symbol.upper()
        side = validator.validate_side(side)
        validator.validate_symbol(symbol)
        
        # Validate duration
        if duration_seconds < config.TWAP_MIN_DURATION:
            raise ValueError(
                f"Duration must be at least {config.TWAP_MIN_DURATION} seconds (5 minutes)"
            )
        if duration_seconds > config.TWAP_MAX_DURATION:
            raise ValueError(
                f"Duration cannot exceed {config.TWAP_MAX_DURATION} seconds (24 hours)"
            )
        
        # Calculate order chunks
        if num_orders is None:
            # Auto-calculate: one order every 60 seconds
            num_orders = max(3, min(50, duration_seconds // 60))
        
        interval = duration_seconds / num_orders
        quantity_per_order = total_quantity / num_orders
        
        # Validate each order quantity
        quantity_per_order = validator.validate_quantity(symbol, quantity_per_order)
        
        logger.info(
            f"Starting TWAP: {total_quantity} {symbol} over {duration_seconds}s "
            f"in {num_orders} orders",
            extra={"symbol": symbol}
        )
        
        print(f"\n=== TWAP Execution Started ===")
        print(f"Symbol: {symbol}")
        print(f"Side: {side}")
        print(f"Total Quantity: {total_quantity}")
        print(f"Duration: {duration_seconds} seconds")
        print(f"Number of Orders: {num_orders}")
        print(f"Quantity per Order: {quantity_per_order}")
        print(f"Interval: {interval:.2f} seconds")
        print("==============================\n")
        
        executed_orders = []
        
        for i in range(num_orders):
            try:
                # Place market order
                order = client.client.futures_create_order(
                    symbol=symbol,
                    side=side,
                    type='MARKET',
                    quantity=quantity_per_order
                )
                
                executed_orders.append(order)
                
                avg_price = float(order.get('avgPrice', 0))
                logger.info(
                    f"TWAP order {i+1}/{num_orders} executed @ {avg_price}",
                    extra={"symbol": symbol, "order_id": order['orderId']}
                )
                
                print(f"Order {i+1}/{num_orders} executed:")
                print(f"  Order ID: {order['orderId']}")
                print(f"  Quantity: {order['origQty']}")
                print(f"  Avg Price: {avg_price}")
                print()
                
                # Wait for next interval (except for last order)
                if i < num_orders - 1:
                    time.sleep(interval)
                    
            except BinanceAPIException as e:
                logger.error(
                    f"TWAP order {i+1}/{num_orders} failed: {e.message}",
                    extra={"symbol": symbol}
                )
                print(f"Error on order {i+1}: {e.message}")
                # Continue with remaining orders
        
        # Calculate TWAP price
        total_executed_qty = sum(float(o.get('executedQty', 0)) for o in executed_orders)
        weighted_price_sum = sum(
            float(o.get('avgPrice', 0)) * float(o.get('executedQty', 0))
            for o in executed_orders
        )
        twap_price = weighted_price_sum / total_executed_qty if total_executed_qty > 0 else 0
        
        print(f"\n=== TWAP Execution Complete ===")
        print(f"Orders Executed: {len(executed_orders)}/{num_orders}")
        print(f"Total Executed Quantity: {total_executed_qty}")
        print(f"TWAP Price: {twap_price:.8f}")
        print("================================\n")
        
        logger.info(
            f"TWAP completed: {len(executed_orders)} orders, TWAP price: {twap_price}",
            extra={"symbol": symbol}
        )
        
        return executed_orders
        
    except Exception as e:
        logger.error(f"TWAP execution error: {str(e)}",
                    extra={"symbol": symbol})
        print(f"\nError: {str(e)}")
        raise


def main():
    parser = argparse.ArgumentParser(
        description='Execute TWAP orders on Binance Futures'
    )
    parser.add_argument('symbol', type=str, help='Trading symbol')
    parser.add_argument('side', type=str, choices=['BUY', 'SELL'])
    parser.add_argument('quantity', type=float, help='Total quantity')
    parser.add_argument('duration', type=int, 
                       help='Duration in seconds (min: 300, max: 86400)')
    parser.add_argument('--num-orders', type=int, default=None,
                       help='Number of orders to split into (default: auto)')
    
    args = parser.parse_args()
    
    try:
        execute_twap_order(
            args.symbol, args.side, args.quantity,
            args.duration, args.num_orders
        )
    except Exception:
        exit(1)


if __name__ == "__main__":
    main()
