import time
import hmac
import hashlib
import requests
from urllib.parse import urlencode
from typing import Dict, Any, Optional

from bot.logging_config import logger

class BinanceFutureClient:
    """A wrapper client for Binance Futures Testnet API."""

    def __init__(self, api_key: str, api_secret: str, testnet: bool = True):
        self.api_key = api_key
        self.api_secret = api_secret
        if testnet:
            self.base_url = "https://testnet.binancefuture.com"
        else:
            self.base_url = "https://fapi.binance.com"
        
        self.session = requests.Session()
        self.session.headers.update({
            "X-MBX-APIKEY": self.api_key,
            "Content-Type": "application/x-www-form-urlencoded"
        })
        logger.info(f"Initialized BinanceFutureClient targeting {self.base_url}")

    def _generate_signature(self, query_string: str) -> str:
        """Generates HMAC SHA256 signature for the request."""
        return hmac.new(
            self.api_secret.encode('utf-8'),
            query_string.encode('utf-8'),
            hashlib.sha256
        ).hexdigest()

    def _sync_time(self) -> int:
        """Returns the current local timestamp in milliseconds."""
        return int(time.time() * 1000)

    def _request(self, method: str, endpoint: str, params: Optional[Dict[str, Any]] = None, signed: bool = False) -> Dict[str, Any]:
        """Internal method to send HTTP requests to Binance REST API."""
        url = f"{self.base_url}{endpoint}"
        if params is None:
            params = {}

        if signed:
            params['timestamp'] = self._sync_time()
            # Binance requires that parameters are sorted by key, but standard urlencode preserves insertion order
            # which is usually fine if we don't strictly need alphabetical sort for Binance, as long as string
            # used to generate signature exactly matches query params sent.
            query_string = urlencode(params)
            signature = self._generate_signature(query_string)
            params['signature'] = signature

        # Mask sensitive params in logs but include what's necessary
        log_params = {k: v for k, v in params.items() if k not in ['signature', 'timestamp']}
        logger.debug(f"{method} {url} with params: {log_params}")

        try:
            if method == "GET":
                response = self.session.get(url, params=params)
            elif method == "POST":
                response = self.session.post(url, data=params)
            elif method == "DELETE":
                response = self.session.delete(url, params=params)
            else:
                raise ValueError(f"Unsupported HTTP method: {method}")
            
            response.raise_for_status()
            data = response.json()
            logger.debug(f"Response: {data}")
            return data

        except requests.exceptions.HTTPError as e:
            # Try to get Binance specific error
            error_msg = str(e)
            try:
                error_data = response.json()
                error_msg = f"Binance Error {error_data.get('code')}: {error_data.get('msg')}"
            except Exception:
                pass
            logger.error(f"HTTPError hitting {endpoint}: {error_msg}")
            raise Exception(error_msg)
        except requests.exceptions.RequestException as e:
            logger.error(f"Network error accessing {endpoint}: {e}")
            raise Exception(f"Network error: {e}")

    def get_account_info(self) -> Dict[str, Any]:
        """Fetch account information to verify credentials and balances."""
        return self._request("GET", "/fapi/v2/account", signed=True)
        
    def ping(self) -> Dict[str, Any]:
        """Test connectivity to the server."""
        return self._request("GET", "/fapi/v1/ping", signed=False)

    def create_order(self, symbol: str, side: str, order_type: str, quantity: float, price: Optional[float] = None) -> Dict[str, Any]:
        """Place an order on the exchange."""
        params = {
            "symbol": symbol,
            "side": side,
            "type": order_type,
            "quantity": quantity,
        }
        
        if order_type == "LIMIT":
            params["timeInForce"] = "GTC" # Good Till Cancel represents a standard limit order
            params["price"] = price
        elif order_type in ["STOP_MARKET", "STOP"]:
            params["stopPrice"] = price 
            params["type"] = "STOP_MARKET"
            
        logger.info(f"Submitting {order_type} {side} order for {quantity} {symbol}")
        return self._request("POST", "/fapi/v1/order", params=params, signed=True)
