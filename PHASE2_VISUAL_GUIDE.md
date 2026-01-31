# 📸 Phase 2 Visual Guide - Live Dashboard

## What You'll See

### 🔴 Live Dashboard Tab

When you open the app and click the "🔴 Live Dashboard" tab, you'll see:

```
╔═══════════════════════════════════════════════════════════════╗
║              📈 Quant Trading Terminal                        ║
╠═══════════════════════════════════════════════════════════════╣
║                                                                ║
║  Tabs: [🔴 Live Dashboard] [📊 Overview] [🔬 Backtesting]    ║
║                                                                ║
╚═══════════════════════════════════════════════════════════════╝

┌─────────────────────────────────────────────────────────────┐
│ 🔴 Live Paper Trading Dashboard                             │
├─────────────────────────────────────────────────────────────┤
│                                                              │
│  💹 Live BTC Price                                          │
│  ┌──────────────────┐ ┌──────────────┐ ┌──────────────┐   │
│  │   BTC/USDT       │ │  24h High    │ │  24h Low     │   │
│  │   $42,500.00     │ │  $43,200.00  │ │  $41,800.00  │   │
│  └──────────────────┘ └──────────────┘ └──────────────┘   │
│                                                              │
│  ───────────────────────────────────────────────────────    │
│                                                              │
│  💰 Virtual Account Summary                                 │
│  ┌──────────────┐ ┌──────────────┐ ┌──────────────┐      │
│  │ Cash Balance │ │   Open P&L   │ │ Total Equity │      │
│  │   $9,500.00  │ │   +$150.00   │ │  $10,150.00  │      │
│  │              │ │   ↗ +$150    │ │  ↗ +1.50%   │      │
│  └──────────────┘ └──────────────┘ └──────────────┘      │
│                                                              │
│  ┌──────────────┐ ┌──────────────┐ ┌──────────────┐      │
│  │     Open     │ │  Realized    │ │   Total      │      │
│  │  Positions   │ │     P&L      │ │   Return     │      │
│  │      2       │ │   +$45.00    │ │   +1.50%     │      │
│  └──────────────┘ └──────────────┘ └──────────────┘      │
│                                                              │
│  ───────────────────────────────────────────────────────    │
│                                                              │
│  📊 Open Positions                                          │
│  ┌────────────────────────────────────────────────────────┐│
│  │ Symbol  │Amount  │Entry   │Current │Value │P&L │P&L% ││
│  ├────────────────────────────────────────────────────────┤│
│  │BTC/USDT │0.023456│$42,300 │$42,500 │$997 │+$4.68│+0.47││
│  │BTC/USDT │0.011234│$41,800 │$42,500 │$477 │+$7.86│+1.67││
│  └────────────────────────────────────────────────────────┘│
│                                                              │
│  ───────────────────────────────────────────────────────    │
│                                                              │
│  📋 Trade History                                           │
│  ┌────────────────────────────────────────────────────────┐│
│  │Time      │Symbol  │Side│Amount │Price  │Value│P&L    ││
│  ├────────────────────────────────────────────────────────┤│
│  │01:23:45  │BTC/USDT│BUY │0.02345│$42,300│$992 │  -    ││
│  │01:25:12  │BTC/USDT│BUY │0.01123│$41,800│$469 │  -    ││
│  │01:30:00  │BTC/USDT│SELL│0.01000│$42,450│$424 │+$6.50 ││
│  └────────────────────────────────────────────────────────┘│
│                                                              │
│  [📥 Download Trade History (CSV)]                         │
│                                                              │
│  [🔄 Refresh Data]                                          │
│                                                              │
└─────────────────────────────────────────────────────────────┘
```

### Sidebar - Quick Trade Panel

```
┌─────────────────────────────────┐
│  ⚡ Quick Trade                 │
├─────────────────────────────────┤
│                                  │
│  Trade Amount (USDT)            │
│  [    100.00     ]              │
│                                  │
│  Slippage %                     │
│  [     0.10      ]              │
│                                  │
│  ┌──────────┐  ┌──────────┐    │
│  │🟢 BUY    │  │🔴 SELL   │    │
│  └──────────┘  └──────────┘    │
│                                  │
├─────────────────────────────────┤
│  🔴 Kill Switch                 │
├─────────────────────────────────┤
│  ⚠️ This will close all        │
│  positions and reset your       │
│  balance!                       │
│                                  │
│  [🛑 RESET ACCOUNT]             │
│                                  │
└─────────────────────────────────┘
```

