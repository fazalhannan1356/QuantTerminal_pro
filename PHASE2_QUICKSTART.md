# 🚀 Quick Start Guide - Phase 2: Paper Trading

## What's New in Phase 2?

Your Quant Trading Terminal now includes:
- 🔴 **Live Dashboard** with real-time BTC price
- 💰 **Paper Trading Engine** to practice without risk
- 📊 **Real-time P&L tracking**
- ⚡ **Quick Trade buttons** (Buy/Sell)
- 🛑 **Kill Switch** to reset your account

## Getting Started (5 Steps)

### Step 1: Start the Application

**Windows:**
```bash
.\start.bat
```

**Linux/Mac:**
```bash
./start.sh
```

**Or manually:**
```bash
.venv\Scripts\python.exe -m streamlit run app.py
```

### Step 2: Open in Browser

The app will automatically open at: **http://localhost:8501**

If it doesn't, copy-paste that URL into your browser.

### Step 3: Go to Live Dashboard

Click the **"🔴 Live Dashboard"** tab (first tab).

Wait 2-3 seconds for the price feed to start.

You'll see:
```
⏳ Fetching live price data... Please wait a moment.
```

Then it will show:
```
💹 Live BTC Price
BTC/USDT
$42,500.00
```

### Step 4: Make Your First Trade

**In the sidebar (left side):**

1. **Set trade amount:** e.g., `100` USDT
2. **Set slippage:** e.g., `0.10` %
3. **Click:** 🟢 **BUY** button

You'll see:
```
✅ Bought 0.002350 BTC at $42,542.50
```

**Watch the magic happen:**
- Cash Balance decreases
- New position appears in table
- Trade logged in history
- P&L starts updating live!

### Step 5: Watch Live P&L Updates

Every 2 seconds:
- BTC price refreshes
- Your P&L recalculates automatically
- Position value updates
- Colors change (green = profit, red = loss)

**To close your position:**
1. Enter amount to sell (e.g., `100`)
2. Click: 🔴 **SELL** button
3. See your realized profit/loss!

## Quick Reference

### Trade Buttons
- 🟢 **BUY**: Opens a long position
- 🔴 **SELL**: Closes positions (FIFO)

### Account Metrics
- **Cash Balance**: Available USDT
- **Open P&L**: Unrealized profit/loss
- **Total Equity**: Cash + position values
- **Open Positions**: Number of active positions
- **Realized P&L**: Profit/loss from closed trades
- **Total Return**: Overall performance %

### Kill Switch
**When to use:**
- Start fresh with $10,000
- Reset after testing
- Clear all positions

**How to use:**
1. Scroll to sidebar
2. Find "🔴 Kill Switch"
3. Click "🛑 RESET ACCOUNT"

## Tips for Success

### 1. Start Small
Begin with $10-50 trades to understand how it works.

### 2. Watch the Slippage
- 0.1% = $1 per $1,000 traded
- Higher slippage = more realistic but lower profits

### 3. Monitor Live P&L
Watch how your positions change with BTC price in real-time!

### 4. Use Kill Switch Freely
No risk! Reset as many times as you want.

### 5. Download Your History
Click "📥 Download Trade History (CSV)" to keep records.

## Common Scenarios

### Scenario 1: Buy and Hold
```
1. Buy $500 of BTC
2. Watch live P&L update
3. Wait for price to rise
4. Sell when profitable
```

### Scenario 2: Quick Scalp
```
1. Buy $100 of BTC
2. Wait for small price increase
3. Sell immediately for quick profit
4. Repeat!
```

### Scenario 3: Dollar Cost Averaging
```
1. Buy $50 of BTC
2. Price drops? Buy another $50
3. Price rises? You have a good average
4. Sell when total P&L is positive
```

### Scenario 4: Testing Strategy
```
1. Buy when you think price will rise
2. Track your decisions
3. Use Kill Switch to reset
4. Try different approaches
```

## Troubleshooting

### Problem: Price shows "Fetching..."
**Solution:** Wait 5-10 seconds. Price feed is starting.

### Problem: "Insufficient balance" error
**Solution:** 
- Check Cash Balance in metrics
- You might have it tied up in positions
- Use Kill Switch to reset

### Problem: "No open positions" when selling
**Solution:**
- You need to BUY first before you can SELL
- Check "Open Positions" table

### Problem: Price not updating
**Solution:**
- Click "🔄 Refresh Data" button
- Or close and restart the app

## What Each Number Means

### Live Price Display
```
💹 Live BTC Price
┌──────────────────┐
│   BTC/USDT       │  ← Trading pair
│   $42,500.00     │  ← Current price (updates every 2 sec)
└──────────────────┘
```

### Account Summary
```
┌──────────────┐
│ Cash Balance │  ← Money available to trade
│   $9,500.00  │
└──────────────┘

┌──────────────┐
│   Open P&L   │  ← Profit/loss on open positions
│   +$150.00   │  ← Green = profit, Red = loss
│   ↗ +$150    │  ← Change indicator
└──────────────┘

┌──────────────┐
│ Total Equity │  ← Cash + Position Value
│  $10,150.00  │  ← Your total account value
│  ↗ +1.50%   │  ← Return since start
└──────────────┘
```

### Position Table
```
Symbol    → BTC/USDT (what you're trading)
Amount    → 0.002350 (how much BTC you own)
Entry     → $42,300 (price when you bought)
Current   → $42,500 (price right now)
Value     → $99.68 (current position value)
P&L       → +$4.68 (unrealized profit)
P&L %     → +0.47% (percentage return)
```

## Advanced Features

### Multiple Positions
You can have multiple BTC positions at different entry prices:
```
Position 1: 0.023 BTC @ $42,300
Position 2: 0.011 BTC @ $41,800
Total:      0.034 BTC
```

When you SELL, it closes positions FIFO (First In, First Out).

### Slippage Simulation
Real trading has slippage - the difference between expected and actual price.

**Example with 0.1% slippage:**
- Market price: $42,500
- You BUY at: $42,542.50 (0.1% higher)
- You SELL at: $42,457.50 (0.1% lower)

This simulates real-world trading costs!

### Trade History
Every trade is logged with:
- Exact timestamp
- Buy or Sell
- Amount traded
- Prices (market and execution)
- Slippage applied
- Profit/Loss (for sells)
- Balance after trade

Download it as CSV for analysis!

## Your First Session

### Recommended workflow:

**Minutes 0-5: Explore**
- Watch the live price update
- Look at all the metrics
- Don't trade yet, just observe

**Minutes 5-10: First Trade**
- Buy $50 of BTC
- Watch your position appear
- See P&L update live

**Minutes 10-15: Practice**
- Buy more if price drops
- Sell if price rises
- Try different amounts

**Minutes 15-20: Reset**
- Use Kill Switch
- Start fresh
- Try a different strategy

---

## 🎉 You're Ready!

Start your paper trading journey now:

1. Run `.\start.bat`
2. Click "🔴 Live Dashboard"
3. Make your first trade!

**No risk. Real experience. Pure learning.** 📚💪

Happy Paper Trading! 🚀
