// Copyright (c) 2026 Golden Greens Crop. All rights reserved.
"""Logging module for portfolio manager."""

import logging
import os
from datetime import datetime
from typing import Dict, Any


class PortfolioLogger:
    """Centralized logging system for all portfolio operations."""

    def __init__(self, log_dir: str = "logs"):
        """Initialize logger."""
        self.log_dir = log_dir
        os.makedirs(log_dir, exist_ok=True)

        # Main log file
        self.log_file = os.path.join(
            log_dir,
            f"{datetime.now().strftime('%Y-%m-%d')}.log"
        )
        
        # Error log file
        self.error_log_file = os.path.join(log_dir, "errors.log")
        
        # Trade log file (CSV)
        self.trade_log_file = os.path.join(log_dir, "trades.csv")
        
        self._setup_logger()
        self._setup_error_logger()
        self._init_trade_csv()

    def _setup_logger(self) -> None:
        """Setup main logger."""
        self.logger = logging.getLogger('portfolio_manager')
        self.logger.setLevel(logging.DEBUG)

        # File handler
        fh = logging.FileHandler(self.log_file)
        fh.setLevel(logging.DEBUG)

        # Console handler
        ch = logging.StreamHandler()
        ch.setLevel(logging.INFO)

        # Formatter
        formatter = logging.Formatter(
            '[%(asctime)s] %(levelname)s | %(message)s',
            datefmt='%Y-%m-%d %H:%M:%S'
        )
        fh.setFormatter(formatter)
        ch.setFormatter(formatter)

        self.logger.addHandler(fh)
        self.logger.addHandler(ch)

    def _setup_error_logger(self) -> None:
        """Setup error logger."""
        self.error_logger = logging.getLogger('portfolio_errors')
        self.error_logger.setLevel(logging.ERROR)

        fh = logging.FileHandler(self.error_log_file)
        fh.setLevel(logging.ERROR)

        formatter = logging.Formatter(
            '[%(asctime)s] %(levelname)s | %(message)s',
            datefmt='%Y-%m-%d %H:%M:%S'
        )
        fh.setFormatter(formatter)

        self.error_logger.addHandler(fh)

    def _init_trade_csv(self) -> None:
        """Initialize trade CSV file with headers."""
        if not os.path.exists(self.trade_log_file):
            with open(self.trade_log_file, 'w') as f:
                f.write("timestamp,type,product,side,size,price,fee,status,order_id\n")

    def log_trade(self, trade: Dict[str, Any]) -> None:
        """Log a trade execution."""
        csv_line = (
            f"{trade.get('timestamp', datetime.now().isoformat())},"
            f"{trade.get('type', 'TRADE')},"
            f"{trade.get('product', 'N/A')},"
            f"{trade.get('side', 'N/A')},"
            f"{trade.get('size', 0):.4f},"
            f"{trade.get('price', 0):.2f},"
            f"{trade.get('fee', 0):.4f},"
            f"{trade.get('status', 'N/A')},"
            f"{trade.get('order_id', 'N/A')}\n"
        )
        with open(self.trade_log_file, 'a') as f:
            f.write(csv_line)

        msg = (
            f"TRADE | {trade.get('side', 'N/A')} | {trade.get('product', 'N/A')} | "
            f"{trade.get('size', 0):.4f} @ {trade.get('price', 0):.2f} | "
            f"Fee: ${trade.get('fee', 0):.4f} | {trade.get('status', 'N/A')}"
        )
        self.logger.info(msg)

    def log_allocation_change(
        self, 
        prev: Dict[str, float], 
        new: Dict[str, float],
        regime: str,
        reason: str = ""
    ) -> None:
        """Log allocation changes."""
        changes = []
        for asset in new:
            prev_pct = prev.get(asset, 0) * 100
            new_pct = new.get(asset, 0) * 100
            if abs(prev_pct - new_pct) > 0.1:
                changes.append(
                    f"{asset}: {prev_pct:.1f}%→{new_pct:.1f}%"
                )

        msg = f"ALLOC | {regime} | {', '.join(changes)}"
        if reason:
            msg += f" | {reason}"
        self.logger.info(msg)

    def log_regime_change(
        self, 
        prev_regime: str, 
        new_regime: str,
        triggers: list
    ) -> None:
        """Log regime change."""
        triggers_str = ", ".join(triggers)
        msg = (
            f"REGIME CHANGE | {prev_regime} → {new_regime} | "
            f"Triggers: {triggers_str}"
        )
        self.logger.warning(msg)

    def log_portfolio_state(self, state: Dict[str, Any]) -> None:
        """Log portfolio state."""
        msg = (
            f"PORTFOLIO | Value: ${state.get('total_value', 0):.2f} | "
            f"Change 24h: {state.get('change_24h', 0):.2f}% | "
            f"DD: {state.get('drawdown', 0):.2f}% | "
            f"Regime: {state.get('regime', 'N/A')} | "
            f"VOL: {state.get('volatility', 0):.2f}%"
        )
        self.logger.info(msg)

    def log_error(
        self, 
        error_type: str, 
        message: str,
        retry_count: int = 0
    ) -> None:
        """Log error."""
        msg = f"{error_type} | {message}"
        if retry_count > 0:
            msg += f" | Retry {retry_count}"
        self.error_logger.error(msg)
        self.logger.error(msg)

    def log_info(self, message: str) -> None:
        """Log info message."""
        self.logger.info(message)

    def log_debug(self, message: str) -> None:
        """Log debug message."""
        self.logger.debug(message)