## User Journey

### 1. Starting the Dashboard

**What happens:**
- App loads
- Price feed starts automatically in background thread
- Shows "⏳ Fetching live price data..."
- After 2 seconds, live BTC price appears
- Price updates every 2 seconds

### 2. Making Your First Trade (BUY)

**Steps:**
1. Enter trade amount (e.g., $100)
2. Set slippage (default 0.1%)
3. Click 🟢 BUY button

**What you see:**
```
✅ Bought 0.002350 BTC at $42,542.50
```

**What changes:**
- Cash Balance decreases by ~$100
- New position appears in "Open Positions" table
- Trade logged in "Trade History"
- Open P&L starts tracking in real-time

### 3. Watching Live P&L Updates

**Every 2 seconds:**
- BTC price refreshes
- Current Price column updates
- P&L values recalculate
- P&L % changes color (green for profit, red for loss)

**Example:**
```
Price goes up: $42,500 → $42,600
P&L updates:   +$4.68 → +$7.03
P&L %:         +0.47% → +0.71%
Color:         🟢 Green (profitable)
```

### 4. Closing a Position (SELL)

**Steps:**
1. Enter amount to sell (e.g., $100)
2. Click 🔴 SELL button

**What you see:**
```
✅ Sold 0.002350 BTC at $42,457.50 (P&L: +$6.50)
```

**What changes:**
- Cash Balance increases
- Position removed or reduced
- Realized P&L increases by $6.50
- SELL trade logged with P&L

### 5. Using the Kill Switch

**When to use:**
- Want to start fresh
- Testing different strategies
- Made mistakes

**Steps:**
1. Scroll to sidebar
2. Find "🔴 Kill Switch" section
3. Read warning: "⚠️ This will close all positions and reset your balance!"
4. Click 🛑 RESET ACCOUNT

**What happens:**
```
✅ Account reset to $10,000
```

**Everything resets:**
- Balance: $10,000.00
- Positions: Empty
- Trade History: Cleared
- P&L: $0.00

## Live Updates in Action

### Scenario: Price Increases

```
Time: 01:00:00  Price: $42,500  Position: 0.023 BTC  P&L: +$4.68
Time: 01:00:02  Price: $42,520  Position: 0.023 BTC  P&L: +$5.14
Time: 01:00:04  Price: $42,550  Position: 0.023 BTC  P&L: +$5.83
Time: 01:00:06  Price: $42,580  Position: 0.023 BTC  P&L: +$6.52

Live metrics update automatically! ✨
```

### Account Summary Changes

**Before trade:**
```
Cash Balance:     $10,000.00
Open P&L:         $0.00
Total Equity:     $10,000.00
Open Positions:   0
Total Return:     0.00%
```

**After buying $500 of BTC at $42,500:**
```
Cash Balance:     $9,500.00
Open P&L:         $0.00      (no change yet)
Total Equity:     $10,000.00 (500 cash + 500 in BTC)
Open Positions:   1
Total Return:     0.00%
```

**After price rises to $43,000:**
```
Cash Balance:     $9,500.00
Open P&L:         +$5.88     (unrealized profit)
Total Equity:     $10,005.88 (9500 + 505.88)
Open Positions:   1
Total Return:     +0.06%
```

**After selling at $43,000:**
```
Cash Balance:     $10,005.88
Open P&L:         $0.00      (no open positions)
Total Equity:     $10,005.88
Open Positions:   0
Realized P&L:     +$5.88
Total Return:     +0.06%
```

## Color Coding

- 🟢 **Green**: Positive P&L, profits
- 🔴 **Red**: Negative P&L, losses
- 🔵 **Blue**: Neutral metrics
- ⚫ **Gray**: Reference values

## Interactive Elements

1. **Trade Buttons**: Click to execute instantly
2. **Amount Inputs**: Type or use +/- buttons
3. **Refresh Button**: Manual refresh if needed
4. **Download Button**: Get CSV of all trades
5. **Kill Switch**: One-click reset

## Tips for Best Experience

1. **Wait for Price Load**: Give it 2-3 seconds initially
2. **Watch Live Updates**: Price refreshes automatically every 2 seconds
3. **Start Small**: Test with $10-50 trades first
4. **Use Kill Switch**: Reset freely to experiment
5. **Download History**: Keep records of your trades

---

**You're ready to paper trade! 🎉**

Open the Live Dashboard and start trading risk-free!
