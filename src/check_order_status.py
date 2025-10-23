import argparse
from client_wrapper import BinanceFuturesClient
from logger_setup import setup_logger

logger = setup_logger(__name__)

def check_order_status(symbol, order_id):
    client = BinanceFuturesClient()
    try:
        order = client.client.futures_get_order(symbol=symbol, orderId=order_id)
        logger.info(f"Queried order status: {order['status']}",
                    extra={"order_id": order_id, "symbol": symbol})
        
        # Print summary to console
        print("=== Order Status ===")
        print(f"Symbol: {order['symbol']}")
        print(f"Order ID: {order['orderId']}")
        print(f"Side: {order['side']}")
        print(f"Type: {order['type']}")
        print(f"Quantity: {order['origQty']}")
        print(f"Price: {order['price']}")
        print(f"Executed Qty: {order['executedQty']}")
        print(f"Status: {order['status']}")
        print("====================")
    except Exception as e:
        logger.error(f"Error fetching order status: {str(e)}",
                    extra={"order_id": order_id, "symbol": symbol})
        print(f"Error fetching order status: {str(e)}")

def main():
    parser = argparse.ArgumentParser(description='Check Binance Futures order status')
    parser.add_argument('symbol', type=str, help='Trading symbol (e.g. BTCUSDT)')
    parser.add_argument('order_id', type=int, help='Order ID to check')
    
    args = parser.parse_args()
    check_order_status(args.symbol.upper(), args.order_id)

if __name__ == "__main__":
    main()
