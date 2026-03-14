import os
import sys
import argparse
from dotenv import load_dotenv
from tabulate import tabulate

from bot.client import BinanceFutureClient
import bot.orders as orders
from bot.validators import validate_symbol, validate_side, validate_order_type, validate_quantity, validate_price
from bot.logging_config import logger

def print_banner():
    print("=========================================")
    print("   Binance Futures Testnet Trading Bot   ")
    print("=========================================")

def get_credentials():
    """Loads API credentials from environment variables."""
    load_dotenv()
    api_key = os.getenv("BINANCE_API_KEY")
    api_secret = os.getenv("BINANCE_API_SECRET")
    
    if not api_key or not api_secret or "your_testnet" in api_key:
        print("ERROR: Binance Testnet API credentials not found or not configured.")
        print("Please configure BINANCE_API_KEY and BINANCE_API_SECRET in your .env file.")
        logger.error("API credentials missing in .env.")
        sys.exit(1)
        
    return api_key, api_secret

def format_order_response(response: dict):
    """Outputs the API response in an easy-to-read tabular format."""
    if not isinstance(response, dict) or "orderId" not in response:
        print("\nUnexpected Response:")
        print(response)
        return

    data = [
        ["Order ID", response.get("orderId")],
        ["Symbol", response.get("symbol")],
        ["Side", response.get("side")],
        ["Type", response.get("type")],
        ["Status", response.get("status")],
        ["Req Qty", response.get("origQty")],
        ["Executed Qty", response.get("executedQty")],
        ["Avg Exec Price", response.get("avgPrice")]
    ]
    print("\n--- Order Summary ---")
    print(tabulate(data, headers=["Field", "Value"], tablefmt="grid"))
    print("\nOrder placed successfully!")

def interactive_mode():
    """Runs the CLI in an interactive wizard format if no arguments are provided."""
    print_banner()
    print("Starting Interactive Mode. Type 'exit' at any prompt to quit.\n")
    
    try:
        while True:
            symbol_input = input("Enter Symbol (e.g. BTCUSDT): ").strip()
            if symbol_input.lower() == 'exit': break
            try:
                symbol = validate_symbol(symbol_input)
            except ValueError as e:
                print(f"Error: {e}"); continue

            side_input = input("Enter Side (BUY/SELL): ").strip()
            if side_input.lower() == 'exit': break
            try:
                side = validate_side(side_input)
            except ValueError as e:
                print(f"Error: {e}"); continue
                
            type_input = input("Enter Order Type (MARKET/LIMIT/STOP_MARKET): ").strip()
            if type_input.lower() == 'exit': break
            try:
                order_type = validate_order_type(type_input)
            except ValueError as e:
                print(f"Error: {e}"); continue

            qty_input = input("Enter Quantity: ").strip()
            if qty_input.lower() == 'exit': break
            try:
                quantity = validate_quantity(qty_input)
            except ValueError as e:
                print(f"Error: {e}"); continue

            price = None
            if order_type in ["LIMIT", "STOP_MARKET"]:
                price_input = input("Enter Price (or Stop Price): ").strip()
                if price_input.lower() == 'exit': break
                try:
                    price = validate_price(price_input, order_type)
                except ValueError as e:
                    print(f"Error: {e}"); continue
            
            print(f"\nSummary: Place {side} {order_type} for {quantity} {symbol} @ {price if price else 'MARKET PRICE'}")
            confirm = input("Confirm order? (y/n): ").strip().lower()
            if confirm == 'y':
                execute_order(symbol, side, order_type, quantity, price)
            else:
                print("Order cancelled.\n")
                
    except KeyboardInterrupt:
        print("\nExiting interactive mode.")
        sys.exit(0)

def execute_order(symbol, side, order_type, quantity, price):
    """Initializes the client and executes the API call."""
    api_key, api_secret = get_credentials()
    client = BinanceFutureClient(api_key, api_secret, testnet=True)

    try:
        if order_type == "MARKET":
            res = orders.place_market_order(client, symbol, side, quantity)
        elif order_type == "LIMIT":
            res = orders.place_limit_order(client, symbol, side, quantity, price)
        elif order_type == "STOP_MARKET":
            res = orders.place_stop_market_order(client, symbol, side, quantity, price)
        else:
            print("Unsupported order type.")
            return
            
        format_order_response(res)
    except Exception as e:
        print(f"\n[ERROR] Order placement failed: {e}")

def main():
    parser = argparse.ArgumentParser(description="Binance Futures Testnet Trading Bot")
    parser.add_argument("--symbol", type=str, help="Trading symbol (e.g., BTCUSDT)")
    parser.add_argument("--side", type=str, help="Order side: BUY or SELL")
    parser.add_argument("--type", type=str, help="Order type: MARKET, LIMIT, STOP_MARKET", dest="order_type")
    parser.add_argument("--qty", type=str, help="Order quantity")
    parser.add_argument("--price", type=str, help="Order price (for LIMIT or STOP_MARKET)", default=None)
    
    args = parser.parse_args()
    
    # If no arguments are provided, start interactive mode
    if len(sys.argv) == 1:
        interactive_mode()
    else:
        # Validate CLI arguments
        try:
            if not args.symbol: raise ValueError("Missing --symbol")
            if not args.side: raise ValueError("Missing --side")
            if not args.order_type: raise ValueError("Missing --type")
            if not args.qty: raise ValueError("Missing --qty")

            symbol = validate_symbol(args.symbol)
            side = validate_side(args.side)
            order_type = validate_order_type(args.order_type)
            quantity = validate_quantity(args.qty)
            
            price = None
            if order_type in ["LIMIT", "STOP_MARKET"]:
                price = validate_price(args.price, order_type)
                
            print_banner()
            execute_order(symbol, side, order_type, quantity, price)
            
        except ValueError as e:
            print(f"Validation Error: {e}")
            sys.exit(1)

if __name__ == "__main__":
    main()
