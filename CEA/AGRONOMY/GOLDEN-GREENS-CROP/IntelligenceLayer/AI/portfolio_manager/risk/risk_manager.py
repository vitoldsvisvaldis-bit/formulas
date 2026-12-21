// Copyright (c) 2026 Golden Greens Crop. All rights reserved.
"""Risk management module."""

from typing import Dict, Tuple
import time


class RiskManager:
    """Manage portfolio risk and limits."""

    def __init__(self, config: Dict, logger):
        """Initialize risk manager."""
        self.config = config
        self.logger = logger
        self.position_limits = self._get_position_limits()
        self.api_retry_count = 0
        self.max_retries = 5

    def _get_position_limits(self) -> Dict[str, Tuple[float, float]]:
        """Get position limits (min, max)."""
        return {
            'ETH': (0.30, 0.60),
            'SOL': (0.05, 0.45),
            'MATIC': (0.0, 0.20),
            'USD': (0.05, 0.60)
        }

    def check_position_limits(
        self,
        allocation: Dict[str, float]
    ) -> Tuple[bool, str]:
        """Check if allocation respects limits."""
        for asset, (min_limit, max_limit) in self.position_limits.items():
            value = allocation.get(asset, 0)
            
            if value < min_limit:
                return False, f"{asset} below minimum ({value:.1%} < {min_limit:.1%})"
            if value > max_limit:
                return False, f"{asset} above maximum ({value:.1%} > {max_limit:.1%})"
        
        # Check constraint: ETH + SOL >= 65%
        if (allocation.get('ETH', 0) + allocation.get('SOL', 0)) < 0.65:
            return False, f"ETH+SOL < 65% ({allocation.get('ETH', 0) + allocation.get('SOL', 0):.1%})"
        
        return True, ""

    def check_max_drawdown(
        self,
        drawdown: float
    ) -> Tuple[bool, str]:
        """Check maximum drawdown limit."""
        max_dd = self.config.get('thresholds', {}).get('max_drawdown', -25.0)
        
        if drawdown < max_dd:
            return False, f"Max drawdown exceeded ({drawdown:.2f}% < {max_dd:.2f}%)"
        
        return True, ""

    def validate_order_size(
        self,
        asset: str,
        size: float,
        price: float,
        portfolio_value: float
    ) -> Tuple[bool, str]:
        """Validate order size against position limits."""
        if asset == 'USD':
            if size > portfolio_value * 0.60:
                return False, "USD order exceeds max limit"
            return True, ""
        
        order_value = size * price
        pct_of_portfolio = order_value / portfolio_value if portfolio_value > 0 else 0
        
        if pct_of_portfolio > 0.20:
            return False, f"Order is {pct_of_portfolio:.1%} of portfolio (max 20%)"
        
        return True, ""

    def handle_api_error(
        self,
        error: Exception,
        operation: str = "API_CALL"
    ) -> Tuple[bool, int]:
        """Handle API error with exponential backoff."""
        if self.api_retry_count >= self.max_retries:
            self.logger.log_error("API_MAX_RETRIES", f"Max retries exceeded: {str(error)}")
            return False, 0
        
        self.api_retry_count += 1
        wait_time = 2 ** self.api_retry_count  # 2, 4, 8, 16, 32
        
        self.logger.log_error(
            "API_ERROR",
            f"{operation}: {str(error)}",
            retry_count=self.api_retry_count
        )
        
        self.logger.log_info(f"Retrying in {wait_time} seconds...")
        time.sleep(wait_time)
        
        return True, self.api_retry_count

    def reset_api_retry_count(self) -> None:
        """Reset API retry counter on success."""
        self.api_retry_count = 0

    def get_risk_status(self) -> Dict:
        """Get current risk status."""
        return {
            'position_limits_ok': True,  # Will be set by caller
            'max_dd_ok': True,  # Will be set by caller
            'api_retry_count': self.api_retry_count,
            'max_retries': self.max_retries
        }

    def should_emergency_stop(
        self,
        drawdown: float,
        allocation: Dict[str, float]
    ) -> bool:
        """Check if emergency stop should be triggered."""
        # Emergency if DD < -25% or other critical conditions
        critical_dd = self.config.get('thresholds', {}).get('max_drawdown', -25.0)
        return drawdown < critical_dd

    def calculate_risk_adjusted_allocation(
        self,
        base_allocation: Dict[str, float],
        risk_factor: float
    ) -> Dict[str, float]:
        """Adjust allocation based on risk factor (0-1)."""
        adjusted = {}
        
        for asset, weight in base_allocation.items():
            if asset == 'USD':
                # Increase USD as risk decreases
                adjusted[asset] = weight + (1 - risk_factor) * 0.20
            else:
                # Decrease other assets
                adjusted[asset] = weight * risk_factor
        
        # Normalize
        total = sum(adjusted.values())
        if total > 0:
            adjusted = {k: v / total for k, v in adjusted.items()}
        
        return adjusted
