import time
from typing import Dict, Any, Optional

from bot.client import BinanceFutureClient
from bot.logging_config import logger

def place_market_order(client: BinanceFutureClient, symbol: str, side: str, quantity: float, retries: int = 3) -> Dict[str, Any]:
    """Places a MARKET order with retry logic."""
    return _place_order_with_retry(
        client=client,
        symbol=symbol,
        side=side,
        order_type="MARKET",
        quantity=quantity
    )

def place_limit_order(client: BinanceFutureClient, symbol: str, side: str, quantity: float, price: float, retries: int = 3) -> Dict[str, Any]:
    """Places a LIMIT order with retry logic."""
    return _place_order_with_retry(
        client=client,
        symbol=symbol,
        side=side,
        order_type="LIMIT",
        quantity=quantity,
        price=price
    )

def place_stop_market_order(client: BinanceFutureClient, symbol: str, side: str, quantity: float, stop_price: float, retries: int = 3) -> Dict[str, Any]:
    """Places a STOP_MARKET order. (Bonus Feature)"""
    return _place_order_with_retry(
        client=client,
        symbol=symbol,
        side=side,
        order_type="STOP_MARKET",
        quantity=quantity,
        price=stop_price # Handled as stopPrice in client
    )

def _place_order_with_retry(client: BinanceFutureClient, symbol: str, side: str, order_type: str, quantity: float, price: Optional[float] = None, retries: int = 3) -> Dict[str, Any]:
    """Internal helper to place an order and implement resilient retries on network failures."""
    attempt = 1
    while attempt <= retries:
        try:
            logger.info(f"Attempt {attempt}/{retries} to place {order_type} order...")
            response = client.create_order(
                symbol=symbol,
                side=side,
                order_type=order_type,
                quantity=quantity,
                price=price
            )
            order_id = response.get('orderId')
            logger.info(f"Order successfully placed. Order ID: {order_id}")
            return response
            
        except Exception as e:
            error_str = str(e)
            logger.error(f"Failed to place order (attempt {attempt}): {error_str}")
            
            # Non-retriable Binance API errors
            non_retriable_clues = ["Invalid API-key", "API-key format invalid", "Signature for this request is not valid", "Margin is insufficient"]
            if any(clue.lower() in error_str.lower() for clue in non_retriable_clues):
                logger.error("Non-retriable API Error encountered, halting retries.")
                raise e
                
            if attempt == retries:
                logger.error("Max retries reached. Order failed.")
                raise e
                
            # Backoff before retrying
            time.sleep(2) 
            attempt += 1

    raise Exception("Unknown error placing order.")
