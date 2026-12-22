# 📈 Quant Trading Terminal

[Open browser demo](https://fazal-hannan.netlify.app/quantterminal.html) · [Portfolio](https://fazal-hannan.netlify.app/)

## Browser demonstration

A dependency-free, browser-native companion to the Python Streamlit application. Includes a deterministic synthetic price replay, configurable EMA crossover, next-bar fills, fees/slippage, trade log and paper-account controls. No live market data or real orders.

[Runnable browser source and instructions](docs/browser-demo/README.md).

A professional-grade backtesting and paper trading platform for cryptocurrency trading strategies with realistic cost modeling.

## 🎯 Features

### Phase 1: Backtesting Engine
- **Real Market Data**: Fetches historical OHLCV data from Binance via CCXT
- **9/21 EMA Crossover Strategy**: Momentum-based trend-following algorithm
- **Realistic Cost Modeling**: 
  - Slippage simulation (default 0.1%)
  - Commission fees (default 0.1%)
- **Advanced Performance Metrics**:
  - Total Return
  - Maximum Drawdown
  - Sharpe Ratio
  - Win Rate
- **Interactive Web UI**: Built with Streamlit for easy backtesting
- **Beautiful Visualizations**: Plotly charts with trade signals and equity curves

### Phase 2: Paper Trading Simulator ✨ NEW
- **🔴 Live Dashboard**: Real-time BTC price updates (2-second refresh)
- **💰 Virtual Trading Account**: Start with $10,000 paper money
- **⚡ Quick Trade Buttons**: One-click Buy/Sell execution
- **📊 Real-Time P&L Tracking**: Watch your profits/losses update live
- **🛑 Kill Switch**: Instantly reset your account for testing
- **📋 Trade History**: Complete log with CSV export
- **🎯 Position Management**: FIFO closing, multiple positions support
- **⚙️ Configurable Slippage**: Realistic trade execution simulation

## 🚀 Quick Start

### Installation

1. Clone or download this repository

2. Create a virtual environment (recommended):
```bash
python -m venv venv
venv\Scripts\activate  # Windows
# or
source venv/bin/activate  # Linux/Mac
```

3. Install dependencies:
```bash
pip install -r requirements.txt
```

### Running the Application

**Option 1: Web UI (Recommended)**
```bash
streamlit run app.py
```
Then open your browser to `http://localhost:8501`

**Option 2: Command Line**
```bash
python engine/backtester.py
```

## 📊 How to Use

### 🔴 Live Paper Trading (NEW!)

1. Navigate to the **Live Dashboard** tab
2. Wait for price feed to start (2-3 seconds)
3. Use Quick Trade panel in sidebar:
   - Set trade amount (USDT)
   - Set slippage %
   - Click 🟢 BUY or 🔴 SELL
4. Watch your portfolio update in real-time!
5. Use Kill Switch (🛑 RESET ACCOUNT) to start fresh

**Quick Example:**
```python
# App automatically starts price feed
# Current BTC Price: $42,500

# Click BUY with $100
→ Opens position: 0.00235 BTC at $42,542.50 (with slippage)
→ Cash Balance: $9,900
→ Open P&L updates live as price changes

# Price rises to $43,000
→ Open P&L: +$10.75 🟢

# Click SELL
→ Closes position: 0.00235 BTC at $42,957.00
→ Realized P&L: +$9.74
→ Cash Balance: $10,009.74
```

### 🔬 Backtesting (Historical Analysis)

1. Navigate to the **Backtesting** tab
2. Configure your backtest in the sidebar:
   - Select asset (BTC/USDT, ETH/USDT, etc.)
   - Choose timeframe (1d recommended)
   - Set historical period (2 years default)
   - Adjust EMA parameters (9/21 default)
   - Set slippage and commission rates
   - Define initial capital
3. Click **"Run Backtest"**
4. Analyze results:
   - Performance metrics
   - Price chart with EMA lines and trade signals
   - Equity curve with drawdown
   - Complete trade log

### Web Interface

1. Navigate to the **Backtesting** tab
2. Configure your backtest in the sidebar:
   - Select asset (BTC/USDT, ETH/USDT, etc.)
   - Choose timeframe (1d recommended)
   - Set historical period (2 years default)
   - Adjust EMA parameters (9/21 default)
   - Set slippage and commission rates
   - Define initial capital
3. Click **"Run Backtest"**
4. Analyze results:
   - Performance metrics
   - Price chart with EMA lines and trade signals
   - Equity curve with drawdown
   - Complete trade log

### Command Line

```python
from engine.backtester import Backtester

# Initialize backtester
backtester = Backtester(
    exchange_id='binance',
    slippage_pct=0.001,    # 0.1%
    commission_pct=0.001   # 0.1%
)

# Run backtest
results = backtester.run(
    symbol='BTC/USDT',
    timeframe='1d',
    years=2,
    fast_ema=9,
    slow_ema=21,
    initial_capital=10000.0
)

# Access results
print(f"Total Return: {results['total_return']:.2f}%")
print(f"Max Drawdown: {results['max_drawdown']:.2f}%")
print(f"Sharpe Ratio: {results['sharpe_ratio']:.3f}")
```

## 📈 Strategy Overview

### 9/21 EMA Crossover

This momentum strategy uses two Exponential Moving Averages:

- **Fast EMA (9 periods)**: Reacts quickly to recent price changes
- **Slow EMA (21 periods)**: Provides longer-term trend perspective

**Entry Rules:**
- **BUY**: When 9 EMA crosses above 21 EMA (bullish)
- **SELL**: When 9 EMA crosses below 21 EMA (bearish)

**Cost Modeling:**
- **Slippage**: Price impact when entering/exiting positions
- **Commissions**: Exchange trading fees on each trade

## 🔧 Project Structure

```
quant/
├── engine/
│   ├── __init__.py
│   ├── backtester.py         # Historical backtesting engine
│   └── paper_engine.py        # Paper trading simulator ✨ NEW
├── utils/                     # ✨ NEW
│   ├── __init__.py
│   └── api_wrapper.py         # Real-time price feed manager
├── app.py                     # Streamlit web interface (updated)
├── requirements.txt           # Python dependencies
├── README.md                  # This file
├── PHASE2_SUMMARY.md          # Phase 2 implementation details ✨ NEW
└── PHASE2_QUICKSTART.md       # Quick start guide ✨ NEW
```

## 📊 Performance Metrics Explained

- **Total Return**: Overall profit/loss percentage
- **Max Drawdown**: Largest peak-to-trough decline (measures risk)
- **Sharpe Ratio**: Risk-adjusted return (>1 good, >2 excellent)
- **Win Rate**: Percentage of profitable trades

## 🛠️ Customization

### Testing Different Assets

Supported assets include:
- BTC/USDT, ETH/USDT, BNB/USDT, SOL/USDT, XRP/USDT
- Any pair supported by Binance

### Modifying Strategy Parameters

Experiment with different EMA periods:
- **Faster signals**: Lower periods (e.g., 5/13)
- **Slower signals**: Higher periods (e.g., 20/50)

### Adjusting Costs

Modify slippage and commission to match your exchange:
```python
backtester = Backtester(
    slippage_pct=0.0005,     # 0.05% slippage
    commission_pct=0.001     # 0.1% commission
)
```

## ⚠️ Disclaimer

This tool is for **educational and research purposes only**. 

- Past performance does not guarantee future results
- Backtesting results may not reflect real trading conditions
- Always conduct thorough due diligence before trading
- Never trade with capital you cannot afford to lose

## 🤝 Contributing

Feel free to fork, modify, and improve this project. Suggestions welcome!

## 📝 Documentation

- **[PHASE2_QUICKSTART.md](PHASE2_QUICKSTART.md)**: Quick start guide for paper trading
- **[PHASE2_SUMMARY.md](PHASE2_SUMMARY.md)**: Complete Phase 2 implementation details
- **[PHASE2_VISUAL_GUIDE.md](PHASE2_VISUAL_GUIDE.md)**: Visual walkthrough of Live Dashboard
- **[IMPLEMENTATION_SUMMARY.md](IMPLEMENTATION_SUMMARY.md)**: Phase 1 implementation summary

## 🎓 Educational Value
