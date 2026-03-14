def validate_symbol(symbol: str) -> str:
    """Validate trading symbol format."""
    symbol = symbol.strip().upper()
    if not symbol or not symbol.isalnum():
        raise ValueError("Invalid symbol format. Symbol must be alphanumeric (e.g., BTCUSDT).")
    return symbol

def validate_side(side: str) -> str:
    """Validate order side is either BUY or SELL."""
    side = side.strip().upper()
    valid_sides = ["BUY", "SELL"]
    if side not in valid_sides:
        raise ValueError(f"Invalid side: {side}. Must be one of {valid_sides}.")
    return side

def validate_order_type(order_type: str) -> str:
    """Validate order type is either MARKET or LIMIT."""
    order_type = order_type.strip().upper()
    # Adding STOP/STOP_MARKET to support bonus feature (Stop-limit / Stop-market)
    valid_types = ["MARKET", "LIMIT", "STOP_MARKET", "STOP"]
    if order_type not in valid_types:
        raise ValueError(f"Invalid order type: {order_type}. Recommended types: MARKET, LIMIT.")
    return order_type

def validate_quantity(quantity: str, is_float_allowed: bool = True) -> float:
    """Validate order quantity is a positive number."""
    try:
        qty_float = float(quantity)
        if qty_float <= 0:
            raise ValueError
        return qty_float
    except ValueError:
        raise ValueError("Quantity must be a positive number.")

def validate_price(price: str, order_type: str) -> float:
    """Validate price if the order type requires it (e.g. LIMIT orders)."""
    if order_type == "MARKET" and (price is None or price == "" or float(price) == 0):
        return 0.0 # Price is not required for MARKET orders

    if price is None or price == "":
        raise ValueError(f"Price is required for {order_type} orders.")
        
    try:
        price_float = float(price)
        if price_float <= 0:
            raise ValueError
        return price_float
    except ValueError:
        raise ValueError("Price must be a positive number.")
