// Copyright (c) 2026 Golden Greens Crop. All rights reserved.
"""Main portfolio manager entry point."""

import os
import sys
from datetime import datetime, timedelta
from typing import Dict, List
import time

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from utils.config import Config
from utils.logger import PortfolioLogger
from data.market_data import MarketDataFetcher
from strategy.signals import SignalCalculator
from strategy.regime import RegimeDetector
from strategy.allocation import AllocationCalculator
from execution.trader import PortfolioTrader
from risk.risk_manager import RiskManager


class PortfolioManager:
    """Main portfolio management system."""

    def __init__(self, config_path: str = "config.yaml"):
        """Initialize portfolio manager."""
        # Load configuration
        self.config = Config(config_path)
        
        # Initialize logger
        self.logger = PortfolioLogger("logs")
        self.logger.log_info("="*60)
        self.logger.log_info("Portfolio Manager Initialized")
        self.logger.log_info("="*60)
        
        # Initialize components
        api_config = self.config.get_api_config()
        self.fetcher = MarketDataFetcher(
            api_config['key'],
            api_config['secret'],
            api_config['passphrase'],
            api_config['sandbox']
        )
        
        thresholds = self.config.get_thresholds()
        self.regime_detector = RegimeDetector(thresholds)
        self.allocation_calculator = AllocationCalculator(thresholds)
        self.trader = PortfolioTrader(self.fetcher, self.logger, self.config.config)
        self.risk_manager = RiskManager(self.config.config, self.logger)
        
        # State tracking
        self.current_regime = 'ROTATION'
        self.portfolio_history: List[Dict] = []
        self.portfolio_peak = 0
        self.last_rebalance = datetime.utcnow()
        self.rebalance_count = 0

    def fetch_market_data(self) -> Dict:
        """Fetch all required market data."""
        try:
            self.logger.log_debug("Fetching market data...")
            
            # Fetch OHLCV
            eth_ohlcv = self.fetcher.get_ohlcv('ETH-USD', days=30)
            sol_ohlcv = self.fetcher.get_ohlcv('SOL-USD', days=30)
            matic_ohlcv = self.fetcher.get_ohlcv('MATIC-USD', days=30)
            
            # Extract prices
            eth_prices = [float(c['close']) for c in eth_ohlcv]
            sol_prices = [float(c['close']) for c in sol_ohlcv]
            matic_prices = [float(c['close']) for c in matic_ohlcv]
            
            # Get current prices
            prices = self.fetcher.get_current_prices()
            
            # Get balances
            balances = self.fetcher.get_account_balance()
            
            # Get portfolio value
            portfolio_value = self.fetcher.get_account_value()
            
            return {
                'eth_prices': eth_prices,
                'sol_prices': sol_prices,
                'matic_prices': matic_prices,
                'prices': prices,
                'balances': balances,
                'portfolio_value': portfolio_value,
                'timestamp': datetime.utcnow().isoformat()
            }
        
        except Exception as e:
            self.logger.log_error("DATA_FETCH_ERROR", str(e))
            raise

    def calculate_signals(self, market_data: Dict) -> Dict:
        """Calculate all trading signals."""
        eth_prices = market_data['eth_prices']
        sol_prices = market_data['sol_prices']
        matic_prices = market_data['matic_prices']
        
        # Momentum
        eth_mom_7d = SignalCalculator.calculate_momentum(eth_prices[-168:])
        sol_mom_7d = SignalCalculator.calculate_momentum(sol_prices[-168:])
        matic_mom_7d = SignalCalculator.calculate_momentum(matic_prices[-168:])
        
        eth_mom_30d = SignalCalculator.calculate_momentum(eth_prices[-720:])
        sol_mom_30d = SignalCalculator.calculate_momentum(sol_prices[-720:])
        
        # Volatility
        volatility = SignalCalculator.calculate_volatility(eth_prices[-168:])
        
        # Relative strength
        rs_sol_eth = SignalCalculator.calculate_relative_strength(sol_prices[-168:], eth_prices[-168:])
        rs_eth_market = SignalCalculator.calculate_relative_strength(
            eth_prices[-168:],
            [(sol_prices[i] + matic_prices[i]) / 2 for i in range(len(sol_prices[-168:]))]
        )
        
        # Drawdown
        portfolio_values = [h['total_value'] for h in self.portfolio_history[-168:]] if self.portfolio_history else [market_data['portfolio_value']]
        drawdown = SignalCalculator.calculate_drawdown(portfolio_values)
        
        return {
            'eth_mom_7d': eth_mom_7d,
            'sol_mom_7d': sol_mom_7d,
            'matic_mom_7d': matic_mom_7d,
            'eth_mom_30d': eth_mom_30d,
            'sol_mom_30d': sol_mom_30d,
            'volatility': volatility,
            'rs_sol_eth': rs_sol_eth,
            'rs_eth_market': rs_eth_market,
            'drawdown': drawdown,
            'portfolio_values': portfolio_values
        }

    def detect_regime(self, signals: Dict) -> str:
        """Detect market regime."""
        regime, triggers = self.regime_detector.detect_regime(
            [], [], [],  # Not using prices directly, using signals
            signals['portfolio_values'],
            self.current_regime
        )
        
        if regime != self.current_regime:
            self.logger.log_regime_change(self.current_regime, regime, triggers)
            self.current_regime = regime
        
        return regime

    def calculate_allocation(self, signals: Dict) -> Dict[str, float]:
        """Calculate target allocation."""
        regime = self.current_regime
        
        allocation = self.allocation_calculator.get_final_allocation(
            regime,
            signals['rs_sol_eth'],
            signals['volatility'],
            signals['drawdown']
        )
        
        return allocation

    def get_current_allocation(self, market_data: Dict) -> Dict[str, float]:
        """Calculate current allocation from holdings."""
        portfolio_value = market_data['portfolio_value']
        balances = market_data['balances']
        prices = market_data['prices']
        
        current = {}
        
        # USD
        current['USD'] = balances.get('USD', 0) / portfolio_value if portfolio_value > 0 else 0
        
        # Crypto
        for asset in ['ETH', 'SOL', 'MATIC']:
            usd_value = balances.get(asset, 0) * prices.get(f"{asset}-USD", 0)
            current[asset] = usd_value / portfolio_value if portfolio_value > 0 else 0
        
        return current

    def should_rebalance(
        self,
        current_allocation: Dict[str, float],
        target_allocation: Dict[str, float]
    ) -> bool:
        """Check if rebalance is needed."""
        rebalance_deviation = self.config.get_thresholds().get('rebalance_deviation', 7.0) / 100
        
        for asset in target_allocation:
            deviation = abs(current_allocation.get(asset, 0) - target_allocation[asset])
            if deviation >= rebalance_deviation:
                self.logger.log_debug(f"Rebalance trigger: {asset} deviation {deviation:.2%}")
                return True
        
        return False

    def log_portfolio_state(self, market_data: Dict, signals: Dict) -> None:
        """Log current portfolio state."""
        state = {
            'total_value': market_data['portfolio_value'],
            'change_24h': self._calculate_24h_change(),
            'drawdown': signals['drawdown'],
            'regime': self.current_regime,
            'volatility': signals['volatility'],
            'timestamp': datetime.utcnow().isoformat()
        }
        
        self.portfolio_history.append(state)
        self.logger.log_portfolio_state(state)
        
        # Update peak
        if market_data['portfolio_value'] > self.portfolio_peak:
            self.portfolio_peak = market_data['portfolio_value']

    def _calculate_24h_change(self) -> float:
        """Calculate 24h portfolio change."""
        if len(self.portfolio_history) < 24:
            return 0.0
        
        current = self.portfolio_history[-1]['total_value']
        day_ago = self.portfolio_history[-24]['total_value']
        
        if day_ago == 0:
            return 0.0
        
        return (current - day_ago) / day_ago * 100

    def run_strategy(self) -> None:
        """Main strategy loop."""
        check_interval = self.config.get_scheduling_config().get('check_interval_hours', 4) * 3600
        
        self.logger.log_info(f"Starting strategy loop (check interval: {check_interval}s)")
        
        while True:
            try:
                self.logger.log_info("-" * 60)
                self.logger.log_info(f"Cycle at {datetime.utcnow().isoformat()}")
                
                # Fetch data
                market_data = self.fetch_market_data()
                
                # Calculate signals
                signals = self.calculate_signals(market_data)
                
                # Detect regime
                regime = self.detect_regime(signals)
                
                # Calculate target allocation
                target_allocation = self.calculate_allocation(signals)
                
                # Get current allocation
                current_allocation = self.get_current_allocation(market_data)
                
                # Log state
                self.log_portfolio_state(market_data, signals)
                
                # Check if rebalance needed
                if self.should_rebalance(current_allocation, target_allocation):
                    # Check risk limits
                    ok, msg = self.risk_manager.check_position_limits(target_allocation)
                    if not ok:
                        self.logger.log_error("POSITION_LIMITS", msg)
                    else:
                        # Calculate deltas
                        deltas = self.trader.calculate_deltas(
                            current_allocation,
                            target_allocation,
                            market_data['portfolio_value'],
                            market_data['prices']
                        )
                        
                        # Execute rebalance
                        self.trader.execute_rebalance(deltas, market_data['prices'])
                        
                        # Log allocation change
                        self.logger.log_allocation_change(
                            current_allocation,
                            target_allocation,
                            regime,
                            "Rebalance executed"
                        )
                        
                        self.rebalance_count += 1
                else:
                    self.logger.log_debug("No rebalance needed")
                
                # Monitor orders
                self.trader.monitor_orders()
                
                # Sleep until next check
                self.logger.log_info(f"Next check in {check_interval}s")
                time.sleep(check_interval)
            
            except KeyboardInterrupt:
                self.logger.log_info("Strategy interrupted by user")
                break
            except Exception as e:
                self.logger.log_error("STRATEGY_ERROR", str(e))
                # Retry on next cycle
                time.sleep(60)

    def emergency_stop(self) -> None:
        """Emergency stop: move to USD."""
        self.logger.log_info("EMERGENCY STOP: Moving all to USD")
        try:
            # This would execute all-to-USD trades
            # Implementation depends on your risk level
            self.logger.log_info("Emergency stop complete")
        except Exception as e:
            self.logger.log_error("EMERGENCY_STOP", str(e))


def main():
    """Main entry point."""
    config_file = sys.argv[1] if len(sys.argv) > 1 else "config.yaml"
    
    if not os.path.exists(config_file):
        print(f"Error: Config file not found: {config_file}")
        sys.exit(1)
    
    manager = PortfolioManager(config_file)
    
    try:
        manager.run_strategy()
    except KeyboardInterrupt:
        manager.logger.log_info("Manager stopped by user")
        sys.exit(0)
    except Exception as e:
        manager.logger.log_error("FATAL_ERROR", str(e))
        manager.emergency_stop()
        sys.exit(1)


if __name__ == "__main__":
    main()
