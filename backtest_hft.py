import yfinance as yf
import pandas as pd
import matplotlib.pyplot as plt

print("Downloading BTC-USD minute data...")

# Download 7 days of 1-min BTC-USD data
data = yf.download("BTC-USD", period="7d", interval="1m")

# Handle MultiIndex columns if present
if isinstance(data.columns, pd.MultiIndex):
    data.columns = [col[0].lower().replace(" ", "_") for col in data.columns]
else:
    data.columns = [col.lower().replace(" ", "_") for col in data.columns]

# Calculate moving averages
data["ma_fast"] = data["close"].rolling(window=5).mean()
data["ma_slow"] = data["close"].rolling(window=20).mean()

# Generate signals
data["signal"] = 0
data.loc[data["ma_fast"] > data["ma_slow"], "signal"] = 1   # Buy
data.loc[data["ma_fast"] < data["ma_slow"], "signal"] = -1  # Sell

# Shift signals to avoid lookahead bias
data["position"] = data["signal"].shift(1)

# Calculate returns
data["returns"] = data["close"].pct_change()
data["strategy_returns"] = data["position"] * data["returns"]

# Assume starting capital = $10,000
initial_capital = 10000
data["equity_curve"] = (1 + data["strategy_returns"]).cumprod() * initial_capital

# Plot price + signals
plt.figure(figsize=(14, 8))
plt.plot(data.index, data["close"], label="BTC-USD Price", color="blue", alpha=0.6)
plt.plot(data.index, data["ma_fast"], label="5-min MA", color="orange", alpha=0.8)
plt.plot(data.index, data["ma_slow"], label="20-min MA", color="green", alpha=0.8)

# Buy/Sell markers
plt.scatter(data.index[data["signal"] == 1], data["close"][data["signal"] == 1], 
            marker="^", color="green", label="Buy Signal", alpha=1)
plt.scatter(data.index[data["signal"] == -1], data["close"][data["signal"] == -1], 
            marker="v", color="red", label="Sell Signal", alpha=1)

plt.title("BTC-USD HFT Backtest (Moving Average Crossover)")
plt.xlabel("Time")
plt.ylabel("Price (USD)")
plt.legend()
plt.grid(True)
plt.show()

# Plot equity curve
plt.figure(figsize=(14, 6))
plt.plot(data.index, data["equity_curve"], label="Equity Curve", color="purple")
plt.title("Strategy Equity Curve (Starting $10,000)")
plt.xlabel("Time")
plt.ylabel("Portfolio Value (USD)")
plt.legend()
plt.grid(True)
plt.show()

# Print performance metrics
total_return = (data["equity_curve"].iloc[-1] - initial_capital) / initial_capital * 100
print(f"Final Portfolio Value: ${data['equity_curve'].iloc[-1]:.2f}")
print(f"Total Return: {total_return:.2f}%")
print(f"Sharpe Ratio: {data['strategy_returns'].mean() / data['strategy_returns'].std() * (252*24*60)**0.5:.2f}")
