"""
Backtester Engine for Quant Trading Terminal

This module implements a backtesting engine that fetches historical cryptocurrency
data and simulates trading strategies with realistic slippage and commission modeling.
"""

import ccxt
import pandas as pd
import numpy as np
import pandas_ta as ta
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Tuple


class Backtester:
    """
    Backtesting engine for trading strategies.
    
    Features:
    - Fetches historical OHLCV data from cryptocurrency exchanges
    - Implements 9/21 EMA crossover strategy
    - Simulates slippage and commission costs on trades
    - Calculates advanced metrics: Max Drawdown, Sharpe Ratio, Win Rate
    - Tracks portfolio performance and generates trade logs
    """
    
    def __init__(
        self, 
        exchange_id: str = 'binance', 
        slippage_pct: float = 0.001,
        commission_pct: float = 0.001
    ):
        """
        Initialize the backtester.
        
        Args:
            exchange_id: The exchange to fetch data from (default: 'binance')
            slippage_pct: Slippage percentage as decimal (default: 0.001 = 0.1%)
            commission_pct: Commission percentage as decimal (default: 0.001 = 0.1%)
        """
        self.exchange_id = exchange_id
        self.slippage_pct = slippage_pct
        self.commission_pct = commission_pct
        self.exchange = None
        self.data = None
        self.trades = []
        self.portfolio = {
            'cash': 10000.0,  # Starting capital in USDT
            'position': 0.0,   # BTC position size
            'equity': 10000.0  # Total equity
        }
        
    def initialize_exchange(self):
        """Initialize the CCXT exchange connection."""
        try:
            exchange_class = getattr(ccxt, self.exchange_id)
            self.exchange = exchange_class({
                'enableRateLimit': True,
                'options': {'defaultType': 'spot'}
            })
            print(f"✓ Connected to {self.exchange_id}")
        except Exception as e:
            raise ConnectionError(f"Failed to initialize exchange: {e}")
    
    def fetch_historical_data(
        self, 
        symbol: str = 'BTC/USDT', 
        timeframe: str = '1d',
        years: int = 2
    ) -> pd.DataFrame:
        """
        Fetch historical OHLCV data from the exchange.
        
        Args:
            symbol: Trading pair (default: 'BTC/USDT')
            timeframe: Candlestick timeframe (default: '1d')
            years: Number of years of historical data (default: 2)
            
        Returns:
            DataFrame with OHLCV data and timestamp index
        """
        if self.exchange is None:
            self.initialize_exchange()
        
        print(f"Fetching {years} years of {symbol} data ({timeframe} timeframe)...")
        
        # Calculate start time
        end_time = datetime.now()
        start_time = end_time - timedelta(days=years * 365)
        since = int(start_time.timestamp() * 1000)
        
        all_candles = []
        limit = 1000  # Most exchanges limit to 1000 candles per request
        
        try:
            while since < int(end_time.timestamp() * 1000):
                candles = self.exchange.fetch_ohlcv(
                    symbol, 
                    timeframe=timeframe, 
                    since=since, 
                    limit=limit
                )
                
                if not candles:
                    break
                
                all_candles.extend(candles)
                since = candles[-1][0] + 1  # Move to next timestamp
                
                print(f"  Fetched {len(all_candles)} candles...", end='\r')
        
        except Exception as e:
            raise RuntimeError(f"Error fetching data: {e}")
        
        # Convert to DataFrame
        df = pd.DataFrame(
            all_candles, 
            columns=['timestamp', 'open', 'high', 'low', 'close', 'volume']
        )
        df['timestamp'] = pd.to_datetime(df['timestamp'], unit='ms')
        df.set_index('timestamp', inplace=True)
        
        print(f"\n✓ Fetched {len(df)} candles from {df.index[0]} to {df.index[-1]}")
        
        self.data = df
        return df
    
    def generate_signals(self, fast_period: int = 9, slow_period: int = 21) -> pd.DataFrame:
        """
        Generate trading signals based on EMA crossover strategy using pandas_ta.
        
        Args:
            fast_period: Fast EMA period (default: 9)
            slow_period: Slow EMA period (default: 21)
            
        Returns:
            DataFrame with signals added
        """
        if self.data is None:
            raise ValueError("No data loaded. Call fetch_historical_data() first.")
        
        df = self.data.copy()
        
        # Calculate EMAs using pandas_ta
        df['ema_fast'] = ta.ema(df['close'], length=fast_period)
        df['ema_slow'] = ta.ema(df['close'], length=slow_period)
        
        # Generate signals
        # 1 = Buy, -1 = Sell, 0 = Hold
        df['signal'] = 0
        df.loc[df['ema_fast'] > df['ema_slow'], 'signal'] = 1
        df.loc[df['ema_fast'] < df['ema_slow'], 'signal'] = -1
        
        # Detect crossovers (position changes)
        df['position'] = df['signal'].diff()
        
        self.data = df
        return df
    
    def apply_slippage(self, price: float, side: str) -> float:
        """
        Apply slippage to trade price.
        
        Args:
            price: Original price
            side: 'buy' or 'sell'
            
        Returns:
            Adjusted price with slippage
        """
        if side == 'buy':
            return price * (1 + self.slippage_pct)
        else:  # sell
            return price * (1 - self.slippage_pct)
    
    def calculate_commission(self, trade_value: float) -> float:
        """
        Calculate commission for a trade.
        
        Args:
            trade_value: Total value of the trade
            
        Returns:
            Commission amount in USDT
        """
        return trade_value * self.commission_pct
    
    def run_backtest(
        self, 
        initial_capital: float = 10000.0,
        position_size: float = 1.0
    ) -> Dict:
        """
        Execute the backtest with the generated signals, accounting for slippage and commissions.
        
        Args:
            initial_capital: Starting capital in USDT (default: 10000)
            position_size: Percentage of capital to use per trade (default: 1.0 = 100%)
            
        Returns:
            Dictionary with backtest results including performance metrics
        """
        if self.data is None or 'position' not in self.data.columns:
            raise ValueError("No signals generated. Call generate_signals() first.")
        
        print(f"\nExecuting backtest with ${initial_capital:,.2f} initial capital...")
        
        # Reset portfolio
        self.portfolio = {
            'cash': initial_capital,
            'position': 0.0,
            'equity': initial_capital
        }
        self.trades = []
        
        equity_curve = []
        position_open = False
        entry_price = 0.0
        position_amount = 0.0
        
        for timestamp, row in self.data.iterrows():
            current_price = row['close']
            
            # Calculate current equity
            equity = self.portfolio['cash'] + (self.portfolio['position'] * current_price)
            equity_curve.append({'timestamp': timestamp, 'equity': equity})
            
            # Check for trade signals
            if row['position'] == 2.0 and not position_open:
                # Buy signal (crossover up)
                execution_price = self.apply_slippage(current_price, 'buy')
                btc_to_buy = (self.portfolio['cash'] * position_size) / execution_price
                cost = btc_to_buy * execution_price
                commission = self.calculate_commission(cost)
                total_cost = cost + commission
                
                if total_cost <= self.portfolio['cash']:
                    self.portfolio['cash'] -= total_cost
                    self.portfolio['position'] += btc_to_buy
                    entry_price = execution_price
                    position_amount = btc_to_buy
                    position_open = True
                    
                    self.trades.append({
                        'timestamp': timestamp,
                        'type': 'BUY',
                        'price': execution_price,
                        'amount': btc_to_buy,
                        'value': cost,
                        'commission': commission,
                        'total_cost': total_cost,
                        'portfolio_value': equity
                    })
            
            elif row['position'] == -2.0 and position_open:
                # Sell signal (crossover down)
                execution_price = self.apply_slippage(current_price, 'sell')
                proceeds = self.portfolio['position'] * execution_price
                commission = self.calculate_commission(proceeds)
                net_proceeds = proceeds - commission
                
                pnl = net_proceeds - (position_amount * entry_price) - self.calculate_commission(position_amount * entry_price)
                
                self.portfolio['cash'] += net_proceeds
                self.portfolio['position'] = 0.0
                position_open = False
                
                self.trades.append({
                    'timestamp': timestamp,
                    'type': 'SELL',
                    'price': execution_price,
                    'amount': position_amount,
                    'value': proceeds,
                    'commission': commission,
                    'net_proceeds': net_proceeds,
                    'pnl': pnl,
                    'portfolio_value': equity
                })
        
        # Close any open position at the end
        if position_open:
            final_price = self.data.iloc[-1]['close']
            execution_price = self.apply_slippage(final_price, 'sell')
            proceeds = self.portfolio['position'] * execution_price
            commission = self.calculate_commission(proceeds)
            net_proceeds = proceeds - commission
            pnl = net_proceeds - (position_amount * entry_price) - self.calculate_commission(position_amount * entry_price)
            
            self.portfolio['cash'] += net_proceeds
            self.trades.append({
                'timestamp': self.data.index[-1],
                'type': 'SELL (EOD)',
                'price': execution_price,
                'amount': self.portfolio['position'],
                'value': proceeds,
                'commission': commission,
                'net_proceeds': net_proceeds,
                'pnl': pnl,
                'portfolio_value': self.portfolio['cash']
            })
            self.portfolio['position'] = 0.0
        
        # Calculate performance metrics
        final_equity = self.portfolio['cash']
        total_return = ((final_equity - initial_capital) / initial_capital) * 100
        
        equity_df = pd.DataFrame(equity_curve)
        equity_df.set_index('timestamp', inplace=True)
        
        # Calculate cumulative returns
        equity_df['returns'] = equity_df['equity'].pct_change()
        equity_df['cumulative_returns'] = (1 + equity_df['returns']).cumprod() - 1
        
        # Calculate Max Drawdown
        equity_df['cummax'] = equity_df['equity'].cummax()
        equity_df['drawdown'] = (equity_df['equity'] - equity_df['cummax']) / equity_df['cummax']
        max_drawdown = equity_df['drawdown'].min() * 100
        
        # Calculate Sharpe Ratio (annualized, assuming 365 trading days for crypto)
        returns = equity_df['returns'].dropna()
        if len(returns) > 0 and returns.std() > 0:
            sharpe_ratio = (returns.mean() / returns.std()) * np.sqrt(365)
        else:
            sharpe_ratio = 0.0
        
        # Calculate Win Rate
        trades_df = pd.DataFrame(self.trades)
        if not trades_df.empty and 'pnl' in trades_df.columns:
            winning_trades = trades_df[trades_df['pnl'] > 0]
            win_rate = (len(winning_trades) / len(trades_df[trades_df['pnl'].notna()])) * 100 if len(trades_df[trades_df['pnl'].notna()]) > 0 else 0
            avg_win = winning_trades['pnl'].mean() if len(winning_trades) > 0 else 0
            losing_trades = trades_df[trades_df['pnl'] < 0]
            avg_loss = losing_trades['pnl'].mean() if len(losing_trades) > 0 else 0
        else:
            win_rate = 0
            avg_win = 0
            avg_loss = 0
        
        results = {
            'initial_capital': initial_capital,
            'final_equity': final_equity,
            'total_return': total_return,
            'max_drawdown': max_drawdown,
            'sharpe_ratio': sharpe_ratio,
            'win_rate': win_rate,
            'avg_win': avg_win,
            'avg_loss': avg_loss,
            'total_trades': len(self.trades),
            'equity_curve': equity_df,
            'trades': trades_df,
            'portfolio': self.portfolio
        }
        
        print(f"\n{'='*60}")
        print(f"BACKTEST RESULTS")
        print(f"{'='*60}")
        print(f"Initial Capital:  ${initial_capital:,.2f}")
        print(f"Final Equity:     ${final_equity:,.2f}")
        print(f"Total Return:     {total_return:+.2f}%")
        print(f"Max Drawdown:     {max_drawdown:.2f}%")
        print(f"Sharpe Ratio:     {sharpe_ratio:.3f}")
        print(f"Win Rate:         {win_rate:.2f}%")
        print(f"Total Trades:     {len(self.trades)}")
        print(f"{'='*60}\n")
        
        return results
    
    def get_trade_summary(self) -> pd.DataFrame:
        """
        Get a summary of all trades executed during the backtest.
        
        Returns:
            DataFrame with trade details
        """
        if not self.trades:
            return pd.DataFrame()
        
        return pd.DataFrame(self.trades)
    
    def run(
        self, 
        symbol: str = 'BTC/USDT',
        timeframe: str = '1d',
        years: int = 2,
        fast_ema: int = 9,
        slow_ema: int = 21,
        initial_capital: float = 10000.0
    ) -> Dict:
        """
        Run the complete backtesting workflow.
        
        Args:
            symbol: Trading pair (default: 'BTC/USDT')
            timeframe: Candlestick timeframe (default: '1d')
            years: Years of historical data (default: 2)
            fast_ema: Fast EMA period (default: 9)
            slow_ema: Slow EMA period (default: 21)
            initial_capital: Starting capital (default: 10000)
            
        Returns:
            Dictionary with complete backtest results
        """
        print(f"\n{'='*60}")
        print(f"QUANT TRADING TERMINAL - BACKTESTER")
        print(f"{'='*60}")
        print(f"Strategy: {fast_ema}/{slow_ema} EMA Crossover")
        print(f"Symbol: {symbol}")
        print(f"Timeframe: {timeframe}")
        print(f"Period: {years} years")
        print(f"Slippage: {self.slippage_pct*100}%")
        print(f"Commission: {self.commission_pct*100}%")
        print(f"{'='*60}\n")
        
        # Step 1: Fetch data
        self.fetch_historical_data(symbol, timeframe, years)
        
        # Step 2: Generate signals
        self.generate_signals(fast_ema, slow_ema)
        
        # Step 3: Execute backtest
        results = self.run_backtest(initial_capital)
        
        return results


if __name__ == '__main__':
    # Example usage
    backtester = Backtester(
        exchange_id='binance', 
        slippage_pct=0.001,
        commission_pct=0.001
    )
    results = backtester.run(
        symbol='BTC/USDT',
        timeframe='1d',
        years=2,
        fast_ema=9,
        slow_ema=21,
        initial_capital=10000.0
    )
