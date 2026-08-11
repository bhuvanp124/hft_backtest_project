# Crypto Backtesting Experiments

Two backtests for short-horizon crypto strategies on **minute-level BTC-USD** data, written to
compare a hand-rolled vectorised approach against a proper backtesting framework.

## The two scripts

### `backtest_hft.py` — moving-average crossover, from scratch

A fully vectorised pandas backtest:

- Pulls 7 days of 1-minute `BTC-USD` bars via **yfinance**
- Fast (5-min) / slow (20-min) moving-average crossover signals
- Signals shifted by one bar to **avoid lookahead bias**
- Builds an equity curve from a $10,000 starting balance
- Reports total return and an annualised **Sharpe ratio** (scaled by √(252 × 24 × 60))
- Plots price with buy/sell markers, plus the equity curve

### `backtest_hft_2.py` — mean reversion on backtrader

The same data run through **backtrader**'s `Cerebro` engine with a `MeanReversion` strategy —
event-driven rather than vectorised, for a sanity check on the hand-rolled version.

## Running

```bash
pip install yfinance pandas matplotlib backtrader
python backtest_hft.py
python backtest_hft_2.py
```

Both scripts open matplotlib windows with the results.

## Notes and caveats

These are **learning experiments, not a trading system**:

- No transaction costs, slippage, or funding rates are modelled
- yfinance minute data is capped at ~7 days of history
- A crossover on 1-minute bars is short-horizon, not true HFT — real HFT operates at
  microsecond latency on order-book data

Next up: transaction-cost modelling and a max-drawdown metric.

---

Built by [Bhuvan Prakash](https://github.com/bhuvanp124)
