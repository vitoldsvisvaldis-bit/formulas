// Copyright (c) 2026 Golden Greens Crop. All rights reserved.
"""Dynamic allocation adjustment module."""

from typing import Dict, Tuple


class AllocationCalculator:
    """Calculate dynamic allocations with adjustments."""

    def __init__(self, thresholds: Dict[str, float]):
        """Initialize allocation calculator."""
        self.thresholds = thresholds

    def get_base_allocation(self, regime: str) -> Dict[str, float]:
        """Get base allocation for regime."""
        allocations = {
            'RISK_ON': {'ETH': 0.40, 'SOL': 0.35, 'MATIC': 0.15, 'USD': 0.10},
            'ROTATION': {'ETH': 0.55, 'SOL': 0.20, 'MATIC': 0.15, 'USD': 0.10},
            'RISK_OFF': {'ETH': 0.35, 'SOL': 0.10, 'MATIC': 0.05, 'USD': 0.50},
            'RECOVERY': {'ETH': 0.40, 'SOL': 0.15, 'MATIC': 0.10, 'USD': 0.35}
        }
        return allocations.get(regime, allocations['ROTATION'])

    def apply_momentum_tilt(
        self, 
        allocation: Dict[str, float],
        rs_sol_eth: float
    ) -> Dict[str, float]:
        """Apply momentum tilt based on relative strength."""
        alloc = allocation.copy()
        
        if rs_sol_eth > self.thresholds.get('relative_strength_threshold', 3.0):
            # SOL outperforming
            shift = 0.05
            alloc['SOL'] = min(alloc.get('SOL', 0) + shift, 0.45)
            alloc['ETH'] = max(alloc.get('ETH', 0) - shift, 0.30)
        elif rs_sol_eth < -self.thresholds.get('relative_strength_threshold', 3.0):
            # ETH outperforming
            shift = 0.05
            alloc['ETH'] = min(alloc.get('ETH', 0) + shift, 0.60)
            alloc['SOL'] = max(alloc.get('SOL', 0) - shift, 0.05)
        
        return self._normalize_allocation(alloc)

    def apply_volatility_hedge(
        self,
        allocation: Dict[str, float],
        volatility: float
    ) -> Dict[str, float]:
        """Apply volatility hedge."""
        alloc = allocation.copy()
        vol_high = self.thresholds.get('volatility_high', 3.5)
        vol_medium = self.thresholds.get('volatility_low', 2.0)
        
        if volatility > vol_high:
            # High volatility: move to USD
            shift = 0.15
            alloc['USD'] = min(alloc.get('USD', 0) + shift, 0.60)
            alloc['SOL'] = max(alloc.get('SOL', 0) - shift, 0.05)
            alloc['MATIC'] = max(alloc.get('MATIC', 0) - 0.05, 0.0)
        elif volatility > vol_medium:
            # Medium volatility: light hedge
            shift = 0.05
            alloc['USD'] = min(alloc.get('USD', 0) + shift, 0.60)
            alloc['SOL'] = max(alloc.get('SOL', 0) - shift, 0.05)
        
        return self._normalize_allocation(alloc)

    def apply_drawdown_control(
        self,
        allocation: Dict[str, float],
        drawdown: float
    ) -> Dict[str, float]:
        """Apply drawdown control adjustments."""
        alloc = allocation.copy()
        
        if drawdown < -20.0:
            # Emergency: immediate RISK_OFF
            return {'ETH': 0.35, 'SOL': 0.10, 'MATIC': 0.05, 'USD': 0.50}
        
        elif drawdown < -15.0:
            # Severe: reduce risk 30%
            risk_factor = 0.70
            alloc['USD'] = min(alloc.get('USD', 0) + 0.20, 0.60)
            alloc['SOL'] = max(alloc.get('SOL', 0) - 0.20, 0.05)
            alloc['MATIC'] = max(alloc.get('MATIC', 0) - 0.10, 0.0)
        
        elif drawdown < -10.0:
            # Moderate: reduce risk 15%
            risk_factor = 0.85
            alloc['USD'] = min(alloc.get('USD', 0) + 0.10, 0.60)
            alloc['SOL'] = max(alloc.get('SOL', 0) - 0.10, 0.05)
        
        return self._normalize_allocation(alloc)

    def get_final_allocation(
        self,
        regime: str,
        rs_sol_eth: float,
        volatility: float,
        drawdown: float
    ) -> Dict[str, float]:
        """Calculate final allocation with all adjustments."""
        # Start with base
        alloc = self.get_base_allocation(regime)
        
        # Apply adjustments in order
        alloc = self.apply_momentum_tilt(alloc, rs_sol_eth)
        alloc = self.apply_volatility_hedge(alloc, volatility)
        alloc = self.apply_drawdown_control(alloc, drawdown)
        
        # Normalize
        return self._normalize_allocation(alloc)

    def _normalize_allocation(self, alloc: Dict[str, float]) -> Dict[str, float]:
        """Normalize allocation to sum to 1.0 and respect limits."""
        # Apply limits
        alloc['ETH'] = max(0.30, min(0.60, alloc.get('ETH', 0)))
        alloc['SOL'] = max(0.05, min(0.45, alloc.get('SOL', 0)))
        alloc['MATIC'] = max(0.0, min(0.20, alloc.get('MATIC', 0)))
        alloc['USD'] = max(0.05, min(0.60, alloc.get('USD', 0)))
        
        # Check constraint: ETH + SOL >= 65%
        if (alloc['ETH'] + alloc['SOL']) < 0.65:
            shortfall = 0.65 - (alloc['ETH'] + alloc['SOL'])
            alloc['ETH'] += shortfall * 0.6
            alloc['SOL'] += shortfall * 0.4
        
        # Normalize to sum = 1.0
        total = sum(alloc.values())
        if total > 0:
            for asset in alloc:
                alloc[asset] = alloc[asset] / total
        
        return alloc

    def calculate_position_sizes(
        self,
        allocation: Dict[str, float],
        portfolio_value: float,
        prices: Dict[str, float]
    ) -> Dict[str, float]:
        """Calculate position sizes in asset units."""
        positions = {}
        
        # USD is already in dollars
        positions['USD'] = portfolio_value * allocation['USD']
        
        # Crypto assets
        for asset in ['ETH', 'SOL', 'MATIC']:
            product_id = f"{asset}-USD"
            usd_value = portfolio_value * allocation[asset]
            price = prices.get(product_id, 1.0)
            positions[asset] = usd_value / price if price > 0 else 0
        
        return positions

    def calculate_deltas(
        self,
        current_positions: Dict[str, float],
        target_positions: Dict[str, float]
    ) -> Dict[str, float]:
        """Calculate position changes needed."""
        deltas = {}
        
        for asset in target_positions:
            current = current_positions.get(asset, 0)
            target = target_positions[asset]
            deltas[asset] = target - current
        
        return deltas
