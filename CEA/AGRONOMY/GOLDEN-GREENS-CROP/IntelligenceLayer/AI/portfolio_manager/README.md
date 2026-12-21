# Portfolio Manager — Coinbase Advanced Trade Bot

Production-ready autonomous portfolio management system for Ethereum, Solana, Polygon, and stablecoins.

## Features

✅ **Regime-Based Strategy**
- RISK_ON: Maximize growth (40% ETH, 35% SOL, 15% MATIC, 10% USD)
- ROTATION: Follow leader (55% ETH, 20% SOL, 15% MATIC, 10% USD)
- RISK_OFF: Protect capital (35% ETH, 10% SOL, 5% MATIC, 50% USD)
- RECOVERY: Gradual re-entry after drawdown

✅ **Factor-Based Signals**
- Momentum (7-day, 30-day)
- Relative Strength (SOL vs ETH, ETH vs market)
- Volatility (7-day rolling std)
- Drawdown control (automatic risk reduction)

✅ **Dynamic Adjustments**
- Momentum tilt: +5% to outperformer
- Volatility hedge: +10-20% USD on high vol
- Drawdown control: Emergency stops at -25%

✅ **Execution**
- Limit orders (not market)
- Order slicing for large trades (> $50k = 5 slices)
- Timeout management (10-minute cancel)
- Max 2 trades per day

✅ **Risk Management**
- Position limits (30-60% ETH, 5-45% SOL)
- Max drawdown stop (-25%)
- API error handling (exponential backoff)
- Comprehensive logging

---

## Installation

### 1. Clone or Setup Project

```bash
cd portfolio_manager
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
```

### 2. Install Dependencies

```bash
pip install -r requirements.txt
```

### 3. Get Coinbase API Keys

1. Go to https://www.coinbase.com/account/settings/api
2. Create new API key with these permissions:
   - `wallet:accounts:read`
   - `wallet:trades:create`
   - `wallet:trades:list`
3. Copy: API Key, Secret, Passphrase

### 4. Configure Bot

Edit `config.yaml`:

```yaml
api:
  key: "your_api_key"
  secret: "your_secret"
  passphrase: "your_passphrase"
  sandbox: true  # Start with sandbox (false = live)

portfolio:
  initial_usd: 50000  # Portfolio size

execution:
  max_trades_per_day: 2
  order_timeout_minutes: 10
```

---

## Running the Bot

### Paper Trading (recommended first)

```bash
# Set sandbox: true in config.yaml
python main.py config.yaml
```

Monitor logs in `logs/` directory.

### Live Trading

```bash
# Set sandbox: false in config.yaml
# Start with small amount ($1k)
python main.py config.yaml
```

---

## Project Structure

```
portfolio_manager/
├── data/
│   ├── market_data.py       # Fetch OHLCV, prices, balances
├── strategy/
│   ├── signals.py           # Calculate indicators
│   ├── regime.py            # Detect market regime
│   └── allocation.py        # Calculate allocations
├── execution/
│   └── trader.py            # Place and monitor orders
├── risk/
│   └── risk_manager.py      # Position limits, drawdown stops
├── utils/
│   ├── config.py            # Load config.yaml
│   └── logger.py            # Centralized logging
├── logs/                    # Log files (auto-created)
├── main.py                  # Main entry point
├── config.yaml              # Configuration
├── requirements.txt         # Python dependencies
└── README.md
```

---

## Configuration Details

### Thresholds

```yaml
momentum_positive: 1.05      # Bullish if > 1.05
momentum_negative: 0.98      # Bearish if < 0.98
relative_strength_threshold: 3.0  # % outperformance
volatility_low: 2.0          # % annualized
volatility_high: 3.5         # % annualized
rebalance_deviation: 7.0     # % to trigger rebalance
max_drawdown: -25.0          # Emergency stop at -25%
```

### Execution

```yaml
limit_order_spread: 0.02     # 2% below/above market
order_timeout_minutes: 10    # Cancel unfilled orders
max_trades_per_day: 2        # Avoid overtrading
slice_threshold: 50000       # Split orders > $50k
```

