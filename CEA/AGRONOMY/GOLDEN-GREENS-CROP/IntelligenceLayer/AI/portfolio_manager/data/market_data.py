// Copyright (c) 2026 Golden Greens Crop. All rights reserved.
"""Market data fetcher for Coinbase Advanced Trade API."""

import requests
from typing import Dict, List, Tuple
from datetime import datetime, timedelta
import json
import os
import hmac
import hashlib
from urllib.parse import urlencode


class MarketDataFetcher:
    """Fetch and cache market data from Coinbase Advanced Trade API."""

    def __init__(self, api_key: str, secret: str, passphrase: str, sandbox: bool = False):
        """Initialize market data fetcher."""
        self.api_key = api_key
        self.secret = secret
        self.passphrase = passphrase
        self.sandbox = sandbox
        
        self.base_url = (
            "https://api-sandbox.exchange.coinbase.com" 
            if sandbox 
            else "https://api.exchange.coinbase.com"
        )
        
        self.products = ["ETH-USD", "SOL-USD", "MATIC-USD"]
        self.cache_file = "market_data_cache.json"
        self.cache = self._load_cache()

    def _generate_signature(self, timestamp: str, method: str, request_path: str, body: str = "") -> Tuple[str, str]:
        """Generate request signature for Coinbase API."""
        message = timestamp + method + request_path + body
        message_bytes = message.encode('utf-8')
        hmac_key = self.secret.encode('utf-8')
        signature = hmac.new(hmac_key, message_bytes, hashlib.sha256).digest()
        signature_b64 = __import__('base64').b64encode(signature).decode('utf-8')
        return signature_b64, timestamp

    def _request(self, method: str, endpoint: str, params: Dict = None) -> Dict:
        """Make authenticated request to Coinbase API."""
        url = f"{self.base_url}{endpoint}"
        timestamp = str(datetime.utcnow().timestamp())
        
        body = ""
        if params and method == "POST":
            body = json.dumps(params)
        
        signature, ts = self._generate_signature(timestamp, method, endpoint, body)
        
        headers = {
            "CB-ACCESS-KEY": self.api_key,
            "CB-ACCESS-SIGN": signature,
            "CB-ACCESS-TIMESTAMP": ts,
            "CB-ACCESS-PASSPHRASE": self.passphrase,
            "Content-Type": "application/json"
        }
        
        try:
            if method == "GET":
                resp = requests.get(url, headers=headers, params=params, timeout=10)
            elif method == "POST":
                resp = requests.post(url, headers=headers, data=body, timeout=10)
            else:
                raise ValueError(f"Unsupported method: {method}")
            
            resp.raise_for_status()
            return resp.json()
        except requests.exceptions.RequestException as e:
            raise Exception(f"API request failed: {str(e)}")

    def get_ohlcv(self, product_id: str, days: int = 30) -> List[Tuple]:
        """Fetch OHLCV data (1h candles)."""
        end_time = datetime.utcnow()
        start_time = end_time - timedelta(days=days)
        
        endpoint = f"/api/v1/products/{product_id}/candles"
        params = {
            "start": start_time.isoformat() + "Z",
            "end": end_time.isoformat() + "Z",
            "granularity": 3600  # 1 hour
        }
        
        try:
            data = self._request("GET", endpoint, params)
            # Coinbase returns [time, low, high, open, close, volume]
            ohlcv = [
                {
                    'time': row[0],
                    'low': float(row[1]),
                    'high': float(row[2]),
                    'open': float(row[3]),
                    'close': float(row[4]),
                    'volume': float(row[5])
                }
                for row in data
            ]
            
            # Cache the data
            self.cache[f"ohlcv_{product_id}"] = {
                'data': ohlcv,
                'timestamp': datetime.utcnow().isoformat()
            }
            self._save_cache()
            
            return ohlcv
        except Exception as e:
            # Fall back to cached data
            if f"ohlcv_{product_id}" in self.cache:
                return self.cache[f"ohlcv_{product_id}"]['data']
            raise

    def get_current_price(self, product_id: str) -> float:
        """Get current spot price."""
        endpoint = f"/api/v1/products/{product_id}/ticker"
        
        try:
            data = self._request("GET", endpoint)
            price = float(data.get('price', 0))
            
            self.cache[f"price_{product_id}"] = {
                'value': price,
                'timestamp': datetime.utcnow().isoformat()
            }
            self._save_cache()
            
            return price
        except Exception as e:
            # Fall back to cached price
            if f"price_{product_id}" in self.cache:
                return self.cache[f"price_{product_id}"]['value']
            raise

    def get_current_prices(self) -> Dict[str, float]:
        """Get all product prices."""
        prices = {}
        for product_id in self.products:
            prices[product_id] = self.get_current_price(product_id)
        return prices

    def get_account_balance(self) -> Dict[str, float]:
        """Get account balances."""
        endpoint = "/api/v1/accounts"
        
        try:
            data = self._request("GET", endpoint)
            
            balances = {}
            for account in data:
                currency = account.get('currency', '')
                if currency in ['ETH', 'SOL', 'MATIC', 'USD', 'USDC']:
                    balances[currency] = float(account.get('available', 0))
            
            # Handle USDC as USD
            if 'USDC' in balances and 'USD' not in balances:
                balances['USD'] = balances['USDC']
            
            self.cache['balances'] = {
                'data': balances,
                'timestamp': datetime.utcnow().isoformat()
            }
            self._save_cache()
            
            return balances
        except Exception as e:
            # Fall back to cached balances
            if 'balances' in self.cache:
                return self.cache['balances']['data']
            raise

    def get_account_value(self) -> float:
        """Calculate total account value in USD."""
        balances = self.get_account_balance()
        prices = self.get_current_prices()
        
        total_value = balances.get('USD', 0)
        total_value += balances.get('ETH', 0) * prices.get('ETH-USD', 0)
        total_value += balances.get('SOL', 0) * prices.get('SOL-USD', 0)
        total_value += balances.get('MATIC', 0) * prices.get('MATIC-USD', 0)
        
        return total_value

    def _load_cache(self) -> Dict:
        """Load cache from file."""
        if os.path.exists(self.cache_file):
            try:
                with open(self.cache_file, 'r') as f:
                    return json.load(f)
            except:
                return {}
        return {}

    def _save_cache(self) -> None:
        """Save cache to file."""
        with open(self.cache_file, 'w') as f:
            json.dump(self.cache, f, indent=2)

    def is_cache_fresh(self, key: str, max_age_minutes: int = 60) -> bool:
        """Check if cached data is fresh."""
        if key not in self.cache:
            return False
        
        cached_time = datetime.fromisoformat(self.cache[key].get('timestamp', ''))
        age_minutes = (datetime.utcnow() - cached_time).total_seconds() / 60
        return age_minutes < max_age_minutes
