// Copyright (c) 2026 Golden Greens Crop. All rights reserved.
"""Market regime detection module."""

from typing import Dict, List, Tuple
from .signals import SignalCalculator


class RegimeDetector:
    """Detect market regime based on signals."""

    REGIMES = {
        'RISK_ON': 'RISK_ON',
        'ROTATION': 'ROTATION',
        'RISK_OFF': 'RISK_OFF',
        'RECOVERY': 'RECOVERY'
    }

    def __init__(self, thresholds: Dict[str, float]):
        """Initialize regime detector."""
        self.thresholds = thresholds
        self.previous_regime = 'ROTATION'
        self.regime_triggers: List[str] = []

    def detect_regime(
        self,
        eth_prices: List[float],
        sol_prices: List[float],
        matic_prices: List[float],
        portfolio_values: List[float],
        current_regime: str = 'ROTATION'
    ) -> Tuple[str, List[str]]:
        """Detect current market regime."""
        self.regime_triggers = []
        
        # Calculate signals
        eth_mom_7d = SignalCalculator.calculate_momentum(eth_prices[-168:])  # 7 days * 24 hours
        sol_mom_7d = SignalCalculator.calculate_momentum(sol_prices[-168:])
        matic_mom_7d = SignalCalculator.calculate_momentum(matic_prices[-168:])
        
        eth_mom_30d = SignalCalculator.calculate_momentum(eth_prices[-720:])  # 30 days * 24 hours
        sol_mom_30d = SignalCalculator.calculate_momentum(sol_prices[-720:])
        
        volatility = SignalCalculator.calculate_volatility(eth_prices[-168:])
        drawdown = SignalCalculator.calculate_drawdown(portfolio_values)
        
        # Relative strength
        rs_sol_eth = SignalCalculator.calculate_relative_strength(sol_prices[-168:], eth_prices[-168:])
        rs_eth_market = SignalCalculator.calculate_relative_strength(
            eth_prices[-168:],
            [(sol_prices[i] + matic_prices[i]) / 2 for i in range(len(sol_prices[-168:]))]
        )
        
        downtrend_3 = SignalCalculator.is_downtrend(eth_prices, 3)
        
        vol_low = volatility < self.thresholds.get('volatility_low', 2.0)
        vol_medium = (
            volatility >= self.thresholds.get('volatility_low', 2.0) and
            volatility <= self.thresholds.get('volatility_high', 3.5)
        )
        vol_high = volatility > self.thresholds.get('volatility_high', 3.5)
        
        # RISK_OFF: Any one condition triggers it
        if (eth_mom_7d < self.thresholds.get('momentum_negative', 0.98) or
            vol_high or
            drawdown < self.thresholds.get('dd_control_threshold', -15.0) or
            downtrend_3):
            
            self.regime_triggers = []
            if eth_mom_7d < self.thresholds.get('momentum_negative', 0.98):
                self.regime_triggers.append(f"ETH MOM < 0.98 ({eth_mom_7d:.3f})")
            if vol_high:
                self.regime_triggers.append(f"VOL HIGH ({volatility:.2f}%)")
            if drawdown < self.thresholds.get('dd_control_threshold', -15.0):
                self.regime_triggers.append(f"DD < -15% ({drawdown:.2f}%)")
            if downtrend_3:
                self.regime_triggers.append("3 candles downtrend")
            
            return self.REGIMES['RISK_OFF'], self.regime_triggers
        
        # RISK_ON: All conditions met
        eth_mom_pos = eth_mom_7d > self.thresholds.get('momentum_positive', 1.05)
        sol_mom_pos = sol_mom_7d > self.thresholds.get('momentum_positive', 1.05)
        sol_outperform = rs_sol_eth > self.thresholds.get('relative_strength_threshold', 3.0)
        recovering = drawdown > -5.0
        
        if eth_mom_pos and sol_mom_pos and sol_outperform and vol_low and recovering:
            self.regime_triggers = [
                f"ETH MOM > 1.05 ({eth_mom_7d:.3f})",
                f"SOL MOM > 1.05 ({sol_mom_7d:.3f})",
                f"SOL RS > 3% ({rs_sol_eth:.2f}%)",
                f"VOL LOW ({volatility:.2f}%)",
                f"DD > -5% ({drawdown:.2f}%)"
            ]
            return self.REGIMES['RISK_ON'], self.regime_triggers
        
        # ROTATION: ETH leading
        eth_mom_pos_rot = eth_mom_7d > self.thresholds.get('momentum_positive', 1.05) - 0.03
        sol_weaker = sol_mom_7d <= eth_mom_7d
        eth_outperform = rs_eth_market > self.thresholds.get('relative_strength_threshold', 3.0)
        
        if eth_mom_pos_rot and sol_weaker and eth_outperform and vol_medium:
            self.regime_triggers = [
                f"ETH MOM > 1.02 ({eth_mom_7d:.3f})",
                f"SOL MOM < ETH ({sol_mom_7d:.3f})",
                f"ETH RS > 3% ({rs_eth_market:.2f}%)",
                f"VOL MEDIUM ({volatility:.2f}%)"
            ]
            return self.REGIMES['ROTATION'], self.regime_triggers
        
        # Default to current regime
        self.regime_triggers = ["No regime change"]
        return current_regime, self.regime_triggers

    def get_target_allocation(self, regime: str) -> Dict[str, float]:
        """Get target allocation for regime."""
        allocations = {
            'RISK_ON': {
                'ETH': 0.40,
                'SOL': 0.35,
                'MATIC': 0.15,
                'USD': 0.10
            },
            'ROTATION': {
                'ETH': 0.55,
                'SOL': 0.20,
                'MATIC': 0.15,
                'USD': 0.10
            },
            'RISK_OFF': {
                'ETH': 0.35,
                'SOL': 0.10,
                'MATIC': 0.05,
                'USD': 0.50
            },
            'RECOVERY': {
                'ETH': 0.40,
                'SOL': 0.15,
                'MATIC': 0.10,
                'USD': 0.35
            }
        }
        return allocations.get(regime, allocations['ROTATION'])

    def is_regime_change(self, prev_regime: str, curr_regime: str) -> bool:
        """Check if regime changed."""
        return prev_regime != curr_regime
