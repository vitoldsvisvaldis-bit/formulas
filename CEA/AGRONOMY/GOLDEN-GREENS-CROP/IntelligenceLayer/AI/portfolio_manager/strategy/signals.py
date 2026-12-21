// Copyright (c) 2026 Golden Greens Crop. All rights reserved.
"""Signal calculation module for technical analysis."""

from typing import List, Dict, Tuple
import statistics


class SignalCalculator:
    """Calculate technical indicators and signals."""

    @staticmethod
    def calculate_momentum(prices: List[float]) -> float:
        """Calculate momentum ratio (current / past)."""
        if len(prices) < 2 or prices[0] == 0:
            return 1.0
        return prices[-1] / prices[0]

    @staticmethod
    def calculate_returns(prices: List[float]) -> List[float]:
        """Calculate period-over-period returns."""
        if len(prices) < 2:
            return [0.0]
        
        returns = []
        for i in range(1, len(prices)):
            if prices[i-1] != 0:
                ret = (prices[i] - prices[i-1]) / prices[i-1]
                returns.append(ret)
        return returns if returns else [0.0]

    @staticmethod
    def calculate_volatility(prices: List[float]) -> float:
        """Calculate rolling volatility (std dev of returns * 100)."""
        returns = SignalCalculator.calculate_returns(prices)
        
        if len(returns) < 2:
            return 0.0
        
        std_dev = statistics.stdev(returns)
        return std_dev * 100  # Convert to percentage

    @staticmethod
    def calculate_relative_strength(
        asset1_prices: List[float],
        asset2_prices: List[float]
    ) -> float:
        """Calculate relative strength: asset1 return - asset2 return."""
        if len(asset1_prices) < 2 or len(asset2_prices) < 2:
            return 0.0
        
        ret1 = (asset1_prices[-1] - asset1_prices[0]) / asset1_prices[0]
        ret2 = (asset2_prices[-1] - asset2_prices[0]) / asset2_prices[0]
        
        return (ret1 - ret2) * 100  # Convert to percentage

    @staticmethod
    def calculate_drawdown(portfolio_values: List[float]) -> float:
        """Calculate current drawdown from peak."""
        if not portfolio_values or len(portfolio_values) == 0:
            return 0.0
        
        peak = max(portfolio_values)
        current = portfolio_values[-1]
        
        if peak == 0:
            return 0.0
        
        drawdown = (current - peak) / peak
        return drawdown * 100  # Convert to percentage

    @staticmethod
    def interpret_momentum(momentum: float, thresholds: Dict[str, float]) -> int:
        """Interpret momentum signal."""
        positive_threshold = thresholds.get('momentum_positive', 1.05)
        negative_threshold = thresholds.get('momentum_negative', 0.98)
        
        if momentum > positive_threshold:
            return 1  # Bullish
        elif momentum < negative_threshold:
            return -1  # Bearish
        else:
            return 0  # Neutral

    @staticmethod
    def is_downtrend(prices: List[float], candles: int = 3) -> bool:
        """Check if last N candles are down."""
        if len(prices) < candles:
            return False
        
        for i in range(len(prices) - candles, len(prices)):
            if i == 0 or prices[i] >= prices[i-1]:
                return False
        return True
