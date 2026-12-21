// Copyright (c) 2026 Golden Greens Crop. All rights reserved.
"""Order execution module for Coinbase Advanced Trade API."""

from typing import Dict, List, Optional, Tuple
from datetime import datetime, timedelta
import uuid
from data.market_data import MarketDataFetcher


class PortfolioTrader:
    """Execute portfolio rebalancing trades."""

    def __init__(
        self,
        fetcher: MarketDataFetcher,
        logger,
        config: Dict
    ):
        """Initialize trader."""
        self.fetcher = fetcher
        self.logger = logger
        self.config = config
        self.orders_today: List[Dict] = []
        self.active_orders: Dict[str, Dict] = {}

    def calculate_deltas(
        self,
        current_allocation: Dict[str, float],
        target_allocation: Dict[str, float],
        portfolio_value: float,
        prices: Dict[str, float]
    ) -> Dict[str, float]:
        """Calculate position deltas in USD."""
        deltas = {}
        
        for asset in target_allocation:
            current_usd = portfolio_value * current_allocation.get(asset, 0)
            target_usd = portfolio_value * target_allocation[asset]
            deltas[asset] = target_usd - current_usd
        
        return deltas

    def validate_order(
        self,
        asset: str,
        size: float,
        price: float
    ) -> Tuple[bool, str]:
        """Validate order parameters."""
        if price <= 0:
            return False, "Invalid price"
        
        if size <= 0 and asset != 'USD':
            return False, "Invalid size"
        
        if asset not in ['ETH', 'SOL', 'MATIC', 'USD']:
            return False, "Unsupported asset"
        
        max_single_order = self.config.get('execution', {}).get('slice_threshold', 50000)
        if abs(size * price) > max_single_order * 2:
            return False, f"Order too large (>${max_single_order * 2})"
        
        return True, ""

    def place_limit_order(
        self,
        product_id: str,
        side: str,
        size: float,
        price: float
    ) -> Optional[str]:
        """Place limit order."""
        current_price = self.fetcher.get_current_price(product_id)
        
        if side == 'buy':
            limit_price = current_price * 0.99  # 1% below
        else:
            limit_price = current_price * 1.01  # 1% above
        
        # Create order
        order_id = str(uuid.uuid4())
        order = {
            'order_id': order_id,
            'product_id': product_id,
            'side': side,
            'size': size,
            'limit_price': limit_price,
            'placed_at': datetime.utcnow(),
            'status': 'pending',
            'filled_size': 0,
            'filled_price': 0
        }
        
        # Validate
        valid, msg = self.validate_order(product_id.split('-')[0], size, limit_price)
        if not valid:
            self.logger.log_error("ORDER_VALIDATION", f"{product_id}: {msg}")
            return None
        
        # Store order
        self.active_orders[order_id] = order
        self.orders_today.append(order)
        
        # Log
        self.logger.log_trade({
            'timestamp': datetime.utcnow().isoformat(),
            'type': 'ORDER_PLACED',
            'product': product_id,
            'side': side,
            'size': size,
            'price': limit_price,
            'fee': 0,
            'status': 'PENDING',
            'order_id': order_id
        })
        
        return order_id

    def slice_large_orders(
        self,
        product_id: str,
        side: str,
        total_usd: float,
        prices: Dict[str, float]
    ) -> List[Dict]:
        """Split large orders into smaller slices."""
        slice_threshold = self.config.get('execution', {}).get('slice_threshold', 50000)
        
        if abs(total_usd) <= slice_threshold:
            # Single order
            price = prices.get(product_id, 1.0)
            return [{
                'product_id': product_id,
                'side': side,
                'size': abs(total_usd) / price if price > 0 else 0,
                'usd_value': total_usd
            }]
        
        # Split into 5 slices
        slice_size = total_usd / 5
        slices = []
        
        for i in range(5):
            price = prices.get(product_id, 1.0)
            slices.append({
                'product_id': product_id,
                'side': side,
                'size': abs(slice_size) / price if price > 0 else 0,
                'usd_value': slice_size,
                'delay_seconds': i * 60  # 1 minute between slices
            })
        
        self.logger.log_info(f"Split {product_id} into 5 slices (${abs(total_usd):.2f})")
        return slices

    def execute_rebalance(
        self,
        deltas: Dict[str, float],
        prices: Dict[str, float]
    ) -> bool:
        """Execute rebalancing trades."""
        max_trades = self.config.get('execution', {}).get('max_trades_per_day', 2)
        
        # Check max trades per day
        if len(self.orders_today) >= max_trades:
            self.logger.log_info(f"Max {max_trades} trades per day reached")
            return False
        
        self.logger.log_info("Executing rebalance...")
        
        orders_placed = 0
        
        for asset, delta_usd in deltas.items():
            if asset == 'USD':
                continue
            
            if abs(delta_usd) < 1.0:  # Skip small orders
                continue
            
            product_id = f"{asset}-USD"
            side = 'buy' if delta_usd > 0 else 'sell'
            
            # Slice if needed
            slices = self.slice_large_orders(product_id, side, delta_usd, prices)
            
            for slice_order in slices:
                order_id = self.place_limit_order(
                    slice_order['product_id'],
                    slice_order['side'],
                    slice_order['size'],
                    prices.get(slice_order['product_id'], 0)
                )
                
                if order_id:
                    orders_placed += 1
                
                # Delay between slices
                if 'delay_seconds' in slice_order:
                    import time
                    time.sleep(slice_order['delay_seconds'])
        
        self.logger.log_info(f"Rebalance complete: {orders_placed} orders placed")
        return orders_placed > 0

    def monitor_orders(self) -> None:
        """Monitor open orders for fills and timeouts."""
        timeout_minutes = self.config.get('execution', {}).get('order_timeout_minutes', 10)
        now = datetime.utcnow()
        
        for order_id, order in list(self.active_orders.items()):
            age = (now - order['placed_at']).total_seconds() / 60
            
            # Check timeout
            if age > timeout_minutes and order['status'] == 'pending':
                order['status'] = 'cancelled'
                self.logger.log_info(f"Order {order_id} cancelled (timeout)")
                del self.active_orders[order_id]
            
            # Mark as filled if not pending (simplified)
            elif order['status'] != 'pending':
                self.logger.log_trade({
                    'timestamp': now.isoformat(),
                    'type': 'TRADE',
                    'product': order['product_id'],
                    'side': order['side'],
                    'size': order.get('filled_size', order['size']),
                    'price': order.get('filled_price', order['limit_price']),
                    'fee': order.get('size', 0) * order.get('filled_price', 0) * 0.001,
                    'status': 'FILLED',
                    'order_id': order_id
                })

    def handle_partial_fills(self) -> None:
        """Handle partially filled orders."""
        for order_id, order in self.active_orders.items():
            if order['status'] == 'partial':
                # Resubmit unfilled portion
                unfilled = order['size'] - order.get('filled_size', 0)
                if unfilled > 0:
                    self.place_limit_order(
                        order['product_id'],
                        order['side'],
                        unfilled,
                        order['limit_price']
                    )

    def get_execution_status(self) -> Dict:
        """Get current execution status."""
        return {
            'pending_orders': len([o for o in self.active_orders.values() if o['status'] == 'pending']),
            'trades_today': len(self.orders_today),
            'active_orders': len(self.active_orders)
        }
