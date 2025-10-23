from binance import Client
import config

def test_api_connection():
    try:
        client = Client(config.API_KEY, config.API_SECRET, testnet=True)
        account_info = client.futures_account()
        print("API connection successful!")
        print("Account information:")
        print(account_info)
    except Exception as e:
        print(f"API connection failed: {e}")

if __name__ == "__main__":
    test_api_connection()
