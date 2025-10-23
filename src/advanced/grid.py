"""
Grid trading implementation for Binance Futures
"""
import argparse
from binance.exceptions import BinanceAPIException
from client_wrapper import BinanceFuturesClient
from validators import OrderValidator
from logger_setup import setup_logger
import config

logger = setup_logger(__name__)


def setup_grid_strategy(symbol, lower_price, upper_price, num_grids, 
                        total_investment, grid_type='arithmetic'):
    """
    Setup grid trading strategy
    
    Args:
        symbol: Trading pair
        lower_price: Lower bound of price range
        upper_price: Upper bound of price range
        num_grids: Number of grid levels
        total_investment: Total capital to allocate
        grid_type: 'arithmetic' or 'geometric'
    
    Returns:
        Dictionary with grid setup details
    """
    try:
        client = BinanceFuturesClient()
        validator = OrderValidator(client)
        
        # Validate inputs
        symbol = symbol.upper()
        validator.validate_symbol(symbol)
        
        if num_grids < config.GRID_MIN_GRIDS:
            raise ValueError(f"Minimum {config.GRID_MIN_GRIDS} grids required")
        if num_grids > config.GRID_MAX_GRIDS:
            raise ValueError(f"Maximum {config.GRID_MAX_GRIDS} grids allowed")
        
        if lower_price >= upper_price:
            raise ValueError("Lower price must be less than upper price")
        
        # Get current price
        current_price = client.get_symbol_price(symbol)
        
        if current_price < lower_price or current_price > upper_price:
            logger.warning(
                f"Current price {current_price} outside grid range "
                f"[{lower_price}, {upper_price}]"
            )
        
        # Calculate grid levels
        grid_levels = []
        
        if grid_type == 'arithmetic':
            # Equal price differences
            step = (upper_price - lower_price) / (num_grids - 1)
            for i in range(num_grids):
                price = lower_price + (i * step)
                grid_levels.append(validator.validate_price(symbol, price))
        else:  # geometric
            # Equal percentage differences
            ratio = (upper_price / lower_price) ** (1 / (num_grids - 1))
            for i in range(num_grids):
                price = lower_price * (ratio ** i)
                grid_levels.append(validator.validate_price(symbol, price))
        
        # Calculate quantity per grid
        quantity_per_grid = total_investment / (num_grids * current_price)
        quantity_per_grid = validator.validate_quantity(symbol, quantity_per_grid)
        
        logger.info(
            f"Setting up {grid_type} grid for {symbol}: "
            f"{num_grids} levels, range [{lower_price}, {upper_price}]",
            extra={"symbol": symbol}
        )
        
        print(f"\n=== Grid Strategy Setup ===")
        print(f"Symbol: {symbol}")
        print(f"Grid Type: {grid_type}")
        print(f"Number of Grids: {num_grids}")
        print(f"Price Range: [{lower_price}, {upper_price}]")
        print(f"Current Price: {current_price}")
        print(f"Quantity per Grid: {quantity_per_grid}")
        print(f"\nGrid Levels:")
        
        placed_orders = []
        
        # Place limit orders at each grid level
        for i, price in enumerate(grid_levels):
            # Place buy orders below current price
            if price < current_price:
                try:
                    order = client.client.futures_create_order(
                        symbol=symbol,
                        side='BUY',
                        type='LIMIT',
                        timeInForce='GTC',
                        quantity=quantity_per_grid,
                        price=price
                    )
                    placed_orders.append(order)
                    print(f"  Level {i+1}: BUY @ {price} - Order ID: {order['orderId']}")
                    logger.info(f"Grid buy order placed @ {price}",
                              extra={"symbol": symbol, "order_id": order['orderId']})
                except Exception as e:
                    print(f"  Level {i+1}: BUY @ {price} - Failed: {str(e)}")
            
            # Place sell orders above current price
            elif price > current_price:
                try:
                    order = client.client.futures_create_order(
                        symbol=symbol,
                        side='SELL',
                        type='LIMIT',
                        timeInForce='GTC',
                        quantity=quantity_per_grid,
                        price=price
                    )
                    placed_orders.append(order)
                    print(f"  Level {i+1}: SELL @ {price} - Order ID: {order['orderId']}")
                    logger.info(f"Grid sell order placed @ {price}",
                              extra={"symbol": symbol, "order_id": order['orderId']})
                except Exception as e:
                    print(f"  Level {i+1}: SELL @ {price} - Failed: {str(e)}")
        
        print(f"\nTotal Orders Placed: {len(placed_orders)}")
        print("===========================\n")
        
        return {
            'symbol': symbol,
            'grid_type': grid_type,
            'num_grids': num_grids,
            'grid_levels': grid_levels,
            'quantity_per_grid': quantity_per_grid,
            'placed_orders': placed_orders
        }
        
    except Exception as e:
        logger.error(f"Grid setup error: {str(e)}",
                    extra={"symbol": symbol})
        print(f"\nError: {str(e)}")
        raise


def main():
    parser = argparse.ArgumentParser(
        description='Setup grid trading strategy on Binance Futures'
    )
    parser.add_argument('symbol', type=str, help='Trading symbol')
    parser.add_argument('lower_price', type=float, help='Lower price bound')
    parser.add_argument('upper_price', type=float, help='Upper price bound')
    parser.add_argument('num_grids', type=int, help='Number of grid levels')
    parser.add_argument('investment', type=float, help='Total investment (USDT)')
    parser.add_argument('--type', type=str, choices=['arithmetic', 'geometric'],
                       default='arithmetic', help='Grid type')
    
    args = parser.parse_args()
    
    try:
        setup_grid_strategy(
            args.symbol, args.lower_price, args.upper_price,
            args.num_grids, args.investment, args.type
        )
    except Exception:
        exit(1)


if __name__ == "__main__":
    main()