---

## Logs

### Log Files

- `logs/YYYY-MM-DD.log` — Daily log
- `logs/errors.log` — Errors only
- `logs/trades.csv` — Structured trades for analysis

### Log Format

```
[2026-04-30 14:25:33] TRADE | BUY | SOL-USD | 0.5 @ 142.50 | Fee: $0.07 | Status: FILLED
[2026-04-30 14:30:00] ALLOC | ROTATION | ETH: 50%→55%, SOL: 30%→20%, USD: 10%→10%
[2026-04-30 15:00:00] PORTFOLIO | Value: $50,234 | Change: +2.34% (24h) | DD: -5.12% | Regime: ROTATION
```

---

## Testing & Validation

### Pre-Launch Checklist

- [ ] API keys configured correctly
- [ ] Sandbox mode enabled (first test)
- [ ] Small portfolio size ($1k for paper trading)
- [ ] Monitor logs for 24 hours
- [ ] Check trades in Coinbase dashboard
- [ ] Test emergency stop procedure

### Success Metrics (First 3 Months)

| Metric | Good | Bad |
|--------|------|-----|
| Sharpe Ratio | > 1.2 | < 0.8 |
| Max Drawdown | < 30% | > 40% |
| Win Rate | > 50% | < 40% |
| API Uptime | > 99% | < 95% |

---

## Troubleshooting

### "API Error: Authentication failed"
- Check API key, secret, passphrase in config.yaml
- Verify API key permissions in Coinbase
- Ensure sandbox setting matches key type

### "Order rejected: Insufficient funds"
- Check account balances in Coinbase dashboard
- Reduce initial_usd in config
- Ensure USD balance is positive

### "No regime change detected"
- Check market data is fetching correctly (logs)
- Verify price history has 30+ days
- Ensure thresholds are reasonable for current market

### "Rebalance stuck at pending orders"
- Check order_timeout_minutes setting
- Orders auto-cancel after timeout
- Manually cancel through Coinbase if needed

---

## Architecture Notes

### Why This Design

1. **Modular** — Each component (data, strategy, execution, risk) is independent
2. **Testable** — Functions are pure, easy to unit test
3. **Observable** — Comprehensive logging at every decision point
4. **Recoverable** — Graceful degradation on API failures
5. **Safe** — Multiple safeguards (position limits, drawdown stops, max trades)

### Key Safeguards

- Min 30% ETH (never too far from largest asset)
- Max 60% any single asset (prevent concentration)
- Max 2 trades/day (avoid overtrading)
- -25% hard stop (nuclear option)
- Limit orders only (never market order slippage)
- Order slicing (avoid market impact)

---

## Performance Metrics

Bot tracks:
- Portfolio value (hourly)
- Allocation changes
- Regime transitions
- Trade execution
- Drawdown from peak

View analytics in `logs/trades.csv`:
```
timestamp,type,product,side,size,price,fee,status
2026-04-30 14:25:33,TRADE,SOL-USD,BUY,0.5,142.50,0.07,FILLED
```

---

## FAQ

**Q: Can I add BTC or XRP?**
A: Yes, modify `MarketDataFetcher.products` and add regime rules for new assets.

**Q: Can I use leverage/margin?**
A: No, design is cash-only. Modify at your own risk.

**Q: How often does it rebalance?**
A: Checks every 4 hours (configurable), trades max 2x per day.

**Q: What's the minimum portfolio size?**
A: $100+ recommended (Coinbase minimums vary by asset).

**Q: Can I backtest?**
A: Yes, modify main.py to use historical data instead of live API.

---

## Support

For issues:
1. Check logs in `logs/` directory
2. Review configuration in `config.yaml`
3. Verify API keys and permissions
4. Test with sandbox mode first

---

## Disclaimer

**Use at your own risk.** This bot manages real money. Test thoroughly before production use. Past performance does not guarantee future results. Cryptocurrency is volatile and risky.

**DYOR (Do Your Own Research)** before deploying any trading system.

---

**Status: Production Ready**

Last Updated: April 2026
