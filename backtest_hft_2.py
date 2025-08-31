import yfinance as yf
import backtrader as bt
import pandas as pd

# 1. Define custom PandasData
class PandasDataCustom(bt.feeds.PandasData):
    params = (
        ('datetime', None),
        ('open', 'open'),
        ('high', 'high'),
        ('low', 'low'),
        ('close', 'close'),
        ('volume', 'volume'),
        ('openinterest', None),
    )

# 2. Strategy
class MeanReversion(bt.Strategy):
    params = (
        ("sma_period", 10),
        ("threshold", 50),
    )

    def __init__(self):
        self.sma = bt.indicators.SimpleMovingAverage(self.data.close, period=self.p.sma_period)

    def next(self):
        if not self.position:
            if self.data.close[0] < self.sma[0] - self.p.threshold:
                print(f"BUY: Close={self.data.close[0]:.2f}, SMA={self.sma[0]:.2f}")
                self.buy()
        else:
            if self.data.close[0] > self.sma[0] + self.p.threshold:
                print(f"SELL: Close={self.data.close[0]:.2f}, SMA={self.sma[0]:.2f}")
                self.sell()

# 3. Download BTC-USD data
print("Downloading BTC-USD minute data...")
data = yf.download("BTC-USD", period="7d", interval="1m")
data.dropna(inplace=True)

# 🔧 Fix: Flatten MultiIndex
if isinstance(data.columns, pd.MultiIndex):
    data.columns = data.columns.get_level_values(0)

# Lowercase + clean
data.columns = [col.lower().replace(" ", "_") for col in data.columns]

print("Data columns:", data.columns)
print(data.head())

# 4. Load into Backtrader
data_bt = PandasDataCustom(dataname=data)

# 5. Backtest engine
cerebro = bt.Cerebro()
cerebro.addstrategy(MeanReversion)
cerebro.adddata(data_bt)
cerebro.broker.set_cash(100000.0)
cerebro.addsizer(bt.sizers.FixedSize, stake=1)

# 6. Run
print("Running backtest...")
cerebro.run()
print("Final Portfolio Value:", cerebro.broker.getvalue())

# 7. Plot
cerebro.plot()
