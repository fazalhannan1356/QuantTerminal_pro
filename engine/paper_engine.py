"""
Paper Trading Engine for Quant Trading Terminal

Simulates live trading without risking real capital.
"""

import streamlit as st
from datetime import datetime
from typing import Dict, List, Optional
import pandas as pd


class PaperEngine:
    """
    Paper trading engine for simulating live trades.
    
    Features:
    - Virtual balance management
    - Position tracking
    - Trade execution with slippage
    - Trade history logging
    - P&L calculation
    """
    
    def __init__(self):
        """Initialize the paper trading engine with session state."""
        self._initialize_session_state()
    
    def _initialize_session_state(self):
        """Initialize session state variables for paper trading."""
        if 'paper_balance' not in st.session_state:
            st.session_state.paper_balance = 10000.0
        
        if 'paper_positions' not in st.session_state:
            st.session_state.paper_positions = []
        
        if 'paper_trade_history' not in st.session_state:
            st.session_state.paper_trade_history = []
        
        if 'paper_initial_balance' not in st.session_state:
            st.session_state.paper_initial_balance = 10000.0
    
    def execute_trade(
        self,
        symbol: str,
        side: str,
        amount: float,
        current_price: float,
        slippage_pct: float = 0.001
    ) -> Dict:
        """
        Execute a paper trade with slippage simulation.
        
        Args:
            symbol: Trading pair (e.g., 'BTC/USDT')
            side: 'buy' or 'sell'
            amount: Amount in USDT to trade
            current_price: Current market price
            slippage_pct: Slippage percentage (default: 0.001 = 0.1%)
            
        Returns:
            Dictionary with trade execution details
        """
        side = side.lower()
        
        # Apply slippage
        if side == 'buy':
            effective_price = current_price * (1 + slippage_pct)
        elif side == 'sell':
            effective_price = current_price * (1 - slippage_pct)
        else:
            return {'success': False, 'error': 'Invalid side. Use "buy" or "sell".'}
        
        # Execute based on side
        if side == 'buy':
            return self._execute_buy(symbol, amount, effective_price, current_price, slippage_pct)
        else:
            return self._execute_sell(symbol, amount, effective_price, current_price, slippage_pct)
    
    def _execute_buy(
        self,
        symbol: str,
        amount_usdt: float,
        effective_price: float,
        market_price: float,
        slippage_pct: float
    ) -> Dict:
        """Execute a buy order."""
        # Check if sufficient balance
        if amount_usdt > st.session_state.paper_balance:
            return {
                'success': False,
                'error': f'Insufficient balance. Available: ${st.session_state.paper_balance:.2f}'
            }
        
        # Calculate crypto amount
        crypto_amount = amount_usdt / effective_price
        
        # Update balance
        st.session_state.paper_balance -= amount_usdt
        
        # Add position
        position = {
            'symbol': symbol,
            'side': 'LONG',
            'amount': crypto_amount,
            'entry_price': effective_price,
            'market_price': market_price,
            'timestamp': datetime.now(),
            'value_usdt': amount_usdt
        }
        st.session_state.paper_positions.append(position)
        
        # Log trade
        trade = {
            'timestamp': datetime.now(),
            'symbol': symbol,
            'side': 'BUY',
            'amount': crypto_amount,
            'price': effective_price,
            'market_price': market_price,
            'slippage_pct': slippage_pct * 100,
            'value_usdt': amount_usdt,
            'balance_after': st.session_state.paper_balance
        }
        st.session_state.paper_trade_history.append(trade)
        
        return {
            'success': True,
            'trade': trade,
            'position': position,
            'message': f'Bought {crypto_amount:.6f} {symbol.split("/")[0]} at ${effective_price:.2f}'
        }
    
    def _execute_sell(
        self,
        symbol: str,
        amount_usdt: float,
        effective_price: float,
        market_price: float,
        slippage_pct: float
    ) -> Dict:
        """Execute a sell order."""
        # Find positions for this symbol
        symbol_positions = [p for p in st.session_state.paper_positions if p['symbol'] == symbol]
        
        if not symbol_positions:
            return {
                'success': False,
                'error': f'No open positions for {symbol}'
            }
        
        # Calculate total crypto amount available
        total_crypto = sum(p['amount'] for p in symbol_positions)
        crypto_to_sell = amount_usdt / effective_price
        
        if crypto_to_sell > total_crypto:
            return {
                'success': False,
                'error': f'Insufficient position. Available: {total_crypto:.6f} {symbol.split("/")[0]}'
            }
        
        # Calculate proceeds
        proceeds = crypto_to_sell * effective_price
        
        # Update balance
        st.session_state.paper_balance += proceeds
        
        # Update positions (FIFO - First In First Out)
        remaining_to_sell = crypto_to_sell
        positions_to_remove = []
        total_pnl = 0.0
        
        for i, position in enumerate(symbol_positions):
            if remaining_to_sell <= 0:
                break
            
            if position['amount'] <= remaining_to_sell:
                # Sell entire position
                pnl = (effective_price - position['entry_price']) * position['amount']
                total_pnl += pnl
                remaining_to_sell -= position['amount']
                positions_to_remove.append(position)
            else:
                # Partial sell
                pnl = (effective_price - position['entry_price']) * remaining_to_sell
                total_pnl += pnl
                position['amount'] -= remaining_to_sell
                position['value_usdt'] = position['amount'] * position['entry_price']
                remaining_to_sell = 0
        
        # Remove fully sold positions
        for position in positions_to_remove:
            st.session_state.paper_positions.remove(position)
        
        # Log trade
        trade = {
            'timestamp': datetime.now(),
            'symbol': symbol,
            'side': 'SELL',
            'amount': crypto_to_sell,
            'price': effective_price,
            'market_price': market_price,
            'slippage_pct': slippage_pct * 100,
            'value_usdt': proceeds,
            'pnl': total_pnl,
            'balance_after': st.session_state.paper_balance
        }
        st.session_state.paper_trade_history.append(trade)
        
        return {
            'success': True,
            'trade': trade,
            'pnl': total_pnl,
            'message': f'Sold {crypto_to_sell:.6f} {symbol.split("/")[0]} at ${effective_price:.2f} (P&L: ${total_pnl:+.2f})'
        }
    
    def get_total_equity(self, current_prices: Dict[str, float]) -> float:
        """
        Calculate total equity (balance + position values).
        
        Args:
            current_prices: Dictionary of symbol -> current price
            
        Returns:
            Total equity in USDT
        """
        total = st.session_state.paper_balance
        
        for position in st.session_state.paper_positions:
            symbol = position['symbol']
            current_price = current_prices.get(symbol, position['entry_price'])
            position_value = position['amount'] * current_price
            total += position_value
        
        return total
    
    def get_open_pnl(self, current_prices: Dict[str, float]) -> float:
        """
        Calculate unrealized P&L from open positions.
        
        Args:
            current_prices: Dictionary of symbol -> current price
            
        Returns:
            Unrealized P&L in USDT
        """
        total_pnl = 0.0
        
        for position in st.session_state.paper_positions:
            symbol = position['symbol']
            current_price = current_prices.get(symbol, position['entry_price'])
            pnl = (current_price - position['entry_price']) * position['amount']
            total_pnl += pnl
        
        return total_pnl
    
    def get_realized_pnl(self) -> float:
        """
        Calculate realized P&L from closed trades.
        
        Returns:
            Realized P&L in USDT
        """
        total_pnl = 0.0
        
        for trade in st.session_state.paper_trade_history:
            if trade['side'] == 'SELL' and 'pnl' in trade:
                total_pnl += trade['pnl']
        
        return total_pnl
    
    def get_positions_df(self, current_prices: Dict[str, float]) -> pd.DataFrame:
        """
        Get positions as a DataFrame with current P&L.
        
        Args:
            current_prices: Dictionary of symbol -> current price
            
        Returns:
            DataFrame with position details
        """
        if not st.session_state.paper_positions:
            return pd.DataFrame()
        
        positions = []
        for position in st.session_state.paper_positions:
            symbol = position['symbol']
            current_price = current_prices.get(symbol, position['entry_price'])
            
            pnl = (current_price - position['entry_price']) * position['amount']
            pnl_pct = ((current_price - position['entry_price']) / position['entry_price']) * 100
            current_value = position['amount'] * current_price
            
            positions.append({
                'Symbol': symbol,
                'Side': position['side'],
                'Amount': f"{position['amount']:.6f}",
                'Entry Price': f"${position['entry_price']:.2f}",
                'Current Price': f"${current_price:.2f}",
                'Current Value': f"${current_value:.2f}",
                'P&L': f"${pnl:+.2f}",
                'P&L %': f"{pnl_pct:+.2f}%",
                'Entry Time': position['timestamp'].strftime('%Y-%m-%d %H:%M:%S')
            })
        
        return pd.DataFrame(positions)
    
    def get_trade_history_df(self) -> pd.DataFrame:
        """
        Get trade history as a DataFrame.
        
        Returns:
            DataFrame with trade history
        """
        if not st.session_state.paper_trade_history:
            return pd.DataFrame()
        
        trades = []
        for trade in st.session_state.paper_trade_history:
            trades.append({
                'Timestamp': trade['timestamp'].strftime('%Y-%m-%d %H:%M:%S'),
                'Symbol': trade['symbol'],
                'Side': trade['side'],
                'Amount': f"{trade['amount']:.6f}",
                'Price': f"${trade['price']:.2f}",
                'Market Price': f"${trade['market_price']:.2f}",
                'Slippage %': f"{trade['slippage_pct']:.2f}%",
                'Value': f"${trade['value_usdt']:.2f}",
                'P&L': f"${trade.get('pnl', 0):+.2f}" if 'pnl' in trade else '-',
                'Balance After': f"${trade['balance_after']:.2f}"
            })
        
        return pd.DataFrame(trades)
    
    def reset_account(self, initial_balance: float = 10000.0):
        """
        Reset paper trading account (Kill Switch).
        
        Args:
            initial_balance: Starting balance to reset to
        """
        st.session_state.paper_balance = initial_balance
        st.session_state.paper_initial_balance = initial_balance
        st.session_state.paper_positions = []
        st.session_state.paper_trade_history = []
    
    def get_account_summary(self, current_prices: Dict[str, float]) -> Dict:
        """
        Get complete account summary.
        
        Args:
            current_prices: Dictionary of symbol -> current price
            
        Returns:
            Dictionary with account metrics
        """
        total_equity = self.get_total_equity(current_prices)
        open_pnl = self.get_open_pnl(current_prices)
        realized_pnl = self.get_realized_pnl()
        total_pnl = realized_pnl + open_pnl
        total_return = ((total_equity - st.session_state.paper_initial_balance) / 
                       st.session_state.paper_initial_balance) * 100
        
        return {
            'balance': st.session_state.paper_balance,
            'open_positions': len(st.session_state.paper_positions),
            'total_equity': total_equity,
            'open_pnl': open_pnl,
            'realized_pnl': realized_pnl,
            'total_pnl': total_pnl,
            'total_return': total_return,
            'total_trades': len(st.session_state.paper_trade_history)
        }
